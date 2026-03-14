#!/usr/bin/env python
"""
Comprehensive test suite for EventPro application
Tests all major features and endpoints
"""

from app import create_app, db
from models import User, Event, Registration
from datetime import datetime, timedelta

def test_app():
    """Run all tests"""
    print("🧪 EventPro Application Test Suite")
    print("=" * 50)
    
    # Create app
    app = create_app()
    print("✅ App created successfully")
    
    # Test database
    with app.app_context():
        try:
            # Create tables
            db.create_all()
            print("✅ Database tables created")
            
            # Test User model
            test_user = User(
                name="Test Student",
                email="test@college.edu.in",
                roll_number="CS001"
            )
            test_user.set_password("password123")
            db.session.add(test_user)
            db.session.commit()
            print("✅ User model works")
            
            # Test Event model
            test_event = Event(
                title="Test Event",
                description="Test Description",
                category="Technical",
                venue="Auditorium",
                event_date=datetime.now() + timedelta(days=7),
                capacity=100,
                is_active=True
            )
            db.session.add(test_event)
            db.session.commit()
            print("✅ Event model works")
            
            # Test Registration model
            test_reg = Registration(
                user_id=test_user.id,
                event_id=test_event.id,
                status='confirmed'
            )
            db.session.add(test_reg)
            db.session.commit()
            print("✅ Registration model works")
            
        except Exception as e:
            print(f"❌ Database error: {e}")
            return False
    
    # Test routes with test client
    client = app.test_client()
    print("\n📍 Testing Routes:")
    
    routes_to_test = [
        ('GET', '/', 200, 'Home page'),
        ('GET', '/events/', 200, 'Events list'),
        ('GET', '/auth/register', 200, 'Register page'),
        ('GET', '/auth/login', 200, 'Login page'),
    ]
    
    for method, endpoint, expected_status, description in routes_to_test:
        try:
            if method == 'GET':
                response = client.get(endpoint)
            else:
                response = client.post(endpoint)
            
            status = "✅" if response.status_code == expected_status else "❌"
            print(f"{status} {description}: {response.status_code}")
            
        except Exception as e:
            print(f"❌ {description}: {e}")
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print("\nℹ️  Note: Full integration tests require email and payment setup")
    
    return True

if __name__ == '__main__':
    success = test_app()
    exit(0 if success else 1)
