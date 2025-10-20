#!/usr/bin/env python3
"""
Simple script to start Django backend locally
"""

import os
import sys
import subprocess

def main():
    # Change to Django directory
    django_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(django_dir)
    
    print("🚀 Starting Django Backend Locally...")
    print("📁 Working directory:", django_dir)
    
    # Check if manage.py exists
    if not os.path.exists('manage.py'):
        print("❌ manage.py not found! Make sure you're in the Django_Backend directory.")
        sys.exit(1)
    
    # Create test user
    print("👤 Creating test user...")
    try:
        subprocess.run([
            sys.executable, 'manage.py', 'shell', '-c',
            """
from accounts.models import User
try:
    user, created = User.objects.get_or_create(
        email='testing@vulcantech.co',
        defaults={
            'username': 'vulcantech',
            'first_name': 'Test',
            'last_name': 'User'
        }
    )
    if created:
        user.set_password('test123')
        user.save()
        print('✅ Created user: testing@vulcantech.co')
    else:
        user.set_password('test123')
        user.save()
        print('✅ Updated user: testing@vulcantech.co')
except Exception as e:
    print(f'❌ User creation error: {e}')
            """
        ], check=False)
    except Exception as e:
        print(f"⚠️ Could not create user: {e}")
    
    # Start server
    print("🌐 Starting Django server on http://127.0.0.1:8000")
    print("📱 Mobile app can now connect to the backend!")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, 'manage.py', 'runserver', '127.0.0.1:8000'
        ], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == '__main__':
    main()
