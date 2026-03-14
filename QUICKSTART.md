# Quick Start Guide

## 🚀 Start the Application in 30 Seconds

### Option 1: Use the Quick Start Script (Recommended)
```powershell
# Just double-click this file or run:
.\run.ps1
```

### Option 2: Manual Start
```powershell
# Open PowerShell in the event_system folder
.\env\Scripts\Activate.ps1
python app.py
```

### Option 3: Command Line
```powershell
cd f:\event_system
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

## 📱 Access the Application

Once started, open your browser and go to:
```
http://localhost:5000
```

## 🎯 Try These Actions

### 1. Register a New Account
- Click "Register" on the home page
- Fill in your details
- Password: minimum 8 characters

### ⚙️ Running Custom Python Code
If you ever need to perform a database query or other action outside a route, you must push an application context first. Example:
```powershell
.\env\Scripts\Activate.ps1
python - <<'PY'
from app import create_app
from models import User

app = create_app()
with app.app_context():
    print(User.query.count())
PY
```
Alternatively, start the built‑in Flask shell which does this for you:
```powershell
set FLASK_APP=app.py
flask shell
# now `from models import User; User.query.all()` works
```

```
### 2. View Events
- Navigate to "Events" or "Browse Events"
- Filter by category
- Search for specific events

### 3. Register for an Event
- Click on any event
- Click "Register" button
- Confirmation email will be sent

### 4. Admin Panel (requires admin account)
- Go to `/admin/dashboard`
- Create new events
- Manage registrations
- View analytics

## 📧 Email Setup (Optional)

For email confirmations to work:
1. Open `config.py`
2. Set `MAIL_USERNAME` to your Gmail
3. Set `MAIL_PASSWORD` to your Gmail app password

## 💳 Payment Setup (Optional)

For paid events to work:
1. Get Razorpay test keys
2. Add to `config.py`:
   - `RAZORPAY_KEY_ID`
   - `RAZORPAY_KEY_SECRET`

*(Payments are disabled if the Razorpay package or setuptools is missing; free registration still works.)*

## ❌ If Something Goes Wrong

### App won't start
```powershell
# Delete database and restart
Remove-Item events.db
python app.py
```

### Module not found error
```powershell
# Reinstall dependencies
pip install -r requirements.txt
```

### Port 5000 in use
Change port in `app.py` line 41:
```python
app.run(debug=True, port=5001)  # Use 5001 instead of 5000
```

## 📚 Documentation

- **Full Setup**: See [SETUP.md](SETUP.md)
- **System Status**: See [FIXES_SUMMARY.md](FIXES_SUMMARY.md)
- **Issues**: Check [SETUP.md](SETUP.md) under "Known Issues"

## ✅ Verification

Test that everything works:
```powershell
python test_app.py
```

---

**Have fun with EventPro! 🎉**
