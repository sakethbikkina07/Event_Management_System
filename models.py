from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    roll_number = db.Column(db.String(50), unique=True)
    department = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    is_admin = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    profile_pic = db.Column(db.String(200), default='default.png')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    registrations = db.relationship('Registration', backref='student', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'


class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100))
    venue = db.Column(db.String(200))
    event_date = db.Column(db.DateTime, nullable=False)
    registration_deadline = db.Column(db.DateTime)
    capacity = db.Column(db.Integer, default=100)
    is_paid = db.Column(db.Boolean, default=False)
    price = db.Column(db.Float, default=0.0)
    banner_image = db.Column(db.String(200), default='default_event.jpg')
    organizer = db.Column(db.String(150))
    contact_email = db.Column(db.String(150))
    tags = db.Column(db.String(300))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    registrations = db.relationship('Registration', backref='event', lazy=True)

    @property
    def registered_count(self):
        return Registration.query.filter_by(event_id=self.id, status='confirmed').count()

    @property
    def seats_left(self):
        return self.capacity - self.registered_count

    @property
    def is_full(self):
        return self.seats_left <= 0

    @property
    def is_open(self):
        from datetime import datetime
        if self.registration_deadline:
            return datetime.utcnow() < self.registration_deadline and not self.is_full
        return not self.is_full

    def __repr__(self):
        return f'<Event {self.title}>'


class Registration(db.Model):
    __tablename__ = 'registrations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='confirmed')  # confirmed, cancelled, pending_payment
    payment_id = db.Column(db.String(200))
    payment_status = db.Column(db.String(50), default='not_required')  # paid, pending, not_required
    amount_paid = db.Column(db.Float, default=0.0)

    __table_args__ = (db.UniqueConstraint('user_id', 'event_id', name='unique_registration'),)

    def __repr__(self):
        return f'<Registration user={self.user_id} event={self.event_id}>'


class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    razorpay_order_id = db.Column(db.String(200))
    razorpay_payment_id = db.Column(db.String(200))
    razorpay_signature = db.Column(db.String(400))
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='INR')
    status = db.Column(db.String(50), default='created')  # created, paid, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='payments')
    event = db.relationship('Event', backref='payments')

    def __repr__(self):
        return f'<Payment {self.razorpay_order_id}>'
