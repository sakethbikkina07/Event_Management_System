from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from database import query, execute
from auth_utils import hash_password, check_password, login_required, get_current_user

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('user_id'):
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        name        = request.form.get('name','').strip()
        email       = request.form.get('email','').strip().lower()
        password    = request.form.get('password','')
        roll_number = request.form.get('roll_number','').strip() or None
        department  = request.form.get('department','').strip() or None
        phone       = request.form.get('phone','').strip() or None

        if not name or not email or not password:
            flash('Name, email and password are required.', 'danger')
            return redirect(url_for('auth.register'))

        if query('SELECT id FROM users WHERE email=?', (email,), one=True):
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register'))

        if roll_number and query('SELECT id FROM users WHERE roll_number=?', (roll_number,), one=True):
            flash('Roll number already registered.', 'danger')
            return redirect(url_for('auth.register'))

        pw_hash = hash_password(password)
        execute('INSERT INTO users (name,email,password_hash,roll_number,department,phone) VALUES (?,?,?,?,?,?)',
                (name, email, pw_hash, roll_number, department, phone))
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_id'):
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        email    = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        user = query('SELECT * FROM users WHERE email=?', (email,), one=True)
        if user and check_password(user['password_hash'], password):
            session.permanent = True
            session['user_id'] = user['id']
            flash(f"Welcome back, {user['name']}!", 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html')


@auth.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = get_current_user()
    if request.method == 'POST':
        name       = request.form.get('name','').strip()
        phone      = request.form.get('phone','').strip()
        department = request.form.get('department','').strip()
        execute('UPDATE users SET name=?,phone=?,department=? WHERE id=?',
                (name, phone, department, user['id']))
        flash('Profile updated!', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/profile.html', user=user)
