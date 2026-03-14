import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'events.db')

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)  # wait up to 10s if locked
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")   # WAL mode prevents most lock conflicts
    return conn

def init_db():
    conn = get_db()
    try:
        c = conn.cursor()

        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            roll_number TEXT UNIQUE,
            department TEXT,
            phone TEXT,
            is_admin INTEGER DEFAULT 0,
            is_verified INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT,
            venue TEXT,
            event_date TEXT NOT NULL,
            registration_deadline TEXT,
            capacity INTEGER DEFAULT 100,
            is_paid INTEGER DEFAULT 0,
            price REAL DEFAULT 0.0,
            banner_emoji TEXT DEFAULT '🎉',
            organizer TEXT,
            contact_email TEXT,
            tags TEXT,
            qr_code TEXT,
            upi_id TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            registered_at TEXT DEFAULT (datetime('now')),
            status TEXT DEFAULT 'pending',
            payment_id TEXT,
            payment_status TEXT DEFAULT 'not_required',
            amount_paid REAL DEFAULT 0.0,
            utr_number TEXT,
            payment_screenshot TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (event_id) REFERENCES events(id),
            UNIQUE(user_id, event_id)
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            order_id TEXT,
            payment_id TEXT,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'created',
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (event_id) REFERENCES events(id)
        )''')

        # Migrations for existing databases
        for col, table, definition in [
            ('qr_code',             'events',        'TEXT'),
            ('upi_id',              'events',        'TEXT'),
            ('utr_number',          'registrations', 'TEXT'),
            ('payment_screenshot',  'registrations', 'TEXT'),
        ]:
            try:
                c.execute(f'ALTER TABLE {table} ADD COLUMN {col} {definition}')
            except Exception:
                pass  # Column already exists

        conn.commit()
    finally:
        conn.close()


def query(sql, args=(), one=False):
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        rv = cur.fetchall()
        return (rv[0] if rv else None) if one else rv
    finally:
        conn.close()


def execute(sql, args=()):
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_many(statements):
    """Run multiple SQL statements in a single transaction — prevents lock conflicts."""
    conn = get_db()
    try:
        last_id = None
        for sql, args in statements:
            cur = conn.execute(sql, args)
            last_id = cur.lastrowid
        conn.commit()
        return last_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()