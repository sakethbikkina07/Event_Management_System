from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from database import query, execute, execute_many
from auth_utils import login_required, admin_required, get_current_user
from datetime import datetime
import os, uuid

admin = Blueprint('admin', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_qr(file, event_id):
    folder = os.path.join(current_app.root_path, 'static', 'uploads', 'qr_codes')
    os.makedirs(folder, exist_ok=True)
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"qr_{event_id}_{uuid.uuid4().hex[:8]}.{ext}"
    file.save(os.path.join(folder, filename))
    return filename


@admin.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_events = query('SELECT COUNT(*) AS c FROM events', one=True)['c']
    total_users  = query('SELECT COUNT(*) AS c FROM users WHERE is_admin=0', one=True)['c']
    total_regs   = query("SELECT COUNT(*) AS c FROM registrations WHERE status='confirmed'", one=True)['c']
    pending_verifications = query("SELECT COUNT(*) AS c FROM registrations WHERE payment_status='pending_verification'", one=True)['c']
    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    upcoming = query('SELECT COUNT(*) AS c FROM events WHERE event_date >= ?', (now,), one=True)['c']

    recent_regs = query('''SELECT r.*, u.name AS student_name, e.title AS event_title
        FROM registrations r JOIN users u ON r.user_id=u.id JOIN events e ON r.event_id=e.id
        ORDER BY r.registered_at DESC LIMIT 10''')
    events_list = query('''SELECT e.*,
        (SELECT COUNT(*) FROM registrations r WHERE r.event_id=e.id AND r.status="confirmed") AS reg_count
        FROM events e ORDER BY created_at DESC LIMIT 8''')

    return render_template('admin/dashboard.html',
                           total_events=total_events, total_users=total_users,
                           total_regs=total_regs, upcoming=upcoming,
                           pending_verifications=pending_verifications,
                           recent_regs=recent_regs, events_list=events_list)


@admin.route('/events')
@login_required
@admin_required
def manage_events():
    evts = query('''SELECT e.*,
        (SELECT COUNT(*) FROM registrations r WHERE r.event_id=e.id AND r.status='confirmed') AS reg_count
        FROM events e ORDER BY created_at DESC''')
    return render_template('admin/events.html', events=evts)


@admin.route('/events/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_event():
    if request.method == 'POST':
        f = request.form
        title       = f.get('title','').strip()
        description = f.get('description','').strip()
        category    = f.get('category','')
        venue       = f.get('venue','').strip()
        event_date  = f.get('event_date','').replace('T',' ')
        deadline    = (f.get('registration_deadline','') or '').replace('T',' ') or None
        capacity    = int(f.get('capacity', 100) or 100)
        is_paid     = 1 if f.get('is_paid') == 'on' else 0
        price       = float(f.get('price', 0) or 0)
        organizer   = f.get('organizer','').strip()
        contact     = f.get('contact_email','').strip()
        tags        = f.get('tags','').strip()
        emoji       = f.get('emoji','🎉')
        upi_id      = f.get('upi_id','').strip()

        if not title or not description or not venue or not event_date:
            flash('Title, description, venue and date are required.', 'danger')
            return redirect(url_for('admin.create_event'))

        event_id = execute('''INSERT INTO events
            (title,description,category,venue,event_date,registration_deadline,
             capacity,is_paid,price,banner_emoji,organizer,contact_email,tags,upi_id)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (title,description,category,venue,event_date,deadline,
             capacity,is_paid,price,emoji,organizer,contact,tags,upi_id))

        # Handle QR code upload
        qr_file = request.files.get('qr_code')
        if qr_file and qr_file.filename and allowed_file(qr_file.filename):
            qr_filename = save_qr(qr_file, event_id)
            execute('UPDATE events SET qr_code=? WHERE id=?', (qr_filename, event_id))

        flash('Event created!', 'success')
        return redirect(url_for('admin.manage_events'))

    return render_template('admin/create_event.html')


@admin.route('/events/<int:event_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_event(event_id):
    event = query('SELECT * FROM events WHERE id=?', (event_id,), one=True)
    if not event:
        flash('Event not found.', 'danger')
        return redirect(url_for('admin.manage_events'))

    if request.method == 'POST':
        f = request.form
        execute('''UPDATE events SET title=?,description=?,category=?,venue=?,event_date=?,
            registration_deadline=?,capacity=?,is_paid=?,price=?,organizer=?,contact_email=?,tags=?,is_active=?,upi_id=?
            WHERE id=?''', (
            f.get('title','').strip(),
            f.get('description','').strip(),
            f.get('category',''),
            f.get('venue','').strip(),
            f.get('event_date','').replace('T',' '),
            (f.get('registration_deadline','') or '').replace('T',' ') or None,
            int(f.get('capacity',100) or 100),
            1 if f.get('is_paid')=='on' else 0,
            float(f.get('price',0) or 0),
            f.get('organizer','').strip(),
            f.get('contact_email','').strip(),
            f.get('tags','').strip(),
            1 if f.get('is_active')=='on' else 0,
            f.get('upi_id','').strip(),
            event_id))

        # Handle QR code upload
        qr_file = request.files.get('qr_code')
        if qr_file and qr_file.filename and allowed_file(qr_file.filename):
            qr_filename = save_qr(qr_file, event_id)
            execute('UPDATE events SET qr_code=? WHERE id=?', (qr_filename, event_id))

        flash('Event updated!', 'success')
        return redirect(url_for('admin.manage_events'))

    return render_template('admin/edit_event.html', event=event)


@admin.route('/events/<int:event_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_event(event_id):
    execute_many([
        ('DELETE FROM registrations WHERE event_id=?', (event_id,)),
        ('DELETE FROM payments WHERE event_id=?', (event_id,)),
        ('DELETE FROM events WHERE id=?', (event_id,)),
    ])
    flash('Event deleted.', 'info')
    return redirect(url_for('admin.manage_events'))


@admin.route('/events/<int:event_id>/registrations')
@login_required
@admin_required
def event_registrations(event_id):
    event = query('SELECT * FROM events WHERE id=?', (event_id,), one=True)
    regs  = query('''SELECT r.*, u.name AS student_name, u.email AS student_email,
        u.roll_number, u.department, u.phone FROM registrations r JOIN users u ON r.user_id=u.id
        WHERE r.event_id=? ORDER BY r.registered_at DESC''', (event_id,))
    return render_template('admin/registrations.html', event=event, registrations=regs)


@admin.route('/registrations/<int:reg_id>/verify', methods=['POST'])
@login_required
@admin_required
def verify_payment(reg_id):
    action = request.form.get('action')
    if action == 'approve':
        execute("UPDATE registrations SET status='confirmed', payment_status='paid' WHERE id=?", (reg_id,))
        flash('Payment verified and registration confirmed.', 'success')
    elif action == 'reject':
        execute("UPDATE registrations SET status='cancelled', payment_status='rejected' WHERE id=?", (reg_id,))
        flash('Registration rejected.', 'warning')
    reg = query('SELECT event_id FROM registrations WHERE id=?', (reg_id,), one=True)
    if reg:
        return redirect(url_for('admin.event_registrations', event_id=reg['event_id']))
    return redirect(url_for('admin.dashboard'))


@admin.route('/registrations/<int:reg_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_registration(reg_id):
    reg = query('SELECT event_id FROM registrations WHERE id=?', (reg_id,), one=True)
    if not reg:
        flash('Registration not found.', 'danger')
        return redirect(url_for('admin.dashboard'))
    execute('DELETE FROM registrations WHERE id=?', (reg_id,))
    flash('Registration deleted successfully.', 'success')
    return redirect(url_for('admin.event_registrations', event_id=reg['event_id']))



@admin.route('/users')
@login_required
@admin_required
def manage_users():
    users = query('SELECT * FROM users ORDER BY created_at DESC')
    return render_template('admin/users.html', users=users)