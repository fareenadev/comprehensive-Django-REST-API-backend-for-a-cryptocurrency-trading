"""
Configuration settings for the Unified Financial API
"""

# API Configuration
API_CONFIG = {
    'version': '1.0.0',
    'name': 'Unified Financial API',
    'description': 'Comprehensive API for cryptocurrency financial analysis and question answering',
    
    # Rate limiting
    'rate_limits': {
        'questions_per_minute': 60,
        'batch_questions_per_request': 10,
        'concurrent_requests': 5,
        'max_question_length': 1000,
        'max_conversation_history': 20
    },
    
    # Response formats
    'supported_formats': ['structured', 'compact', 'json'],
    'default_format': 'structured',
    
    # Question types
    'supported_question_types': [
        'greeting',
        'market_question', 
        'will_reach_multiplier',
        'what_multiplier',
        'when_multiplier',
        'price_question',
        'crypto_recommendation',
        'general_question'
    ],
    
    # Cryptocurrency symbols
    'crypto_symbols': {
        'bitcoin': 'BTC', 'btc': 'BTC',
        'ethereum': 'ETH', 'eth': 'ETH',
        'cardano': 'ADA', 'ada': 'ADA',
        'polkadot': 'DOT', 'dot': 'DOT',
        'chainlink': 'LINK', 'link': 'LINK',
        'litecoin': 'LTC', 'ltc': 'LTC',
        'ripple': 'XRP', 'xrp': 'XRP',
        'bitcoin cash': 'BCH', 'bch': 'BCH',
        'binance coin': 'BNB', 'bnb': 'BNB',
        'solana': 'SOL', 'sol': 'SOL',
        'polygon': 'MATIC', 'matic': 'MATIC',
        'avalanche': 'AVAX', 'avax': 'AVAX',
        'cosmos': 'ATOM', 'atom': 'ATOM',
        'algorand': 'ALGO', 'algo': 'ALGO',
        'vechain': 'VET', 'vet': 'VET',
        'filecoin': 'FIL', 'fil': 'FIL',
        'tron': 'TRX', 'trx': 'TRX',
        'stellar': 'XLM', 'xlm': 'XLM',
        'eos': 'EOS',
        'dogecoin': 'DOGE', 'doge': 'DOGE',
        'shiba inu': 'SHIB', 'shib': 'SHIB',
        'uniswap': 'UNI', 'uni': 'UNI',
        'aave': 'AAVE', 'compound': 'COMP', 'comp': 'COMP',
        'maker': 'MKR', 'mkr': 'MKR',
        'curve': 'CRV', 'crv': 'CRV',
        'loopring': 'LRC', 'lrc': 'LRC',
        '0x': 'ZRX', 'zrx': 'ZRX',
        'basic attention token': 'BAT', 'bat': 'BAT',
        'enjin': 'ENJ', 'enj': 'ENJ',
        'decentraland': 'MANA', 'mana': 'MANA',
        'sandbox': 'SAND', 'sand': 'SAND',
        'axie infinity': 'AXS', 'axs': 'AXS',
        'chiliz': 'CHZ', 'chz': 'CHZ',
        'flow': 'FLOW', 'near': 'NEAR', 'fantom': 'FTM', 'ftm': 'FTM'
    },
    
    # Default timeframes
    'default_timeframes': {
        'will_reach_multiplier': 365,  # 1 year
        'what_multiplier': 180,        # 6 months
        'when_multiplier': 365,        # 1 year
        'general_question': 30         # 1 month
    },
    
    # Confidence thresholds
    'confidence_thresholds': {
        'high': 0.7,
        'medium': 0.5,
        'low': 0.3
    },
    
    # Error messages
    'error_messages': {
        'question_too_short': 'Question too short. Please ask a more detailed question.',
        'question_too_long': 'Question too long. Please keep it under 1000 characters.',
        'invalid_format': 'Invalid response format. Must be "structured", "compact", or "json".',
        'symbol_not_found': 'Could not identify cryptocurrency symbol. Please mention a specific crypto.',
        'parsing_failed': 'Could not understand your question. Please try rephrasing.',
        'analysis_failed': 'Could not analyze the cryptocurrency. Please try a different symbol.',
        'rate_limit_exceeded': 'Rate limit exceeded. Please wait before making more requests.',
        'authentication_required': 'Authentication required. Please provide a valid JWT token.',
        'server_error': 'Internal server error. Please try again later.'
    },
    
    # Success messages
    'success_messages': {
        'question_processed': 'Question processed successfully',
        'validation_completed': 'Question validation completed',
        'batch_processed': 'Batch processing completed',
        'suggestions_retrieved': 'Question suggestions retrieved',
        'symbols_retrieved': 'Cryptocurrency symbols retrieved successfully'
    },
    
    # Disclaimers
    'disclaimers': {
        'default': "This analysis is for educational purposes only and not financial advice. Cryptocurrency investments are highly risky and volatile. Always do your own research and consider your risk tolerance.",
        'high_risk': "⚠️ HIGH RISK WARNING: This analysis involves high-risk cryptocurrency investments. Only invest what you can afford to lose completely.",
        'speculative': "This is speculative analysis. Past performance does not guarantee future results. Cryptocurrency markets are highly unpredictable.",
        'not_advice': "This information is not financial advice. Please consult with qualified financial advisors before making investment decisions."
    }
}

# Frontend Integration Examples
FRONTEND_EXAMPLES = {
    'react_native': {
        'base_url': 'https://your-domain.com/api/analysis/',
        'endpoints': {
            'ask_question': 'ask/',
            'validate_question': 'validate-question/',
            'supported_questions': 'supported-questions/',
            'crypto_symbols': 'crypto-symbols/',
            'batch_questions': 'batch-questions/',
            'api_status': 'api-status/'
        },
        'headers': {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer {token}'
        }
    },
    'reactjs': {
        'base_url': 'https://your-domain.com/api/analysis/',
        'endpoints': {
            'ask_question': 'ask/',
            'validate_question': 'validate-question/',
            'supported_questions': 'supported-questions/',
            'crypto_symbols': 'crypto-symbols/',
            'batch_questions': 'batch-questions/',
            'api_status': 'api-status/'
        },
        'headers': {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer {token}'
        }
    }
}

# WebSocket Configuration (for future implementation)
WEBSOCKET_CONFIG = {
    'enabled': False,  # Currently disabled
    'url': 'ws://localhost:8000/ws/financial-analysis/',
    'heartbeat_interval': 30,  # seconds
    'reconnect_attempts': 5,
    'message_types': {
        'question': 'question',
        'response': 'response',
        'error': 'error',
        'heartbeat': 'heartbeat'
    }
}

# Caching Configuration
CACHE_CONFIG = {
    'question_parsing_ttl': 3600,  # 1 hour
    'analysis_results_ttl': 1800,  # 30 minutes
    'market_data_ttl': 300,        # 5 minutes
    'crypto_symbols_ttl': 86400,   # 24 hours
    'supported_questions_ttl': 86400  # 24 hours
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'logs/unified_api.log',
    'max_size': 10485760,  # 10MB
    'backup_count': 5
}

# Performance Monitoring
PERFORMANCE_CONFIG = {
    'enable_metrics': True,
    'metrics_endpoint': '/api/analysis/metrics/',
    'slow_query_threshold': 5.0,  # seconds
    'memory_usage_threshold': 0.8,  # 80%
    'cpu_usage_threshold': 0.8     # 80%
}
