# LLaMA-Powered Unified Financial API

## 🚀 Overview

The LLaMA-Powered Unified Financial API is a single endpoint that uses LLaMA.cpp to understand and route ANY type of financial query. This is the most advanced version of the financial API, providing intelligent query understanding and context-aware responses.

## 🧠 Key Features

- **LLaMA.cpp Integration**: AI-powered query understanding using Qwen2.5-1.5B-Instruct
- **Intelligent Routing**: Automatically routes queries to appropriate handlers
- **Natural Language Processing**: Understands complex financial questions in plain English
- **Context-Aware Responses**: Maintains conversation history for better responses
- **Multi-Format Support**: Structured, compact, and JSON response formats
- **Real-time Analysis**: Provides instant financial insights and predictions
- **Comprehensive Coverage**: Handles all types of financial queries

## 📋 Supported Query Types

### 1. Capabilities Queries
**Purpose**: Ask about system capabilities and features
**Examples**:
- "What are your capabilities?"
- "What can you do?"
- "Help me understand your features"
- "Show me what you can analyze"

### 2. Price Queries
**Purpose**: Get current cryptocurrency prices
**Examples**:
- "What is the price of BTC?"
- "How much is ETH worth?"
- "Show me ADA price"
- "Current price of Bitcoin"

### 3. Prediction Queries
**Purpose**: Get price predictions and forecasts
**Examples**:
- "Will BTC be 10x in 1 year?"
- "How much will ETH be worth in 6 months?"
- "Predict SOL price in 30 days"
- "Can ADA reach $2 in 3 months?"

### 4. Recommendation Queries
**Purpose**: Get investment recommendations
**Examples**:
- "What crypto should I buy?"
- "Best crypto for 10x returns?"
- "Which cryptocurrency to invest in?"
- "Give me 3 volatile crypto coins"
- "Recommend me some altcoins"

### 5. Analysis Queries
**Purpose**: Get market analysis and insights
**Examples**:
- "Analyze the crypto market"
- "How is Bitcoin performing?"
- "Is ETH overbought?"
- "Market sentiment for BTC"
- "Technical analysis of ADA"

### 6. General Queries
**Purpose**: General cryptocurrency questions
**Examples**:
- "Is BTC a good investment?"
- "Should I buy ETH now?"
- "What is DeFi?"
- "Explain blockchain technology"
- "How does cryptocurrency work?"

## 🔧 API Endpoints

### Base URL
```
https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/
```

### 1. Unified Financial Chat (Main Endpoint)
**Endpoint**: `POST /chat/`
**Description**: Single endpoint for all financial queries using LLaMA.cpp

**Request Body**:
```json
{
  "query": "What are your capabilities?",
  "user_context": {
    "risk_tolerance": "high",
    "portfolio_size": 10000,
    "investment_goals": "long_term"
  },
  "conversation_history": [
    {
      "isUser": true,
      "content": "Hello",
      "timestamp": "2024-01-15T10:00:00Z"
    }
  ],
  "session_id": "session_123",
  "response_format": "structured"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "answer": "🤖 **AI Financial Advisor - Advanced Cryptocurrency Analysis System**\n\nI'm your AI Financial Advisor, powered by cutting-edge machine learning models and real-time market data. Here's what I can do:\n\n**📊 Price Information**\n• Current cryptocurrency prices\n• Historical price data and charts\n• Market cap and volume analysis\n\n**🔮 Predictions & Analysis**\n• Price predictions with confidence intervals\n• Technical analysis and indicators\n• Market sentiment analysis\n• Volatility and risk assessment\n\n**💡 Investment Guidance**\n• Cryptocurrency recommendations\n• Portfolio optimization suggestions\n• Risk-adjusted investment advice\n• Market trend analysis\n\n**📈 Market Intelligence**\n• Real-time market data\n• Social sentiment analysis\n• News and event impact analysis\n• Market regime classification\n\n**Supported Cryptocurrencies**: BTC, ETH, ADA, DOT, LINK, LTC, XRP, BCH, BNB, SOL, MATIC, AVAX, ATOM, ALGO, VET, FIL, TRX, XLM, EOS, DOGE, SHIB, UNI, AAVE, COMP, MKR, CRV, LRC, ZRX, BAT, ENJ, MANA, SAND, AXS, CHZ, FLOW, NEAR, FTM and more.\n\n**Example Questions**:\n• \"What's the current price of BTC?\"\n• \"Will ETH reach $5000 in 6 months?\"\n• \"Give me 3 volatile crypto coins\"\n• \"Should I buy Bitcoin now?\"\n• \"Analyze the crypto market\"\n\nJust ask me anything about cryptocurrency investments!",
    "confidence": "high",
    "question_type": "capabilities",
    "data": {
      "capabilities": {
        "success": true,
        "description": "🤖 **AI Financial Advisor - Advanced Cryptocurrency Analysis System**...",
        "llama_enhanced": true,
        "llama_status": {
          "healthy": true,
          "model": "Qwen2.5-1.5B-Instruct",
          "status": "online"
        }
      },
      "supported_cryptocurrencies": ["BTC", "ETH", "ADA", "DOT", "LINK", "LTC", "XRP", "BCH", "BNB", "SOL", "MATIC", "AVAX", "ATOM", "ALGO", "VET", "FIL", "TRX", "XLM", "EOS", "DOGE", "SHIB", "UNI", "AAVE", "COMP", "MKR", "CRV", "LRC", "ZRX", "BAT", "ENJ", "MANA", "SAND", "AXS", "CHZ", "FLOW", "NEAR", "FTM"],
      "capabilities": [
        "Price information and analysis",
        "Predictions and forecasting",
        "Investment recommendations",
        "Market sentiment analysis",
        "Technical analysis",
        "Risk assessment"
      ]
    },
    "recommendations": [
      "Try asking about specific cryptocurrencies",
      "Ask for price predictions or market analysis",
      "Request investment recommendations"
    ]
  },
  "message": "Query processed successfully",
  "session_id": "session_123",
  "timestamp": "2024-01-15T10:00:00Z"
}
```

### 2. LLaMA Status
**Endpoint**: `GET /llama-status/`
**Description**: Get LLaMA.cpp server status and capabilities

**Response**:
```json
{
  "success": true,
  "data": {
    "llama_server": {
      "server_url": "http://localhost:8080",
      "model": "Qwen2.5-1.5B-Instruct",
      "healthy": true,
      "status": "online"
    },
    "system_capabilities": {
      "system_info": {
        "name": "Unified Financial API",
        "version": "1.0.0",
        "domain": "Cryptocurrency Financial Analysis",
        "llama_enhanced": true
      },
      "backend_components": [
        "Advanced ML Models (XGBoost, LightGBM, CatBoost)",
        "FinBERT Sentiment Analysis",
        "Technical Analysis Engine",
        "Market Regime Detection",
        "LLaMA.cpp Reasoning Engine"
      ]
    },
    "query_router": {
      "available": true,
      "supported_query_types": [
        "capabilities",
        "price",
        "prediction",
        "recommendation",
        "analysis",
        "general"
      ],
      "features": [
        "LLaMA.cpp query understanding",
        "Intelligent query routing",
        "Multi-format responses",
        "Context-aware analysis",
        "Real-time market data integration"
      ]
    },
    "timestamp": "2024-01-15T10:00:00Z"
  },
  "message": "LLaMA status retrieved successfully"
}
```

### 3. Test Query Understanding
**Endpoint**: `POST /test-query/`
**Description**: Test LLaMA query understanding and routing

**Request Body**:
```json
{
  "query": "What are your capabilities?"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "query": "What are your capabilities?",
    "analysis": {
      "success": true,
      "analysis": {
        "query_type": "capabilities",
        "symbols": [],
        "timeframe": "30d",
        "intent": "show_capabilities",
        "data_sources": ["market_data", "sentiment", "technical"],
        "complexity": "simple",
        "confidence": 0.9,
        "suggested_response": "brief"
      },
      "method": "llama_cpp",
      "confidence": 0.9
    },
    "routing_confidence": 0.9,
    "method": "llama_cpp"
  },
  "message": "Query analysis completed"
}
```

### 4. Supported Queries
**Endpoint**: `GET /supported-queries/`
**Description**: Get examples of supported query types

**Response**:
```json
{
  "success": true,
  "data": {
    "supported_query_types": {
      "capabilities": {
        "description": "Ask about system capabilities and features",
        "examples": [
          "What are your capabilities?",
          "What can you do?",
          "Help me understand your features",
          "Show me what you can analyze"
        ]
      },
      "price": {
        "description": "Get current cryptocurrency prices",
        "examples": [
          "What is the price of BTC?",
          "How much is ETH worth?",
          "Show me ADA price",
          "Current price of Bitcoin"
        ]
      },
      "prediction": {
        "description": "Get price predictions and forecasts",
        "examples": [
          "Will BTC be 10x in 1 year?",
          "How much will ETH be worth in 6 months?",
          "Predict SOL price in 30 days",
          "Can ADA reach $2 in 3 months?"
        ]
      },
      "recommendation": {
        "description": "Get investment recommendations",
        "examples": [
          "What crypto should I buy?",
          "Best crypto for 10x returns?",
          "Which cryptocurrency to invest in?",
          "Give me 3 volatile crypto coins",
          "Recommend me some altcoins"
        ]
      },
      "analysis": {
        "description": "Get market analysis and insights",
        "examples": [
          "Analyze the crypto market",
          "How is Bitcoin performing?",
          "Is ETH overbought?",
          "Market sentiment for BTC",
          "Technical analysis of ADA"
        ]
      },
      "general": {
        "description": "General cryptocurrency questions",
        "examples": [
          "Is BTC a good investment?",
          "Should I buy ETH now?",
          "What is DeFi?",
          "Explain blockchain technology",
          "How does cryptocurrency work?"
        ]
      }
    },
    "total_types": 6,
    "llama_enhanced": true,
    "features": [
      "Natural language understanding",
      "Intelligent query routing",
      "Context-aware responses",
      "Multi-format output",
      "Real-time data integration"
    ]
  },
  "message": "Supported queries retrieved successfully"
}
```

## 📱 Frontend Integration

### React Native Integration

```javascript
// Example React Native implementation
import AsyncStorage from '@react-native-async-storage/async-storage';

class LLaMAFinancialAPI {
  constructor(baseURL) {
    this.baseURL = baseURL;
    this.sessionId = null;
  }

  async askQuestion(query, userContext = {}) {
    try {
      // Get or create session ID
      if (!this.sessionId) {
        this.sessionId = await AsyncStorage.getItem('session_id') || 
                        `session_${Date.now()}`;
        await AsyncStorage.setItem('session_id', this.sessionId);
      }

      // Get conversation history
      const conversationHistory = await this.getConversationHistory();

      const response = await fetch(`${this.baseURL}/api/analysis/chat/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${await this.getAuthToken()}`,
        },
        body: JSON.stringify({
          query,
          user_context: userContext,
          conversation_history: conversationHistory,
          session_id: this.sessionId,
          response_format: 'structured'
        })
      });

      const result = await response.json();
      
      if (result.success) {
        // Save to conversation history
        await this.saveToConversationHistory(query, result.data);
        return result.data;
      } else {
        throw new Error(result.error);
      }
    } catch (error) {
      console.error('Error asking question:', error);
      throw error;
    }
  }

  async getConversationHistory() {
    try {
      const history = await AsyncStorage.getItem('conversation_history');
      return history ? JSON.parse(history) : [];
    } catch (error) {
      return [];
    }
  }

  async saveToConversationHistory(query, response) {
    try {
      const history = await this.getConversationHistory();
      history.push(
        { isUser: true, content: query, timestamp: new Date().toISOString() },
        { isUser: false, content: response.answer, timestamp: new Date().toISOString() }
      );
      
      // Keep only last 20 messages
      if (history.length > 20) {
        history.splice(0, history.length - 20);
      }
      
      await AsyncStorage.setItem('conversation_history', JSON.stringify(history));
    } catch (error) {
      console.error('Error saving conversation history:', error);
    }
  }

  async getAuthToken() {
    // Implement your authentication logic
    return 'your_jwt_token';
  }
}

// Usage in React Native component
const LLaMAFinancialAPI = new LLaMAFinancialAPI('https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com');

const FinancialChatScreen = () => {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleAskQuestion = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    try {
      const result = await LLaMAFinancialAPI.askQuestion(query, {
        risk_tolerance: 'medium',
        portfolio_size: 5000
      });
      setResponse(result);
    } catch (error) {
      Alert.alert('Error', error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <TextInput
        style={styles.input}
        value={query}
        onChangeText={setQuery}
        placeholder="Ask me anything about crypto..."
        multiline
      />
      <Button title="Ask Question" onPress={handleAskQuestion} disabled={loading} />
      
      {response && (
        <View style={styles.response}>
          <Text style={styles.answer}>{response.answer}</Text>
          <Text style={styles.confidence}>Confidence: {response.confidence}</Text>
        </View>
      )}
    </View>
  );
};
```

### ReactJS Integration

```javascript
// Example ReactJS implementation
import React, { useState, useEffect } from 'react';

class LLaMAFinancialAPI {
  constructor(baseURL) {
    this.baseURL = baseURL;
    this.sessionId = localStorage.getItem('session_id') || `session_${Date.now()}`;
    localStorage.setItem('session_id', this.sessionId);
  }

  async askQuestion(query, userContext = {}) {
    try {
      const conversationHistory = this.getConversationHistory();

      const response = await fetch(`${this.baseURL}/api/analysis/chat/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.getAuthToken()}`,
        },
        body: JSON.stringify({
          query,
          user_context: userContext,
          conversation_history: conversationHistory,
          session_id: this.sessionId,
          response_format: 'structured'
        })
      });

      const result = await response.json();
      
      if (result.success) {
        this.saveToConversationHistory(query, result.data);
        return result.data;
      } else {
        throw new Error(result.error);
      }
    } catch (error) {
      console.error('Error asking question:', error);
      throw error;
    }
  }

  getConversationHistory() {
    try {
      const history = localStorage.getItem('conversation_history');
      return history ? JSON.parse(history) : [];
    } catch (error) {
      return [];
    }
  }

  saveToConversationHistory(query, response) {
    try {
      const history = this.getConversationHistory();
      history.push(
        { isUser: true, content: query, timestamp: new Date().toISOString() },
        { isUser: false, content: response.answer, timestamp: new Date().toISOString() }
      );
      
      // Keep only last 20 messages
      if (history.length > 20) {
        history.splice(0, history.length - 20);
      }
      
      localStorage.setItem('conversation_history', JSON.stringify(history));
    } catch (error) {
      console.error('Error saving conversation history:', error);
    }
  }

  getAuthToken() {
    // Implement your authentication logic
    return 'your_jwt_token';
  }
}

// React component
const LLaMAFinancialChat = () => {
  const [query, setQuery] = useState('');
  const [responses, setResponses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [apiService] = useState(new LLaMAFinancialAPI('https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com'));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    
    setLoading(true);
    try {
      const result = await apiService.askQuestion(query, {
        risk_tolerance: 'medium',
        portfolio_size: 5000
      });
      
      setResponses(prev => [...prev, {
        query,
        answer: result.answer,
        confidence: result.confidence,
        question_type: result.question_type,
        timestamp: new Date().toISOString()
      }]);
      
      setQuery('');
    } catch (error) {
      alert(`Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="llama-financial-chat">
      <div className="chat-messages">
        {responses.map((response, index) => (
          <div key={index} className="message">
            <div className="question">{response.query}</div>
            <div className="answer">{response.answer}</div>
            <div className="metadata">
              <span className="confidence">Confidence: {response.confidence}</span>
              <span className="type">Type: {response.question_type}</span>
            </div>
          </div>
        ))}
      </div>
      
      <form onSubmit={handleSubmit} className="chat-form">
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask me anything about crypto..."
          rows={3}
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Processing...' : 'Ask Question'}
        </button>
      </form>
    </div>
  );
};
```

## 🔄 Response Formats

### 1. Structured Format (Default)
Comprehensive response with detailed analysis, recommendations, and disclaimers.

### 2. Compact Format
Condensed response suitable for mobile interfaces and quick insights.

### 3. JSON Format
Raw data format for developers who want to process the response programmatically.

## 🧠 LLaMA.cpp Integration

### Overview
The API integrates with LLaMA.cpp to provide intelligent query understanding and routing. The LLaMA model (Qwen2.5-1.5B-Instruct) enhances the system's ability to understand natural language queries and route them to appropriate handlers.

### LLaMA Features
- **Intelligent Query Understanding**: AI-powered analysis of user queries
- **Context-Aware Routing**: Routes queries to appropriate handlers based on intent
- **Enhanced Reasoning**: Contextual analysis and reasoning for financial predictions
- **Dynamic Responses**: Adaptive responses based on current market conditions
- **Educational Content**: Comprehensive explanations with risk warnings

### LLaMA Server Setup
```bash
# Install LLaMA.cpp
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
make

# Download Qwen2.5-1.5B-Instruct model
wget https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf

# Start LLaMA server
./server -m qwen2.5-1.5b-instruct-q4_k_m.gguf --port 8080 --host 0.0.0.0
```

### LLaMA Configuration
```python
# Django settings.py
LLAMA_CPP_SERVER_URL = 'http://localhost:8080'
LLAMA_MODEL_NAME = 'Qwen2.5-1.5B-Instruct'
```

## 🛡️ Authentication & Security

### JWT Authentication
All endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer your_jwt_token
```

### Rate Limiting
- **Queries per minute**: 60
- **Concurrent requests**: 5
- **Session timeout**: 24 hours

### Data Privacy
- Conversation history is stored locally on the client
- No personal financial data is stored on the server
- All analysis is for educational purposes only

## 📊 Error Handling

### Common Error Responses

```json
{
  "success": false,
  "error": "Could not understand your query. Please try rephrasing.",
  "suggestion": "Try asking: 'What is the price of BTC?' or 'Give me 3 volatile crypto coins'"
}
```

### Error Codes
- `400`: Bad Request - Invalid input or malformed query
- `401`: Unauthorized - Missing or invalid authentication
- `429`: Too Many Requests - Rate limit exceeded
- `500`: Internal Server Error - Server-side processing error

## 🚀 Getting Started

### 1. Authentication
First, obtain a JWT token from your authentication system.

### 2. Test the API
```bash
curl -X POST "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/chat/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_jwt_token" \
  -d '{
    "query": "What are your capabilities?",
    "response_format": "structured"
  }'
```

### 3. Test Query Understanding
```bash
curl -X POST "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/test-query/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_jwt_token" \
  -d '{"query": "Give me 3 volatile crypto coins"}'
```

### 4. Get LLaMA Status
```bash
curl -X GET "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/llama-status/" \
  -H "Authorization: Bearer your_jwt_token"
```

## 🧪 Testing

### Example Queries to Test

1. **Capabilities**: "What are your capabilities?"
2. **Price**: "What is the price of BTC?"
3. **Prediction**: "Will ETH reach $5000 in 6 months?"
4. **Recommendation**: "Give me 3 volatile crypto coins"
5. **Analysis**: "Analyze the crypto market"
6. **General**: "Is BTC a good investment?"

### Test Script
```bash
#!/bin/bash

BASE_URL="https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com"
TOKEN="your_jwt_token"

# Test capabilities
curl -X POST "$BASE_URL/api/analysis/chat/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"query": "What are your capabilities?"}'

# Test price query
curl -X POST "$BASE_URL/api/analysis/chat/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"query": "What is the price of BTC?"}'

# Test recommendation
curl -X POST "$BASE_URL/api/analysis/chat/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"query": "Give me 3 volatile crypto coins"}'
```

## 🔮 Future Enhancements

### Planned Features
- **WebSocket Support**: Real-time streaming responses
- **Voice Integration**: Speech-to-text query input
- **Portfolio Integration**: Connect with user portfolios
- **Advanced Analytics**: More sophisticated ML models
- **Multi-language Support**: Support for multiple languages
- **Mobile SDKs**: Native mobile SDKs for iOS and Android

### Roadmap
- **Q1 2024**: WebSocket implementation
- **Q2 2024**: Voice integration
- **Q3 2024**: Portfolio integration
- **Q4 2024**: Advanced analytics and ML models

## ⚖️ Legal Disclaimer

**IMPORTANT**: This API provides educational and informational content only. It is not intended as financial advice, investment advice, or trading advice. Cryptocurrency investments are highly risky and volatile. Always do your own research and consult with qualified financial advisors before making investment decisions. The developers and operators of this API are not responsible for any financial losses or damages resulting from the use of this service.

---

**Built with ❤️ for the crypto community using LLaMA.cpp**

