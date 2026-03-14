# EventPro - Event Management System - Setup Guide

## Prerequisites
- Python 3.14+
- Virtual Environment (env/)
- All dependencies installed in requirements.txt

## Installation & Running

### 1. Activate Virtual Environment
```powershell
.\env\Scripts\Activate.ps1
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Run the Application
```powershell
python app.py
```

The application will start on `http://localhost:5000`

## Features

### Authentication Routes (`/auth`)
- **POST /auth/register** - User registration
- **POST /auth/login** - User login
- **GET /auth/logout** - User logout (requires authentication)
- **GET/POST /auth/profile** - View/edit user profile (requires authentication)
- **GET /auth/verify/<token>** - Email verification

### Events Routes (`/events`)
- **GET /events/** - List all events with filtering and pagination
- **GET /events/<id>** - View event details
- **POST /events/<id>/register** - Register for free events
- **POST /events/<id>/unregister** - Cancel registration
- **GET /events/my-registrations** - View user's registrations (requires authentication)

### Admin Routes (`/admin`)
- **GET /admin/dashboard** - Admin dashboard (requires admin role)
- **GET /admin/events** - Manage events (requires admin role)
- **GET/POST /admin/events/create** - Create new event (requires admin role)
- **GET/POST /admin/events/<id>/edit** - Edit event (requires admin role)
- **POST /admin/events/<id>/delete** - Delete event (requires admin role)
- **GET /admin/events/<id>/registrations** - View event registrations (requires admin role)
- **GET /admin/users** - Manage users (requires admin role)

### Payment Routes (`/payments`)
- **Note**: Payment integration requires setuptools to be properly installed
- If payments module is unavailable, free event registration works normally

## Database

The application uses SQLite with automatic schema creation on startup:
```
database file: events.db
```

Models:
- **User** - Student accounts with profiles
- **Event** - Event details and capacity management
- **Registration** - User event registrations
- **Payment** - Payment records for paid events

## Configuration

Update `config.py` with:
- `SECRET_KEY` - Flask secret key (change in production)
- `MAIL_USERNAME` / `MAIL_PASSWORD` - Gmail SMTP credentials
- `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` - Razorpay payment keys

## Known Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'pkg_resources'"
**Cause**: Old version of razorpay (1.4.1) requires setuptools
**Solution**: 
- The app gracefully handles this by running without the payments module
- All free event features work normally
- To fix: `pip install --upgrade setuptools`

### Issue: SQLAlchemy compatibility with Python 3.14
**Solution**: Already handled - dependencies upgraded to compatible versions

## Testing Routes

Test the basic functionality:
```powershell
python -c "from app import create_app; app = create_app(); client = app.test_client(); r = client.get('/'); print(f'Status: {r.status_code}')"
```

Expected output: `Status: 200`

## Production Deployment

Update these for production:
1. Set `DEBUG = False` in app.py
2. Change `SECRET_KEY` in config.py
3. Use production database (PostgreSQL recommended)
4. Configure email credentials
5. Set up proper HTTPS
6. Configure payment keys properly

## Support

For issues with:
- Email sending: Check Gmail app password settings
- Payments: Ensure Razorpay test keys are configured
- Database: Delete `events.db` and restart to reset DB
