# 🚀 API Quick Start Guide

## 📋 **Quick Setup**

### **1. Start the Django Server:**
```bash
cd Django_Backend
source .venv/bin/activate
python manage.py runserver
```

### **2. Test API Connection:**
```bash
curl http://localhost:8000/api/crypto/cryptocurrencies/
```

---

## 🔐 **Authentication Flow**

### **Step 1: Register a User**
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### **Step 2: Login to Get Tokens**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    }
  }
}
```

### **Step 3: Use Access Token**
```bash
curl -X GET http://localhost:8000/api/auth/profile/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 💰 **Trading Operations**

### **1. Get Portfolio:**
```bash
curl -X GET http://localhost:8000/api/trading/portfolio/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### **2. Execute a Trade:**
```bash
curl -X POST http://localhost:8000/api/trading/execute-trade/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cryptocurrency": "BTC",
    "trade_type": "buy",
    "amount": 0.1,
    "price": 50000.00,
    "exchange": "binance"
  }'
```

### **3. Get Trading History:**
```bash
curl -X GET http://localhost:8000/api/trading/trades/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🪙 **Cryptocurrency Data**

### **1. Get All Cryptocurrencies:**
```bash
curl -X GET http://localhost:8000/api/crypto/cryptocurrencies/
```

### **2. Get Specific Crypto Price:**
```bash
curl -X POST http://localhost:8000/api/crypto/price/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTC",
    "exchange": "binance"
  }'
```

### **3. Get Market Data:**
```bash
curl -X POST http://localhost:8000/api/crypto/market/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symbols": ["BTC", "ETH", "ADA"],
    "vs_currency": "USD"
  }'
```

### **4. Get Top Cryptocurrencies:**
```bash
curl -X GET http://localhost:8000/api/crypto/top/?limit=10
```

---

## 📊 **Portfolio Management**

### **1. View Portfolio:**
```bash
curl -X GET http://localhost:8000/api/trading/portfolio/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### **2. Get Portfolio Summary:**
```bash
curl -X GET http://localhost:8000/api/trading/portfolio/summary/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### **3. Add to Watchlist:**
```bash
curl -X POST http://localhost:8000/api/trading/watchlist/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cryptocurrency": "ETH",
    "target_price": 3500.00,
    "notes": "Watch for breakout"
  }'
```

---

## 💳 **Fund Management**

### **1. Deposit Funds:**
```bash
curl -X POST http://localhost:8000/api/trading/deposit/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 1000.00,
    "currency": "USD",
    "payment_method_id": 1
  }'
```

### **2. Withdraw Funds:**
```bash
curl -X POST http://localhost:8000/api/trading/withdraw/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 500.00,
    "currency": "USD",
    "payment_method_id": 1
  }'
```

### **3. View Transactions:**
```bash
curl -X GET http://localhost:8000/api/trading/transactions/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🔔 **Price Alerts**

### **1. Create Price Alert:**
```bash
curl -X POST http://localhost:8000/api/crypto/alerts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cryptocurrency": "BTC",
    "target_price": 55000.00,
    "condition": "above"
  }'
```

### **2. Get All Alerts:**
```bash
curl -X GET http://localhost:8000/api/crypto/alerts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 📈 **Technical Analysis**

### **1. Get Crypto Analysis:**
```bash
curl -X POST http://localhost:8000/api/crypto/analysis/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTC",
    "analysis_type": "technical"
  }'
```

### **2. Get Historical Data:**
```bash
curl -X POST http://localhost:8000/api/crypto/historical/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTC",
    "days": 30,
    "interval": "daily"
  }'
```

---

## 🛠️ **Using Postman**

### **1. Import Collection:**
1. Open Postman
2. Click "Import"
3. Select `Postman_Collection.json`
4. Collection will be imported with all endpoints

### **2. Set Variables:**
1. Go to Collection Variables
2. Set `base_url` to `http://localhost:8000/api`
3. Login to get tokens (they'll be auto-set)

### **3. Test Endpoints:**
1. Start with Authentication → Login
2. Tokens will be automatically set
3. Test other endpoints with authentication

---

## 🎯 **Common Use Cases**

### **1. Daily Trading Routine:**
```bash
# Check portfolio
curl -X GET http://localhost:8000/api/trading/portfolio/summary/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Get market data
curl -X POST http://localhost:8000/api/crypto/market/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"symbols": ["BTC", "ETH"], "vs_currency": "USD"}'

# Execute trade
curl -X POST http://localhost:8000/api/trading/execute-trade/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"cryptocurrency": "BTC", "trade_type": "buy", "amount": 0.1, "price": 50000.00}'
```

### **2. Market Research:**
```bash
# Get top cryptos
curl -X GET http://localhost:8000/api/crypto/top/?limit=20

# Get news
curl -X GET http://localhost:8000/api/crypto/news/

# Get analysis
curl -X POST http://localhost:8000/api/crypto/analysis/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"symbol": "BTC", "analysis_type": "technical"}'
```

### **3. Portfolio Monitoring:**
```bash
# Check portfolio
curl -X GET http://localhost:8000/api/trading/portfolio/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Check watchlist
curl -X GET http://localhost:8000/api/trading/watchlist/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Check alerts
curl -X GET http://localhost:8000/api/crypto/alerts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🚨 **Error Handling**

### **Common Errors:**

#### **401 Unauthorized:**
```json
{
  "success": false,
  "error": "Authentication credentials were not provided."
}
```
**Solution:** Include `Authorization: Bearer <token>` header

#### **400 Bad Request:**
```json
{
  "success": false,
  "error": "Invalid request data",
  "details": {
    "field_name": ["This field is required."]
  }
}
```
**Solution:** Check request body format and required fields

#### **404 Not Found:**
```json
{
  "success": false,
  "error": "Not found."
}
```
**Solution:** Check endpoint URL and resource ID

---

## 🎉 **You're Ready to Go!**

Your API is now ready for:
- **User Authentication** with JWT tokens
- **Cryptocurrency Trading** with real-time data
- **Portfolio Management** with comprehensive tracking
- **Market Analysis** with technical indicators
- **Fund Management** with deposits and withdrawals
- **Price Alerts** for automated monitoring

Start building your crypto trading application! 🚀
