from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from database import query, execute
from auth_utils import login_required, get_current_user
from datetime import datetime

events = Blueprint('events', __name__)

def enrich_event(e):
    """Add computed fields to an event row dict."""
    d = dict(e)
    reg_count = query('SELECT COUNT(*) AS c FROM registrations WHERE event_id=? AND status="confirmed"',
                      (d['id'],), one=True)['c']
    d['reg_count']   = reg_count
    d['seats_left']  = d['capacity'] - reg_count
    d['is_full']     = d['seats_left'] <= 0

    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    deadline = d.get('registration_deadline')
    if deadline:
        d['is_open'] = not d['is_full'] and now < deadline
    else:
        d['is_open'] = not d['is_full']
    return d


@events.route('/')
def list_events():
    category = request.args.get('category', '')
    search   = request.args.get('search', '')
    page     = max(1, request.args.get('page', 1, type=int))
    per_page = 9

    base  = 'FROM events WHERE is_active=1'
    args  = []
    if category:
        base += ' AND category=?'; args.append(category)
    if search:
        base += ' AND title LIKE ?'; args.append(f'%{search}%')

    total = query(f'SELECT COUNT(*) AS c {base}', args, one=True)['c']
    rows  = query(f'SELECT * {base} ORDER BY event_date ASC LIMIT ? OFFSET ?',
                  args + [per_page, (page-1)*per_page])
    items = [enrich_event(r) for r in rows]

    categories = [r['category'] for r in query('SELECT DISTINCT category FROM events WHERE is_active=1 AND category IS NOT NULL')]

    total_pages = (total + per_page - 1) // per_page
    return render_template('events/list.html',
                           events=items,
                           categories=categories,
                           selected_category=category,
                           search=search,
                           page=page,
                           total_pages=total_pages)


@events.route('/<int:event_id>')
def event_detail(event_id):
    row = query('SELECT * FROM events WHERE id=?', (event_id,), one=True)
    if not row:
        flash('Event not found.', 'danger')
        return redirect(url_for('events.list_events'))
    event = enrich_event(row)

    user = get_current_user()
    is_registered = False
    if user:
        reg = query('SELECT * FROM registrations WHERE user_id=? AND event_id=? AND status="confirmed"',
                    (user['id'], event_id), one=True)
        is_registered = reg is not None

    return render_template('events/detail.html', event=event, is_registered=is_registered)


@events.route('/<int:event_id>/register', methods=['POST'])
@login_required
def register_event(event_id):
    row = query('SELECT * FROM events WHERE id=?', (event_id,), one=True)
    if not row:
        flash('Event not found.', 'danger')
        return redirect(url_for('events.list_events'))
    event = enrich_event(row)
    user  = get_current_user()

    if not event['is_open']:
        flash('Registration is closed for this event.', 'danger')
        return redirect(url_for('events.event_detail', event_id=event_id))

    existing = query('SELECT id FROM registrations WHERE user_id=? AND event_id=?',
                     (user['id'], event_id), one=True)
    if existing:
        flash('You are already registered.', 'warning')
        return redirect(url_for('events.event_detail', event_id=event_id))

    if event['is_paid']:
        return redirect(url_for('payments.initiate', event_id=event_id))

    execute('INSERT INTO registrations (user_id,event_id,status,payment_status) VALUES (?,?,"confirmed","not_required")',
            (user['id'], event_id))

    # Try sending confirmation email
    try:
        from utils.email_utils import send_email, registration_email_html
        cfg = {'MAIL_SERVER': current_app.config['MAIL_SERVER'],
               'MAIL_PORT':   current_app.config['MAIL_PORT'],
               'MAIL_USERNAME': current_app.config['MAIL_USERNAME'],
               'MAIL_PASSWORD': current_app.config['MAIL_PASSWORD']}
        html = registration_email_html(user['name'], event)
        send_email(user['email'], f"Registration Confirmed: {event['title']}", html, cfg)
    except Exception:
        pass

    flash(f"Successfully registered for {event['title']}!", 'success')
    return redirect(url_for('events.my_registrations'))


@events.route('/<int:event_id>/unregister', methods=['POST'])
@login_required
def unregister_event(event_id):
    user = get_current_user()
    execute('UPDATE registrations SET status="cancelled" WHERE user_id=? AND event_id=?',
            (user['id'], event_id))
    flash('You have been unregistered.', 'info')
    return redirect(url_for('events.my_registrations'))


@events.route('/my-registrations')
@login_required
def my_registrations():
    user = get_current_user()
    regs = query('''
        SELECT r.*, e.title, e.event_date, e.venue, e.category, e.is_paid, e.price
        FROM registrations r JOIN events e ON r.event_id=e.id
        WHERE r.user_id=? ORDER BY r.registered_at DESC''', (user['id'],))
    return render_template('events/my_registrations.html', registrations=regs)
