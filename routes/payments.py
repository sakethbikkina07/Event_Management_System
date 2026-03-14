from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from database import query, execute
from auth_utils import login_required, get_current_user
import os, uuid

payments = Blueprint('payments', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@payments.route('/initiate/<int:event_id>')
@login_required
def initiate(event_id):
    event = query('SELECT * FROM events WHERE id=?', (event_id,), one=True)
    if not event:
        flash('Event not found.', 'danger')
        return redirect(url_for('events.list_events'))

    user = get_current_user()
    existing = query('SELECT id FROM registrations WHERE user_id=? AND event_id=?',
                     (user['id'], event_id), one=True)
    if existing:
        flash('You have already submitted a registration for this event.', 'warning')
        return redirect(url_for('events.my_registrations'))

    return render_template('payments/checkout.html', event=event, user=user)


@payments.route('/submit/<int:event_id>', methods=['POST'])
@login_required
def submit(event_id):
    event = query('SELECT * FROM events WHERE id=?', (event_id,), one=True)
    if not event:
        flash('Event not found.', 'danger')
        return redirect(url_for('events.list_events'))

    user = get_current_user()

    existing = query('SELECT id FROM registrations WHERE user_id=? AND event_id=?',
                     (user['id'], event_id), one=True)
    if existing:
        flash('You have already submitted a registration for this event.', 'warning')
        return redirect(url_for('events.my_registrations'))

    utr_number = request.form.get('utr_number', '').strip()
    screenshot = request.files.get('payment_screenshot')

    if not utr_number:
        flash('UTR / Transaction reference number is required.', 'danger')
        return redirect(url_for('payments.initiate', event_id=event_id))

    if not screenshot or screenshot.filename == '':
        flash('Payment screenshot is required.', 'danger')
        return redirect(url_for('payments.initiate', event_id=event_id))

    if not allowed_file(screenshot.filename):
        flash('Only image files (PNG, JPG, WEBP) or PDF are allowed.', 'danger')
        return redirect(url_for('payments.initiate', event_id=event_id))

    upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'payment_proofs')
    os.makedirs(upload_folder, exist_ok=True)
    ext = screenshot.filename.rsplit('.', 1)[1].lower()
    filename = f"pay_{user['id']}_{event_id}_{uuid.uuid4().hex[:8]}.{ext}"
    screenshot.save(os.path.join(upload_folder, filename))

    execute('''INSERT INTO registrations
        (user_id, event_id, status, payment_status, amount_paid, utr_number, payment_screenshot)
        VALUES (?, ?, 'pending', 'pending_verification', ?, ?, ?)''',
        (user['id'], event_id, event['price'], utr_number, filename))

    flash('Registration submitted! Your payment is under verification by the admin.', 'success')
    return redirect(url_for('events.my_registrations'))


@payments.route('/failure')
@login_required
def failure():
    event_id = request.args.get('event_id', type=int)
    flash('Payment was cancelled or failed.', 'danger')
    if event_id:
        return redirect(url_for('events.event_detail', event_id=event_id))
    return redirect(url_for('events.list_events'))