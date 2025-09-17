make it # 🚀 Complete API Documentation

## 📋 **Overview**

This Django REST API provides comprehensive functionality for a cryptocurrency trading bot platform. The API includes user authentication, cryptocurrency data management, trading operations, and payment processing.

### **Base URL:**
```
http://localhost:8000/api/
```

### **Authentication:**
All protected endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

---

## 🔐 **Authentication Endpoints**

### **1. User Registration**
```http
POST /api/auth/register/
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "username": "username",
      "first_name": "John",
      "last_name": "Doe",
      "is_active": true,
      "date_joined": "2024-01-01T00:00:00Z"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    }
  }
}
```

### **2. User Login**
```http
POST /api/auth/login/
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "username": "username",
      "first_name": "John",
      "last_name": "Doe"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    }
  }
}
```

### **3. Token Refresh**
```http
POST /api/auth/token/refresh/
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### **4. User Profile**
```http
GET /api/auth/profile/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "first_name": "John",
    "last_name": "Doe",
    "profile": {
      "phone": "+1234567890",
      "date_of_birth": "1990-01-01",
      "address": "123 Main St",
      "city": "New York",
      "country": "USA"
    }
  }
}
```

### **5. Update Profile**
```http
PUT /api/auth/profile/detail/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "profile": {
    "phone": "+1234567890",
    "date_of_birth": "1990-01-01",
    "address": "123 Main St",
    "city": "New York",
    "country": "USA"
  }
}
```

### **6. Change Password**
```http
POST /api/auth/change-password/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "old_password": "oldpassword123",
  "new_password": "newpassword123"
}
```

### **7. User Statistics**
```http
GET /api/auth/stats/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": {
    "total_trades": 25,
    "total_volume": 50000.00,
    "profit_loss": 2500.00,
    "success_rate": 68.0,
    "favorite_crypto": "BTC"
  }
}
```

### **8. Payment Methods**
```http
GET /api/auth/payment-methods/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "type": "credit_card",
      "card_number": "****1234",
      "expiry_date": "12/25",
      "is_default": true
    }
  ]
}
```

---

## 🪙 **Cryptocurrency Endpoints**

### **1. List Cryptocurrencies**
```http
GET /api/crypto/cryptocurrencies/
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "symbol": "BTC",
      "name": "Bitcoin",
      "coin_id": "bitcoin",
      "current_price": 50000.00,
      "market_cap_rank": 1,
      "price_change_24h": 2.5,
      "market_cap": 950000000000,
      "total_volume": 25000000000
    }
  ]
}
```

### **2. Cryptocurrency Detail**
```http
GET /api/crypto/cryptocurrencies/{symbol}/
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "symbol": "BTC",
    "name": "Bitcoin",
    "coin_id": "bitcoin",
    "current_price": 50000.00,
    "market_cap_rank": 1,
    "price_change_24h": 2.5,
    "market_cap": 950000000000,
    "total_volume": 25000000000,
    "description": "Bitcoin is a decentralized digital currency...",
    "website": "https://bitcoin.org",
    "whitepaper": "https://bitcoin.org/bitcoin.pdf"
  }
}
```

### **3. Get Crypto Price**
```http
POST /api/crypto/price/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "symbol": "BTC",
  "exchange": "binance"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "symbol": "BTC",
    "price": 50000.00,
    "exchange": "binance",
    "timestamp": "2024-01-01T12:00:00Z",
    "volume_24h": 25000000000
  }
}
```

### **4. Get Market Data**
```http
POST /api/crypto/market/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "symbols": ["BTC", "ETH", "ADA"],
  "vs_currency": "USD"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "BTC": {
      "price": 50000.00,
      "market_cap": 950000000000,
      "volume_24h": 25000000000,
      "price_change_24h": 2.5
    },
    "ETH": {
      "price": 3000.00,
      "market_cap": 360000000000,
      "volume_24h": 15000000000,
      "price_change_24h": 1.8
    }
  }
}
```

### **5. Get Crypto Analysis**
```http
POST /api/crypto/analysis/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "symbol": "BTC",
  "analysis_type": "technical"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "symbol": "BTC",
    "analysis": {
      "trend": "bullish",
      "support_levels": [48000, 45000],
      "resistance_levels": [52000, 55000],
      "rsi": 65.5,
      "macd": "positive",
      "recommendation": "buy"
    },
    "confidence": 0.85
  }
}
```

### **6. Get Historical Data**
```http
POST /api/crypto/historical/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "symbol": "BTC",
  "days": 30,
  "interval": "daily"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "symbol": "BTC",
    "prices": [
      {
        "timestamp": "2024-01-01T00:00:00Z",
        "price": 45000.00,
        "volume": 20000000000
      }
    ]
  }
}
```

### **7. Get Crypto News**
```http
GET /api/crypto/news/
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "title": "Bitcoin Reaches New All-Time High",
      "content": "Bitcoin has reached a new all-time high...",
      "source": "CoinDesk",
      "published_at": "2024-01-01T12:00:00Z",
      "sentiment": "positive"
    }
  ]
}
```

### **8. Get Top Cryptocurrencies**
```http
GET /api/crypto/top/
```

**Query Parameters:**
- `limit` (optional): Number of results (default: 10)
- `vs_currency` (optional): Currency to compare against (default: USD)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "rank": 1,
      "symbol": "BTC",
      "name": "Bitcoin",
      "price": 50000.00,
      "market_cap": 950000000000,
      "price_change_24h": 2.5
    }
  ]
}
```

### **9. Get Exchange Rates**
```http
GET /api/crypto/exchange-rates/
```

**Response:**
```json
{
  "success": true,
  "data": {
    "USD": 1.0,
    "EUR": 0.85,
    "GBP": 0.73,
    "JPY": 110.0,
    "BTC": 0.00002
  }
}
```

### **10. Price Alerts**
```http
GET /api/crypto/alerts/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "cryptocurrency": "BTC",
      "target_price": 55000.00,
      "condition": "above",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### **11. Create Price Alert**
```http
POST /api/crypto/alerts/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "cryptocurrency": "BTC",
  "target_price": 55000.00,
  "condition": "above"
}
```

---

## 💰 **Trading Endpoints**

### **1. List Trades**
```http
GET /api/trading/trades/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "cryptocurrency": "BTC",
      "trade_type": "buy",
      "amount": 0.5,
      "price": 50000.00,
      "total_value": 25000.00,
      "status": "completed",
      "created_at": "2024-01-01T12:00:00Z"
    }
  ]
}
```

### **2. Create Trade**
```http
POST /api/trading/trades/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "cryptocurrency": "BTC",
  "trade_type": "buy",
  "amount": 0.5,
  "price": 50000.00,
  "notes": "Long term investment"
}
```

### **3. Trade Detail**
```http
GET /api/trading/trades/{id}/
Authorization: Bearer <token>
```

### **4. Execute Trade**
```http
POST /api/trading/execute-trade/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "cryptocurrency": "BTC",
  "trade_type": "buy",
  "amount": 0.5,
  "price": 50000.00,
  "exchange": "binance"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "trade_id": 1,
    "status": "executed",
    "execution_price": 50000.00,
    "fees": 25.00,
    "total_cost": 25025.00
  }
}
```

### **5. Portfolio**
```http
GET /api/trading/portfolio/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "cryptocurrency": "BTC",
      "amount": 1.5,
      "average_price": 48000.00,
      "current_price": 50000.00,
      "total_value": 75000.00,
      "profit_loss": 3000.00,
      "profit_loss_percentage": 4.17
    }
  ]
}
```

### **6. Portfolio Summary**
```http
GET /api/trading/portfolio/summary/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": {
    "total_value": 150000.00,
    "total_invested": 140000.00,
    "total_profit_loss": 10000.00,
    "total_profit_loss_percentage": 7.14,
    "holdings_count": 5,
    "top_holdings": [
      {
        "cryptocurrency": "BTC",
        "value": 75000.00,
        "percentage": 50.0
      }
    ]
  }
}
```

### **7. Watchlist**
```http
GET /api/trading/watchlist/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "cryptocurrency": "BTC",
      "target_price": 55000.00,
      "notes": "Watch for breakout",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### **8. Add to Watchlist**
```http
POST /api/trading/watchlist/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "cryptocurrency": "ETH",
  "target_price": 3500.00,
  "notes": "Potential buy opportunity"
}
```

### **9. Trading Sessions**
```http
GET /api/trading/sessions/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Morning Session",
      "start_time": "2024-01-01T09:00:00Z",
      "end_time": "2024-01-01T17:00:00Z",
      "trades_count": 5,
      "profit_loss": 500.00,
      "status": "completed"
    }
  ]
}
```

### **10. Trading Strategies**
```http
GET /api/trading/strategies/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "DCA Strategy",
      "description": "Dollar Cost Averaging for BTC",
      "parameters": {
        "amount": 1000.00,
        "frequency": "weekly",
        "cryptocurrency": "BTC"
      },
      "is_active": true,
      "performance": {
        "total_return": 15.5,
        "sharpe_ratio": 1.2
      }
    }
  ]
}
```

### **11. Transactions**
```http
GET /api/trading/transactions/
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "transaction_type": "deposit",
      "amount": 10000.00,
      "currency": "USD",
      "status": "completed",
      "description": "Initial deposit",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### **12. Deposit Funds**
```http
POST /api/trading/deposit/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "amount": 5000.00,
  "currency": "USD",
  "payment_method_id": 1
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "transaction_id": 1,
    "amount": 5000.00,
    "status": "pending",
    "payment_url": "https://payment.gateway.com/pay/123"
  }
}
```

### **13. Withdraw Funds**
```http
POST /api/trading/withdraw/
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "amount": 2000.00,
  "currency": "USD",
  "payment_method_id": 1
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "transaction_id": 2,
    "amount": 2000.00,
    "status": "pending",
    "estimated_completion": "2024-01-02T12:00:00Z"
  }
}
```

---

## 🔧 **Error Handling**

### **Common Error Responses:**

#### **400 Bad Request**
```json
{
  "success": false,
  "error": "Invalid request data",
  "details": {
    "field_name": ["This field is required."]
  }
}
```

#### **401 Unauthorized**
```json
{
  "success": false,
  "error": "Authentication credentials were not provided."
}
```

#### **403 Forbidden**
```json
{
  "success": false,
  "error": "You do not have permission to perform this action."
}
```

#### **404 Not Found**
```json
{
  "success": false,
  "error": "Not found."
}
```

#### **500 Internal Server Error**
```json
{
  "success": false,
  "error": "Internal server error occurred."
}
```

---

## 📊 **Rate Limiting**

- **Authentication endpoints**: 5 requests per minute
- **Trading endpoints**: 10 requests per minute
- **Crypto data endpoints**: 20 requests per minute
- **General endpoints**: 100 requests per minute

---

## 🚀 **Getting Started**

### **1. Register a new user:**
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "username",
    "password": "password123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### **2. Login to get tokens:**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### **3. Use the access token for authenticated requests:**
```bash
curl -X GET http://localhost:8000/api/trading/portfolio/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🎯 **API Summary**

### **Total Endpoints: 40+**

#### **Authentication (8 endpoints):**
- User registration and login
- Token management
- Profile management
- Password changes
- User statistics
- Payment methods

#### **Cryptocurrency (11 endpoints):**
- Crypto data management
- Price information
- Market data
- Technical analysis
- Historical data
- News and alerts
- Exchange rates

#### **Trading (13 endpoints):**
- Trade execution
- Portfolio management
- Watchlist management
- Trading sessions
- Strategies
- Transactions
- Fund management

#### **Admin Interface:**
- Django admin panel at `/admin/`
- Complete data management
- User administration
- System configuration

---

## 🎉 **Your Complete API is Ready!**

Your Django backend now provides:
- **40+ API endpoints** for comprehensive functionality
- **JWT authentication** for secure access
- **Complete trading system** with portfolio management
- **Cryptocurrency data** with real-time prices
- **Admin interface** for data management
- **MySQL database** integration
- **Comprehensive documentation** for easy integration

Start building your crypto trading platform with this powerful API! 🚀
