"""
Run once to create admin + sample events.
Usage:  python seed.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from database import init_db, query, execute
from auth_utils import hash_password
from datetime import datetime, timedelta

init_db()

# Admin
if not query('SELECT id FROM users WHERE email=?', ('saketh@admin.edu.in',), one=True):
    execute('INSERT INTO users (name,email,password_hash,is_admin,is_verified) VALUES (?,?,?,1,1)',
            ('Admin User', 'saketh@admin.edu.in', hash_password('Admin@4321')))
    print('✅ Admin: saketh@admin.edu.in / Admin@4321')

# Demo student
if not query('SELECT id FROM users WHERE email=?', ('student@college.edu.in',), one=True):
    execute('INSERT INTO users (name,email,password_hash,roll_number,department,phone,is_verified) VALUES (?,?,?,?,?,?,1)',
            ('Demo Student', 'student@college.edu.in', hash_password('student123'),
             '21CS001', 'Computer Science', '9876543210'))
    print('✅ Student: student@college.edu.in / student123')

# Sample events
def dt(days, hour=10, minute=0):
    d = datetime.utcnow() + timedelta(days=days)
    return d.strftime(f'%Y-%m-%d {hour:02d}:{minute:02d}:00')

events = [
    ('National Level Hackathon 2024',
     'A 24-hour coding marathon where teams compete to build innovative solutions for real-world problems. Open to all engineering students. Prizes worth ₹1,00,000.',
     'Technical', 'CS Lab Block', dt(15), dt(10), 150, 0, 0, '💻', 'CSE Department', 'cse@college.edu.in', 'coding,hackathon,prizes'),
    ('Annual Cultural Fest — Resonance 2024',
     'The biggest cultural event of the year featuring dance, drama, music, and art competitions. Celebrate creativity and talent with students from across the city.',
     'Cultural', 'Main Auditorium', dt(30), dt(25), 500, 1, 199.0, '🎭', 'Student Council', 'council@college.edu.in', 'dance,music,drama,art'),
    ('AI & ML Hands-On Workshop',
     'Practical workshop on Machine Learning fundamentals and AI applications. Covers Python, Scikit-learn, TensorFlow. Includes hands-on lab sessions and certificate.',
     'Workshop', 'Seminar Hall 101', dt(7), dt(5), 80, 1, 99.0, '🔧', 'IT Department', 'it@college.edu.in', 'AI,ML,Python,certificate'),
    ('Inter-College Sports Meet 2024',
     'Annual sports competition featuring cricket, football, basketball, badminton, and athletics. Represent your department and win trophies!',
     'Sports', 'College Sports Ground', dt(20), dt(14), 300, 0, 0, '🏆', 'Sports Committee', 'sports@college.edu.in', 'cricket,football,athletics'),
    ('Guest Lecture: Future of Web3 & Blockchain',
     'An insightful seminar by industry experts on blockchain technology, decentralized finance, NFTs, and the future web3 ecosystem. Open to all branches.',
     'Seminar', 'Conference Hall A', dt(5), None, 120, 0, 0, '🎓', 'ECE Department', 'ece@college.edu.in', 'blockchain,web3,technology'),
    ('Photography & Videography Workshop',
     'Learn the art of photography and video editing. Covers DSLR basics, composition, lighting, and post-processing with Adobe Lightroom and Premiere Pro.',
     'Workshop', 'Media Lab', dt(12), dt(8), 40, 1, 149.0, '🎨', 'Arts Club', 'arts@college.edu.in', 'photography,video,design'),
]

for e in events:
    if not query('SELECT id FROM events WHERE title=?', (e[0],), one=True):
        execute('''INSERT INTO events
            (title,description,category,venue,event_date,registration_deadline,
             capacity,is_paid,price,banner_emoji,organizer,contact_email,tags)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''', e)
        print(f'✅ Event: {e[0]}')

print('\n🎉 Done! Run: python app.py  →  http://localhost:5000')
