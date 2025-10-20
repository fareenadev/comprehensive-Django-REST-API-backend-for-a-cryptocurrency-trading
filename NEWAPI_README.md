# Unified Financial API Documentation

## Overview

The Unified Financial API is a comprehensive solution that handles natural language questions about cryptocurrency investments and provides intelligent financial analysis. It supports both React Native and ReactJS frontends, offering a single endpoint for all financial queries.

## 🚀 Key Features

- **🧠 LLaMA.cpp Integration**: AI-powered reasoning engine for intelligent responses
- **🎯 Intelligent Query Analysis**: Single endpoint handles any type of query with AI understanding
- **💬 Conversational Financial Advisor**: Full conversational AI using all ML models
- **Natural Language Processing**: Understands complex financial questions in plain English
- **Question Classification**: Automatically categorizes questions into appropriate analysis types
- **Multi-Format Responses**: Supports structured, compact, and JSON response formats
- **Real-time Analysis**: Provides instant financial insights and predictions
- **Conversation Context**: Maintains conversation history for better responses
- **Batch Processing**: Handle multiple questions simultaneously
- **Comprehensive Coverage**: Supports all major cryptocurrencies and analysis types
- **Advanced ML Models**: XGBoost, LightGBM, CatBoost ensemble predictions
- **Social Sentiment Analysis**: FinBERT-powered Discord/Telegram sentiment analysis
- **🤖 AI Intent Detection**: LLaMA-powered analysis determines query intent and complexity
- **🔬 Full Container Integration**: Seamless use of all backend ML models and analysis services

## 🎯 Conversational Financial Advisor - Full AI Clinic

The API now includes a **Comprehensive Conversational Financial Advisor** that combines all backend ML models with advanced LLaMA.cpp reasoning for intelligent, contextual responses about your financial analysis system capabilities.

### 💡 What the Conversational Advisor Can Do:

The conversational endpoint provides comprehensive responses about:

#### **🧠 Advanced Machine Learning Models**
- **XGBoost, LightGBM, CatBoost**: Ensemble prediction models for crypto forecasting
- **FinBERT**: Real-time social media sentiment analysis from Discord/Telegram
- **Technical Analysis Suite**: RSI, MACD, Bollinger Bands, volume indicators
- **Risk Models**: VaR calculations, drawdown analysis, tail risk monitoring
- **Qwen LLaMA**: Advanced reasoning for conversational intelligence

#### **📊 Real-Time Data Integration**
- **Live Market Data**: CoinGecko, CryptoCompare, 15+ exchange feeds
- **Social Intelligence**: 24/7 Discord/Telegram/Reddit sentiment tracking
- **News Aggregation**: Real-time regulatory updates, partnerships
- **On-Chain Analytics**: Blockchain metrics, whale movements

#### **🎯 Investment Analysis Capabilities**
- **Price Forecasting**: Multi-timeframe predictions with confidence intervals
- **Portfolio Optimization**: Risk-adjusted allocation using modern portfolio theory
- **Market Timing**: Bull/bear regime detection with optimal entry/exit signals
- **Risk Management**: Position sizing, stop-loss recommendations
- **DCA Strategies**: Dollar-cost averaging optimization

### 🔄 Conversational Intelligence Flow:
```bash
# Ask capabilities
curl -X POST "your-domain.com/api/analysis/conversational/" \
  -d '{"query": "What do you do as a financial advisor?"}'

# Result: Comprehensive AI response about all capabilities, ML models, data sources, and analysis types
```

## 🎯 Intelligent Query Analysis (Existing + Enhanced)

The API also includes the enhanced **Intelligent Query Analyzer** that can handle **ANY type of query** about cryptocurrency finance and investments. This endpoint now routes to the conversational advisor for enhanced AI responses.

### Features:
- **🤖 AI Intent Detection**: Automatically classifies queries as greetings, predictions, advice, analysis, or information requests
- **🧠 Complexity Analysis**: Detects simple, medium, or complex queries and adjusts response accordingly
- **⚡ Smart Routing**: Routes queries to appropriate analysis services automatically
- **📊 Confidence Scoring**: LLaMA provides confidence scores for all analysis decisions
- **🔄 Fallback Support**: Works with or without LLaMA to ensure reliability

### Example: Instead of using multiple endpoints, one intelligent endpoint handles everything:

```bash
# This one endpoint handles any type of query:
curl -X POST "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/intelligent-query/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_jwt_token" \
  -d '{
    "query": "I'm thinking about buying Bitcoin, should I wait or buy now?",
    "user_context": {"risk_tolerance": "medium", "investment_amount": 5000},
    "response_format": "structured"
  }'
```

**Response**:
```json
{
  "success": true,
  "data": {
    "answer": "🤖 **AI-Powered Bitcoin Analysis**\n\nBased on your investment goals and risk tolerance...",
    "confidence": "high",
    "data": {
      "analysis_type": "advice",
      "llama_enhanced": true,
      "ai_reasoning": "LLaMA analysis detected investment advice request...",
      "query_complexity": "medium"
    }
  },
  "ai_enhanced": true,
  "analysis_type": "advice"
}
```

## 📋 Supported Question Types

### 1. Greeting Questions
**Purpose**: General greetings and help requests
**Examples**:
- "Hello"
- "What can you do?"
- "Help"

### 2. Will Reach Multiplier Questions
**Purpose**: Predict if a cryptocurrency will reach a specific multiplier
**Examples**:
- "Will BTC be 10x in 1 year?"
- "Can ETH reach 5x in 6 months?"
- "Is it possible for ADA to hit 3x in 3 months?"

### 3. What Multiplier Questions
**Purpose**: Predict what a cryptocurrency will be worth
**Examples**:
- "How much will BTC be worth in 6 months?"
- "What will ETH price be in 1 year?"
- "Predict SOL price in 30 days"

### 4. When Multiplier Questions
**Purpose**: Predict when a cryptocurrency will reach a target
**Examples**:
- "When will BTC reach 10x?"
- "How long until ETH hits 5x?"
- "When can I expect ADA to be 3x?"

### 5. Price Questions
**Purpose**: Get current price information
**Examples**:
- "What is the current price of BTC?"
- "How much is ETH worth?"
- "Show me ADA price"

### 6. Crypto Recommendation Questions
**Purpose**: Get investment recommendations
**Examples**:
- "What crypto should I buy?"
- "Best crypto for 10x returns?"
- "Which cryptocurrency to invest in?"

### 7. General Questions
**Purpose**: General questions about cryptocurrencies
**Examples**:
- "Is BTC a good investment?"
- "Should I buy ETH?"
- "Is ADA safe?"

## 🔧 API Endpoints

### Base URL
```
https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/
```

### 1. Ask Financial Question
**Endpoint**: `POST /ask/`
**Description**: Main endpoint for asking financial questions

**Request Body**:
```json
{
  "question": "Will BTC be 10x in 1 year?",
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
    "answer": "Based on current analysis, BTC has a 15.2% probability of reaching 10x ($650,000) within 1 year. This represents a CHALLENGING BUT POSSIBLE scenario...",
    "confidence": "medium",
    "question_type": "will_reach_multiplier",
    "data": {
      "symbol": "BTC",
      "current_price": 65000,
      "target_price": 650000,
      "target_multiplier": 10,
      "timeframe_days": 365,
      "probability": 0.152
    },
    "recommendations": [
      "High risk detected. Consider position sizing carefully.",
      "Always do your own research before investing."
    ],
    "disclaimer": "This analysis is for educational purposes only..."
  },
  "message": "Question processed successfully"
}
```

### 2. Get Supported Questions
**Endpoint**: `GET /supported-questions/`
**Description**: Get list of supported question types and examples

**Response**:
```json
{
  "success": true,
  "data": {
    "supported_question_types": [
      {
        "type": "will_reach_multiplier",
        "description": "Will cryptocurrency reach a specific multiplier",
        "examples": ["Will BTC be 10x in 1 year?", "Can ETH reach 5x in 6 months?"]
      }
    ],
    "supported_cryptocurrencies": ["BTC", "ETH", "ADA", "DOT", "LINK"],
    "response_formats": ["structured", "compact", "json"]
  }
}
```

### 3. Validate Question
**Endpoint**: `POST /validate-question/`
**Description**: Validate if a question can be processed

**Request Body**:
```json
{
  "question": "Will BTC be 10x in 1 year?"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "valid": true,
    "reason": "Question appears valid",
    "parsed_info": {
      "question_type": "will_reach_multiplier",
      "symbol": "BTC",
      "target_multiplier": 10,
      "timeframe_days": 365
    }
  }
}
```

### 4. Get Crypto Symbols
**Endpoint**: `GET /crypto-symbols/`
**Description**: Get list of supported cryptocurrency symbols

**Response**:
```json
{
  "success": true,
  "data": {
    "crypto_symbols": [
      {
        "name": "Bitcoin",
        "symbol": "BTC",
        "search_terms": ["bitcoin", "btc"]
      }
    ],
    "total_count": 50,
    "supported_symbols": ["BTC", "ETH", "ADA"]
  }
}
```

### 5. Batch Questions
**Endpoint**: `POST /batch-questions/`
**Description**: Process multiple questions in batch

**Request Body**:
```json
{
  "questions": [
    {
      "question": "Will BTC be 10x in 1 year?",
      "session_id": "session_1"
    },
    {
      "question": "How much will ETH be worth in 6 months?",
      "session_id": "session_2"
    }
  ],
  "user_context": {
    "risk_tolerance": "medium"
  },
  "response_format": "structured"
}
```

### 6. Get Question Suggestions
**Endpoint**: `POST /question-suggestions/`
**Description**: Get suggested questions for a specific cryptocurrency

**Request Body**:
```json
{
  "symbol": "BTC",
  "question_type": "will_reach_multiplier"
}
```

### 7. Get System Capabilities
**Endpoint**: `GET /system-capabilities/`
**Description**: Get comprehensive system capabilities with LLaMA-powered descriptions

**Response**:
```json
{
  "success": true,
  "data": {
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
    ],
    "data_sources": [
      "CoinGecko API",
      "CryptoCompare API",
      "Discord Crypto Channels",
      "Telegram Public Groups"
    ],
    "llama_status": {
      "healthy": true,
      "model": "Qwen2.5-1.5B-Instruct",
      "status": "online"
    }
  }
}
```

### 8. API Status
**Endpoint**: `GET /api-status/`
**Description**: Get API status and health information

### 9. Intelligent Query Analysis
**Endpoint**: `POST /intelligent-query/`
**Description**: AI-powered analysis of any query with LLaMA.cpp

**Request Body**:
```json
{
  "query": "What do you think about Bitcoin's future potential?",
  "user_context": {
    "risk_tolerance": "medium",
    "investment_amount": 10000
  },
  "conversation_history": [],
  "session_id": "session_123",
  "response_format": "structured"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "success": true,
    "answer": "🧠 **Bitcoin Future Analysis (AI-Enhanced)**...",
    "confidence": "high",
    "data": {
      "symbol": "BTC",
      "analysis_type": "prediction",
      "llama_enhanced": true,
      "ai_reasoning": "Advanced technical and sentiment analysis...",
      "llama_status": {
        "healthy": true,
        "model": "Qwen2.5-1.5B-Instruct",
        "status": "online"
      }
    }
  },
  "message": "Query analyzed intelligently",
  "ai_enhanced": true,
  "analysis_type": "prediction"
}
```

### 10. Intelligent Analysis Capabilities
**Endpoint**: `GET /intelligent-capabilities/`
**Description**: Get AI analysis capabilities and LLaMA status

**Response**:
```json
{
  "success": true,
  "data": {
    "query_analysis": {
      "llama_enhanced": true,
      "intent_classification": true,
      "complexity_detection": true,
      "ai_reasoning": true
    },
    "financial_analysis": {
      "prediction_capabilities": true,
      "technical_analysis": true,
      "sentiment_analysis": true,
      "risk_assessment": true
    },
    "llama_status": {
      "healthy": true,
      "model": "Qwen2.5-1.5B-Instruct",
      "status": "online"
    }
  }
}
```

### 11. Conversational Financial Advisor
**Endpoint**: `POST /conversational/`
**Description**: Conversational AI financial advisor using all ML models and LLaMA.cpp

**Request Body**:
```json
{
  "query": "What do you do as a financial advisor and what are your capabilities?",
  "user_context": {
    "experience": "intermediate",
    "risk_tolerance": "medium",
    "investment_amount": 10000
  },
  "conversation_history": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hello! How can I help with your crypto investments?"}
  ],
  "session_id": "user_session_123"
}
```

**Response**:
```json
{
  "success": true,
  "response": "🤖 **Advanced AI Financial Advisor - Powered by Machine Learning**\n\nAs your AI Financial Advisor, I specialize in comprehensive cryptocurrency analysis...",
  "data": {
    "conversational": true,
    "ai_enhanced": true,
    "contains_ml_models": true,
    "data_sources_used": true,
    "confidence": "high",
    "system_status": {
      "llama_enhanced": true,
      "ml_models_active": true,
      "real_time_data": true,
      "conversational_ai": true
    },
    "timestamp": "2024-01-15T10:30:00Z"
  },
  "session_id": "user_session_123",
  "message": "Conversational query processed successfully"
}
```

## 📱 Frontend Integration

### React Native Integration

```javascript
// Example React Native implementation
import AsyncStorage from '@react-native-async-storage/async-storage';

class FinancialAPIService {
  constructor(baseURL) {
    this.baseURL = baseURL;
    this.sessionId = null;
  }

  async askQuestion(question, userContext = {}) {
    try {
      // Get or create session ID
      if (!this.sessionId) {
        this.sessionId = await AsyncStorage.getItem('session_id') || 
                        `session_${Date.now()}`;
        await AsyncStorage.setItem('session_id', this.sessionId);
      }

      // Get conversation history
      const conversationHistory = await this.getConversationHistory();

      const response = await fetch(`${this.baseURL}/api/analysis/ask/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${await this.getAuthToken()}`,
        },
        body: JSON.stringify({
          question,
          user_context: userContext,
          conversation_history: conversationHistory,
          session_id: this.sessionId,
          response_format: 'structured'
        })
      });

      const result = await response.json();
      
      if (result.success) {
        // Save to conversation history
        await this.saveToConversationHistory(question, result.data);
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

  async saveToConversationHistory(question, response) {
    try {
      const history = await this.getConversationHistory();
      history.push(
        { isUser: true, content: question, timestamp: new Date().toISOString() },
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
const FinancialAPI = new FinancialAPIService('https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com');

const AskQuestionScreen = () => {
  const [question, setQuestion] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleAskQuestion = async () => {
    if (!question.trim()) return;
    
    setLoading(true);
    try {
      const result = await FinancialAPI.askQuestion(question, {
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
        value={question}
        onChangeText={setQuestion}
        placeholder="Ask a financial question..."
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

class FinancialAPIService {
  constructor(baseURL) {
    this.baseURL = baseURL;
    this.sessionId = localStorage.getItem('session_id') || `session_${Date.now()}`;
    localStorage.setItem('session_id', this.sessionId);
  }

  async askQuestion(question, userContext = {}) {
    try {
      const conversationHistory = this.getConversationHistory();

      const response = await fetch(`${this.baseURL}/api/analysis/ask/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.getAuthToken()}`,
        },
        body: JSON.stringify({
          question,
          user_context: userContext,
          conversation_history: conversationHistory,
          session_id: this.sessionId,
          response_format: 'structured'
        })
      });

      const result = await response.json();
      
      if (result.success) {
        this.saveToConversationHistory(question, result.data);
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

  saveToConversationHistory(question, response) {
    try {
      const history = this.getConversationHistory();
      history.push(
        { isUser: true, content: question, timestamp: new Date().toISOString() },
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
const FinancialChat = () => {
  const [question, setQuestion] = useState('');
  const [responses, setResponses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [apiService] = useState(new FinancialAPIService('https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com'));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;
    
    setLoading(true);
    try {
      const result = await apiService.askQuestion(question, {
        risk_tolerance: 'medium',
        portfolio_size: 5000
      });
      
      setResponses(prev => [...prev, {
        question,
        answer: result.answer,
        confidence: result.confidence,
        timestamp: new Date().toISOString()
      }]);
      
      setQuestion('');
    } catch (error) {
      alert(`Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="financial-chat">
      <div className="chat-messages">
        {responses.map((response, index) => (
          <div key={index} className="message">
            <div className="question">{response.question}</div>
            <div className="answer">{response.answer}</div>
            <div className="confidence">Confidence: {response.confidence}</div>
          </div>
        ))}
      </div>
      
      <form onSubmit={handleSubmit} className="chat-form">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a financial question..."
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

## 🛡️ Authentication & Security

### JWT Authentication
All endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer your_jwt_token
```

### Rate Limiting
- **Questions per minute**: 60
- **Batch questions per request**: 10
- **Concurrent requests**: 5

### Data Privacy
- Conversation history is stored locally on the client
- No personal financial data is stored on the server
- All analysis is for educational purposes only

## 📊 Error Handling

### Common Error Responses

```json
{
  "success": false,
  "error": "Could not understand your question. Please try rephrasing.",
  "suggestion": "Try asking: 'Will BTC be 10x in 1 year?' or 'How much will ETH be worth in 6 months?'"
}
```

### Error Codes
- `400`: Bad Request - Invalid input or malformed question
- `401`: Unauthorized - Missing or invalid authentication
- `429`: Too Many Requests - Rate limit exceeded
- `500`: Internal Server Error - Server-side processing error

## 🚀 Getting Started

### 1. Authentication
First, obtain a JWT token from your authentication system.

### 2. Test the API
```bash
curl -X POST "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/ask/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_jwt_token" \
  -d '{
    "question": "Will BTC be 10x in 1 year?",
    "response_format": "structured"
  }'
```

### 3. Validate Questions
```bash
curl -X POST "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/validate-question/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_jwt_token" \
  -d '{"question": "Will BTC be 10x in 1 year?"}'
```

### 4. Get Supported Questions
```bash
curl -X GET "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/supported-questions/" \
  -H "Authorization: Bearer your_jwt_token"
```

## 🧠 LLaMA.cpp Integration

### Overview
The Unified Financial API integrates with LLaMA.cpp to provide intelligent, context-aware responses about system capabilities and financial analysis. The LLaMA model (Qwen2.5-1.5B-Instruct) enhances the system's ability to explain its capabilities and provide detailed reasoning for predictions.

### LLaMA Features
- **Intelligent Capability Descriptions**: AI-powered explanations of what the system can do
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

### LLaMA Status Endpoint
```bash
curl -X GET "https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/system-capabilities/" \
  -H "Authorization: Bearer your_jwt_token"
```

## 🔧 Configuration

### Environment Variables
```bash
# Django settings
DEBUG=False
SECRET_KEY=your_secret_key
ALLOWED_HOSTS=your-domain.com

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# Redis (for caching)
REDIS_URL=redis://localhost:6379/0

# External APIs
COINGECKO_API_KEY=your_coingecko_key
CRYPTOCOMPARE_API_KEY=your_cryptocompare_key

# LLaMA.cpp Integration
LLAMA_CPP_SERVER_URL=http://localhost:8080
LLAMA_MODEL_NAME=Qwen2.5-1.5B-Instruct
```

### Django Settings
```python
# settings.py
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'rest_framework',
    'analysis',
    # ... other apps
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20
}
```

## 📈 Performance Optimization

### Caching Strategy
- Question parsing results are cached for 1 hour
- Analysis results are cached for 30 minutes
- Market data is cached for 5 minutes

### Database Optimization
- Use connection pooling for database connections
- Implement read replicas for analysis queries
- Use database indexes on frequently queried fields

### API Optimization
- Implement response compression (gzip)
- Use CDN for static assets
- Implement request/response logging

## 🧪 Testing

### Unit Tests
```bash
python manage.py test analysis.tests.test_unified_api
```

### Integration Tests
```bash
python manage.py test analysis.tests.test_integration
```

### Load Testing
```bash
# Using Apache Bench
ab -n 1000 -c 10 -H "Authorization: Bearer your_jwt_token" \
  -H "Content-Type: application/json" \
  -p test_question.json \
  https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/analysis/ask/
```

## 📝 Changelog

### Version 1.0.0 (2024-01-15)
- Initial release of Unified Financial API
- Support for 7 question types
- Multiple response formats
- Batch processing capabilities
- React Native and ReactJS integration examples

## 🤝 Support

### Documentation
- API Documentation: `/api/analysis/supported-questions/`
- Status Endpoint: `/api/analysis/api-status/`
- Health Check: `/api/analysis/health/`

### Contact
- Email: support@your-domain.com
- GitHub Issues: https://github.com/your-repo/issues
- Documentation: https://docs.your-domain.com

## ⚖️ Legal Disclaimer

**IMPORTANT**: This API provides educational and informational content only. It is not intended as financial advice, investment advice, or trading advice. Cryptocurrency investments are highly risky and volatile. Always do your own research and consult with qualified financial advisors before making investment decisions. The developers and operators of this API are not responsible for any financial losses or damages resulting from the use of this service.

## 🔮 Future Enhancements

### Planned Features
- **WebSocket Support**: Real-time streaming responses
- **Voice Integration**: Speech-to-text question input
- **Portfolio Integration**: Connect with user portfolios
- **Advanced Analytics**: More sophisticated ML models
- **Multi-language Support**: Support for multiple languages
- **Mobile SDKs**: Native mobile SDKs for iOS and Android

### Roadmap
- **Q1 2024**: WebSocket implementation
- **Q2 2024**: Voice integration
- **Q3 2024**: Portfolio integration
- **Q4 2024**: Advanced analytics and ML models

---

**Built with ❤️ for the crypto community**
