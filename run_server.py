#!/usr/bin/env python3
"""
Production server runner for Django crypto trading bot
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cryptobot_backend.settings')
    django.setup()
    
    # Run migrations
    print("🔄 Running database migrations...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    # Create superuser if it doesn't exist
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    if not User.objects.filter(email='admin@cryptobot.com').exists():
        print("👤 Creating superuser...")
        User.objects.create_superuser(
            email='admin@cryptobot.com',
            username='admin',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print("✅ Superuser created: admin@cryptobot.com / admin123")
    
    # Start the server
    print("🚀 Starting Django development server...")
    execute_from_command_line(['manage.py', 'runserver', '0.0.0.0:8000'])
