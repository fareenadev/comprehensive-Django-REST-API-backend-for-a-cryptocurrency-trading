#!/usr/bin/env python3
"""
Django Admin Setup Script for Crypto Trading Bot
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.contrib.auth import get_user_model

def setup_django_admin():
    """Set up Django admin interface"""
    print("🚀 Setting up Django Admin Interface...")
    print("=" * 50)
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cryptobot_backend.settings')
    django.setup()
    
    try:
        # Check if superuser already exists
        User = get_user_model()
        
        if User.objects.filter(email='admin@cryptobot.com').exists():
            print("✅ Superuser already exists: admin@cryptobot.com")
        else:
            # Create superuser
            User.objects.create_superuser(
                email='admin@cryptobot.com',
                username='admin',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            print("✅ Superuser created: admin@cryptobot.com / admin123")
        
        # Create sample data for admin interface
        create_sample_data()
        
        print("\n🎉 Django Admin Setup Complete!")
        print("\n📋 Admin Access Information:")
        print("URL: http://localhost:8000/admin/")
        print("Email: admin@cryptobot.com")
        print("Password: admin123")
        
        print("\n📊 Available Admin Sections:")
        print("👤 Users - Manage user accounts")
        print("💰 Trading - Manage trades, portfolios, transactions")
        print("🪙 Crypto - Manage cryptocurrencies, exchanges, news")
        print("🔐 Authentication - Manage groups and permissions")
        
        print("\n🚀 To start the server:")
        print("python manage.py runserver")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_sample_data():
    """Create sample data for admin interface"""
    print("\n📊 Creating sample data...")
    
    try:
        from crypto.models import Cryptocurrency, Exchange
        from accounts.models import User
        
        # Create sample exchanges
        exchanges = [
            {'name': 'Binance', 'code': 'binance', 'is_active': True, 'api_supported': True},
            {'name': 'Coinbase', 'code': 'coinbase', 'is_active': True, 'api_supported': True},
            {'name': 'Kraken', 'code': 'kraken', 'is_active': True, 'api_supported': True},
            {'name': 'Bitfinex', 'code': 'bitfinex', 'is_active': True, 'api_supported': True},
        ]
        
        for exchange_data in exchanges:
            Exchange.objects.get_or_create(
                code=exchange_data['code'],
                defaults=exchange_data
            )
        
        # Create sample cryptocurrencies
        cryptos = [
            {'symbol': 'BTC', 'name': 'Bitcoin', 'coin_id': 'bitcoin', 'current_price': 50000.00, 'market_cap_rank': 1},
            {'symbol': 'ETH', 'name': 'Ethereum', 'coin_id': 'ethereum', 'current_price': 3000.00, 'market_cap_rank': 2},
            {'symbol': 'ADA', 'name': 'Cardano', 'coin_id': 'cardano', 'current_price': 0.50, 'market_cap_rank': 3},
            {'symbol': 'DOT', 'name': 'Polkadot', 'coin_id': 'polkadot', 'current_price': 25.00, 'market_cap_rank': 4},
            {'symbol': 'LINK', 'name': 'Chainlink', 'coin_id': 'chainlink', 'current_price': 15.00, 'market_cap_rank': 5},
        ]
        
        for crypto_data in cryptos:
            Cryptocurrency.objects.get_or_create(
                symbol=crypto_data['symbol'],
                defaults=crypto_data
            )
        
        print("✅ Sample data created successfully")
        
    except Exception as e:
        print(f"⚠️ Warning: Could not create sample data: {e}")

def test_database_connection():
    """Test database connection"""
    print("🗄️ Testing database connection...")
    
    try:
        # Set Django settings first
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cryptobot_backend.settings')
        django.setup()
        
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result:
                print("✅ Database connection successful")
                return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🎯 Django Admin Integration Setup")
    print("=" * 50)
    
    # Test database connection first
    if not test_database_connection():
        print("❌ Cannot proceed without database connection")
        sys.exit(1)
    
    # Setup Django admin
    if setup_django_admin():
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Start the server: python manage.py runserver")
        print("2. Access admin: http://localhost:8000/admin/")
        print("3. Login with: admin@cryptobot.com / admin123")
    else:
        print("\n❌ Setup failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()
