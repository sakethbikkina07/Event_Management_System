from flask import Blueprint, render_template
from database import query

main = Blueprint('main', __name__)

@main.route('/')
def index():
    from datetime import datetime
    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

    upcoming = query('''
        SELECT e.*, (SELECT COUNT(*) FROM registrations r
            WHERE r.event_id=e.id AND r.status='confirmed') AS reg_count
        FROM events e WHERE e.is_active=1 AND e.event_date >= ?
        ORDER BY e.event_date ASC LIMIT 6''', (now,))

    total_events = query('SELECT COUNT(*) AS c FROM events WHERE is_active=1', one=True)['c']
    total_regs   = query("SELECT COUNT(*) AS c FROM registrations WHERE status='confirmed'", one=True)['c']

    return render_template('main/index.html',
                           upcoming_events=upcoming,
                           total_events=total_events,
                           total_registrations=total_regs)

@main.route('/about')
def about():
    return render_template('main/index.html',
                           upcoming_events=[],
                           total_events=0,
                           total_registrations=0)
