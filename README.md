# EventPro — Online Event Registration System

Full-featured college event management system.
**Only requires Flask** — no other pip packages needed.
Uses Python's built-in sqlite3, hashlib, smtplib, secrets.

## Quick Start

```bash
pip install flask
python seed.py       # Creates DB + demo accounts + 6 sample events
python app.py        # http://localhost:5000
```

## Demo Accounts

| Role    | Email                      | Password    |
|---------|----------------------------|-------------|
| Admin   | admin@college.edu.in       | admin123    |
| Student | student@college.edu.in     | student123  |

## Project Structure

```
event_system/
├── app.py              — Flask app factory & entry point
├── config.py           — Configuration (mail, Razorpay keys)
├── database.py         — SQLite3 DB layer (init, query, execute)
├── auth_utils.py       — Password hashing, session auth, decorators
├── seed.py             — Demo data seeder
├── requirements.txt
│
├── routes/
│   ├── main.py         — Homepage
│   ├── auth.py         — Login / Register / Profile / Logout
│   ├── events.py       — Browse / Register / Unregister / My Events
│   ├── admin.py        — Dashboard / CRUD events / User management
│   └── payments.py     — Razorpay order creation + signature verify
│
├── templates/
│   ├── base.html           — Shared layout, navbar, footer
│   ├── main/index.html     — Homepage with hero, categories
│   ├── auth/               — login, register, profile
│   ├── events/             — list, detail, my_registrations
│   ├── admin/              — dashboard, events, create, edit, users
│   └── payments/checkout.html
│
├── static/
│   ├── css/main.css    — Complete dark design system
│   └── js/main.js      — Scroll, mobile nav, animations
│
└── utils/
    └── email_utils.py  — HTML email via smtplib (optional)
```

## Features

- **Auth:** Register, login, logout, profile edit, password hashing (PBKDF2-SHA256)
- **Events:** Browse with search + category filter + pagination, detail view, register/unregister
- **Admin:** Dashboard with stats, full CRUD events, view registrations per event, user list
- **Email:** HTML email confirmation on registration (set MAIL_USERNAME/MAIL_PASSWORD env vars)
- **Payments:** Razorpay test-mode integration with signature verification fallback

## Configure Email (optional)

```bash
export MAIL_USERNAME="your_gmail@gmail.com"
export MAIL_PASSWORD="your_16char_app_password"
```
Get Gmail App Password: Google Account → Security → 2-Step Verification → App Passwords

## Razorpay Test Mode (optional)

```bash
export RAZORPAY_KEY_ID="rzp_test_xxxxxxxxxx"
export RAZORPAY_KEY_SECRET="your_secret"
```
Test card: `4111 1111 1111 1111`, any future expiry, any CVV, OTP: `1234`
