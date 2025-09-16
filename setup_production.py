#!/usr/bin/env python3
"""
Production setup script for Django crypto trading bot
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.db import connection

def setup_database():
    """Set up the database"""
    print("🗄️ Setting up database...")
    
    # Drop existing tables if they exist
    with connection.cursor() as cursor:
        cursor.execute("""
            DROP TABLE IF EXISTS 
            django_migrations,
            django_content_type,
            auth_permission,
            auth_group,
            auth_group_permissions,
            auth_user_groups,
            auth_user_user_permissions,
            django_session,
            accounts_user,
            accounts_userprofile,
            accounts_paymentmethod,
            crypto_cryptocurrency,
            crypto_pricealert,
            crypto_cryptonews,
            crypto_technicalindicator,
            crypto_exchange,
            crypto_marketdata,
            trading_trade,
            trading_portfolio,
            trading_watchlist,
            trading_tradingsession,
            trading_tradingstrategy,
            trading_transaction
            CASCADE;
        """)
    
    # Run migrations
    execute_from_command_line(['manage.py', 'migrate'])

def create_superuser():
    """Create superuser"""
    print("👤 Creating superuser...")
    
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    if not User.objects.filter(email='admin@cryptobot.com').exists():
        User.objects.create_superuser(
            email='admin@cryptobot.com',
            username='admin',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print("✅ Superuser created: admin@cryptobot.com / admin123")
    else:
        print("✅ Superuser already exists")

def create_sample_data():
    """Create sample data"""
    print("📊 Creating sample data...")
    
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
    
    print("✅ Sample data created")

def main():
    """Main setup function"""
    print("🚀 Setting up Django Crypto Trading Bot for Production...")
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cryptobot_backend.settings')
    django.setup()
    
    try:
        # Setup database
        setup_database()
        
        # Create superuser
        create_superuser()
        
        # Create sample data
        create_sample_data()
        
        print("\n🎉 Production setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Start the server: python run_server.py")
        print("2. Access admin panel: http://localhost:8000/admin/")
        print("3. API documentation: http://localhost:8000/api/")
        print("4. Test endpoints with Postman or curl")
        
        print("\n🔑 Admin credentials:")
        print("Email: admin@cryptobot.com")
        print("Password: admin123")
        
        print("\n📡 API Endpoints:")
        print("- POST /api/auth/register/ - User registration")
        print("- POST /api/auth/login/ - User login")
        print("- GET /api/crypto/cryptocurrencies/ - List cryptocurrencies")
        print("- POST /api/crypto/price/ - Get crypto price")
        print("- POST /api/crypto/analysis/ - Get crypto analysis")
        print("- GET /api/trading/portfolio/ - Get user portfolio")
        print("- POST /api/trading/execute-trade/ - Execute trade")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
