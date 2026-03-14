import hashlib
import secrets
from functools import wraps
from flask import session, redirect, url_for, flash
from database import query


def hash_password(password):
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 260000)
    return f"{salt}${h.hex()}"


def check_password(stored, provided):
    try:
        salt, hashed = stored.split('$', 1)
        h = hashlib.pbkdf2_hmac('sha256', provided.encode(), salt.encode(), 260000)
        return h.hex() == hashed
    except Exception:
        return False


def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return query('SELECT * FROM users WHERE id = ?', (user_id,), one=True)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user or not user['is_admin']:
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated
