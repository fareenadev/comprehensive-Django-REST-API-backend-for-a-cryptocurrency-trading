"""
Unified Financial API
Comprehensive API that handles question parsing, classification, and financial analysis
Supports both React Native and ReactJS frontends
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from django.utils import timezone

from .question_parser import QuestionParser
from .financial_advisor import FinancialAdvisor
from .analysis_service import TradingAnalysisService
from .structured_response_generator import get_response_generator
from .enhanced_analysis_service import EnhancedAnalysisService
from .advanced_ml_stack import EnhancedSignalStack
from .llama_capability_service import get_llama_capability_service

logger = logging.getLogger(__name__)


class UnifiedFinancialAPI:
    """
    Unified API that handles all financial questions and analysis
    Routes questions to appropriate analysis services based on question type
    """
    
    def __init__(self):
        self.question_parser = QuestionParser()
        self.financial_advisor = FinancialAdvisor()
        self.analysis_service = TradingAnalysisService()
        self.enhanced_service = EnhancedAnalysisService()
        self.enhanced_signal_stack = EnhancedSignalStack()
        self.response_generator = get_response_generator()
        self.llama_capability_service = get_llama_capability_service()
        
        # Supported question types and their handlers
        self.question_handlers = {
            'greeting': self._handle_greeting,
            'market_question': self._handle_market_question,
            'will_reach_multiplier': self._handle_will_reach_multiplier,
            'what_multiplier': self._handle_what_multiplier,
            'when_multiplier': self._handle_when_multiplier,
            'price_question': self._handle_price_question,
            'crypto_recommendation': self._handle_crypto_recommendation,
            'general_question': self._handle_general_question,
        }
        
        # Crypto symbols mapping
        self.crypto_symbols = {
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
        }
    
    async def process_question(self, 
                             question: str, 
                             user_context: Optional[Dict[str, Any]] = None,
                             conversation_history: Optional[List[Dict[str, Any]]] = None,
                             session_id: Optional[str] = None,
                             response_format: str = 'structured') -> Dict[str, Any]:
        """
        Main entry point for processing financial questions
        
        Args:
            question: Natural language question
            user_context: Optional user context (portfolio, risk tolerance, etc.)
            conversation_history: Previous conversation messages
            session_id: Session identifier for tracking
            response_format: 'structured', 'compact', or 'json'
        
        Returns:
            Comprehensive response with analysis and recommendations
        """
        try:
            logger.info(f"Processing question: {question[:100]}...")
            
            # Parse the question
            parsed_question = self.question_parser.parse_question(question, self.crypto_symbols)
            
            if not parsed_question:
                return self._create_error_response(
                    "Could not understand your question. Please try rephrasing.",
                    "Try asking: 'Will BTC be 10x in 1 year?' or 'How much will ETH be worth in 6 months?'"
                )
            
            # Extract parsed information
            question_type = parsed_question['question_type']
            symbol = parsed_question.get('symbol')
            target_multiplier = parsed_question.get('target_multiplier')
            timeframe_days = parsed_question.get('timeframe_days', 30)
            original_question = parsed_question['original_question']
            
            # Add conversation context if available
            if conversation_history:
                parsed_question['conversation_context'] = self._extract_conversation_context(conversation_history)
            
            # Route to appropriate handler
            if question_type in self.question_handlers:
                handler = self.question_handlers[question_type]
                result = await handler(
                    symbol=symbol,
                    target_multiplier=target_multiplier,
                    timeframe_days=timeframe_days,
                    original_question=original_question,
                    user_context=user_context,
                    conversation_history=conversation_history,
                    response_format=response_format
                )
            else:
                # Fallback to general question handler
                result = await self._handle_general_question(
                    symbol=symbol,
                    target_multiplier=target_multiplier,
                    timeframe_days=timeframe_days,
                    original_question=original_question,
                    user_context=user_context,
                    conversation_history=conversation_history,
                    response_format=response_format
                )
            
            # Add metadata
            result.update({
                'session_id': session_id,
                'timestamp': timezone.now().isoformat(),
                'question_type': question_type,
                'parsed_question': parsed_question,
                'response_format': response_format
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return self._create_error_response(
                "An error occurred while processing your question.",
                "Please try rephrasing your question or ask about a different cryptocurrency."
            )
    
    async def _handle_greeting(self, **kwargs) -> Dict[str, Any]:
        """Handle greeting questions with LLaMA-powered capability descriptions"""
        try:
            original_question = kwargs.get('original_question', '')
            
            # Use LLaMA-powered capability service for enhanced responses
            capability_result = await self.llama_capability_service.generate_capability_description('greeting')
            
            if capability_result.get('success', False):
                # Use LLaMA-enhanced description
                answer = capability_result['description']
                llama_enhanced = True
                llama_status = capability_result.get('llama_status', {})
            else:
                # Fallback to original financial advisor
                result = await self.financial_advisor._answer_greeting(original_question)
                answer = result['answer']
                llama_enhanced = False
                llama_status = {'healthy': False, 'status': 'offline'}
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'high',
                'data': {
                    'greeting_type': 'capability_description',
                    'llama_enhanced': llama_enhanced,
                    'llama_status': llama_status,
                    'system_capabilities': capability_result.get('reasoning', {})
                },
                'recommendations': [
                    "Try asking about specific cryptocurrencies",
                    "Ask for price predictions with timeframes",
                    "Request investment recommendations",
                    "Get market analysis and insights"
                ],
                'disclaimer': "This system provides educational analysis only. Not financial advice."
            }
        except Exception as e:
            logger.error(f"Error handling greeting: {e}")
            return self._create_error_response("Error processing greeting", "")
    
    async def _handle_market_question(self, **kwargs) -> Dict[str, Any]:
        """Handle general market questions"""
        try:
            # Get market overview
            market_analysis = await self._get_market_overview()
            
            answer = f"""📊 **Market Overview**

Current market conditions show:
- **Overall Trend**: {market_analysis.get('trend', 'Mixed signals')}
- **Volatility**: {market_analysis.get('volatility', 'Moderate')}
- **Sentiment**: {market_analysis.get('sentiment', 'Neutral')}

**Key Insights:**
{market_analysis.get('insights', 'Market analysis in progress...')}

**Top Performers:**
{market_analysis.get('top_performers', 'Loading performance data...')}

**Market Recommendations:**
- Monitor key support and resistance levels
- Consider dollar-cost averaging in volatile periods
- Stay informed about regulatory developments
- Diversify across different crypto sectors"""
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'medium',
                'data': market_analysis,
                'recommendations': [
                    "Monitor market trends daily",
                    "Set up price alerts for your holdings",
                    "Consider portfolio rebalancing monthly",
                    "Stay updated with crypto news"
                ],
                'disclaimer': "Market analysis is for educational purposes only. Past performance does not guarantee future results."
            }
        except Exception as e:
            logger.error(f"Error handling market question: {e}")
            return self._create_error_response("Error analyzing market conditions", "")
    
    async def _handle_will_reach_multiplier(self, **kwargs) -> Dict[str, Any]:
        """Handle 'Will X be Yx in Z time?' questions"""
        try:
            symbol = kwargs.get('symbol')
            target_multiplier = kwargs.get('target_multiplier')
            timeframe_days = kwargs.get('timeframe_days', 30)
            
            if not symbol or not target_multiplier:
                return self._create_error_response(
                    "Could not extract cryptocurrency symbol or target multiplier from your question.",
                    "Try asking: 'Will BTC be 10x in 1 year?'"
                )
            
            # Use financial advisor for will_reach questions
            result = await self.financial_advisor._answer_will_reach_multiplier(
                symbol, target_multiplier, timeframe_days, 
                await self._get_analysis_data(symbol, timeframe_days)
            )
            
            return result
        except Exception as e:
            logger.error(f"Error handling will_reach_multiplier: {e}")
            return self._create_error_response("Error analyzing target multiplier", "")
    
    async def _handle_what_multiplier(self, **kwargs) -> Dict[str, Any]:
        """Handle 'What will X be worth in Y time?' questions"""
        try:
            symbol = kwargs.get('symbol')
            timeframe_days = kwargs.get('timeframe_days', 30)
            response_format = kwargs.get('response_format', 'structured')
            
            if not symbol:
                return self._create_error_response(
                    "Could not extract cryptocurrency symbol from your question.",
                    "Try asking: 'How much will BTC be worth in 6 months?'"
                )
            
            # Use enhanced signal stack for comprehensive predictions
            result = await self.financial_advisor._answer_with_structured_format(
                symbol, timeframe_days, None
            )
            
            # Format response based on requested format
            if response_format == 'compact':
                result['answer'] = result.get('compact_answer', result['answer'])
            elif response_format == 'json':
                result['answer'] = result.get('data', {}).get('json_output', result['answer'])
            
            return result
        except Exception as e:
            logger.error(f"Error handling what_multiplier: {e}")
            return self._create_error_response("Error generating price prediction", "")
    
    async def _handle_when_multiplier(self, **kwargs) -> Dict[str, Any]:
        """Handle 'When will X reach Yx?' questions"""
        try:
            symbol = kwargs.get('symbol')
            target_multiplier = kwargs.get('target_multiplier')
            
            if not symbol or not target_multiplier:
                return self._create_error_response(
                    "Could not extract cryptocurrency symbol or target multiplier from your question.",
                    "Try asking: 'When will BTC reach 10x?'"
                )
            
            # Use financial advisor for when questions
            result = await self.financial_advisor._answer_when_multiplier(
                symbol, target_multiplier, 
                await self._get_analysis_data(symbol, 365)
            )
            
            return result
        except Exception as e:
            logger.error(f"Error handling when_multiplier: {e}")
            return self._create_error_response("Error analyzing timeline", "")
    
    async def _handle_price_question(self, **kwargs) -> Dict[str, Any]:
        """Handle current price questions"""
        try:
            symbol = kwargs.get('symbol')
            
            if not symbol:
                return self._create_error_response(
                    "Could not extract cryptocurrency symbol from your question.",
                    "Try asking: 'What is the current price of BTC?'"
                )
            
            # Get current price and basic analysis
            analysis_data = await self._get_analysis_data(symbol, 7)
            current_price = analysis_data.get('current_price', 0)
            
            answer = f"""💰 **Current Price Information**

**{symbol} Current Price**: ${current_price:,.2f}

**Recent Performance:**
- 24h Change: {analysis_data.get('change_24h', 'Loading...')}
- 7d Change: {analysis_data.get('change_7d', 'Loading...')}
- 30d Change: {analysis_data.get('change_30d', 'Loading...')}

**Market Data:**
- Market Cap: {analysis_data.get('market_cap', 'Loading...')}
- Volume (24h): {analysis_data.get('volume_24h', 'Loading...')}
- Circulating Supply: {analysis_data.get('circulating_supply', 'Loading...')}

**Technical Indicators:**
- RSI (14): {analysis_data.get('rsi', 'Loading...')}
- MACD: {analysis_data.get('macd', 'Loading...')}
- Support Level: {analysis_data.get('support', 'Loading...')}
- Resistance Level: {analysis_data.get('resistance', 'Loading...')}"""
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'high',
                'data': analysis_data,
                'recommendations': [
                    "Monitor price movements closely",
                    "Set up price alerts for key levels",
                    "Consider technical analysis for entry/exit points"
                ],
                'disclaimer': "Price information is for informational purposes only."
            }
        except Exception as e:
            logger.error(f"Error handling price question: {e}")
            return self._create_error_response("Error fetching price information", "")
    
    async def _handle_crypto_recommendation(self, **kwargs) -> Dict[str, Any]:
        """Handle crypto recommendation questions"""
        try:
            target_multiplier = kwargs.get('target_multiplier')
            timeframe_days = kwargs.get('timeframe_days', 365)
            
            # Use financial advisor for recommendations
            result = await self.financial_advisor._answer_crypto_recommendation(
                target_multiplier, timeframe_days
            )
            
            return result
        except Exception as e:
            logger.error(f"Error handling crypto recommendation: {e}")
            return self._create_error_response("Error generating recommendations", "")
    
    async def _handle_general_question(self, **kwargs) -> Dict[str, Any]:
        """Handle general questions about cryptocurrencies"""
        try:
            symbol = kwargs.get('symbol')
            timeframe_days = kwargs.get('timeframe_days', 30)
            original_question = kwargs.get('original_question', '')
            
            if not symbol:
                return self._create_error_response(
                    "Could not extract cryptocurrency symbol from your question.",
                    "Please mention a specific cryptocurrency (e.g., BTC, ETH, ADA)."
                )
            
            # Use financial advisor for general questions
            result = await self.financial_advisor._answer_general_question(
                symbol, timeframe_days, 
                await self._get_analysis_data(symbol, timeframe_days), 
                original_question
            )
            
            return result
        except Exception as e:
            logger.error(f"Error handling general question: {e}")
            return self._create_error_response("Error analyzing cryptocurrency", "")
    
    async def _get_analysis_data(self, symbol: str, timeframe_days: int) -> Dict[str, Any]:
        """Get comprehensive analysis data for a symbol"""
        try:
            # Get both historical and potential analysis
            history_task = self.analysis_service.get_history_analysis(symbol, min(timeframe_days * 2, 365))
            potential_task = self.analysis_service.get_potential_analysis(symbol, timeframe_days)
            
            history_data, potential_data = await asyncio.gather(history_task, potential_task)
            
            return {
                'symbol': symbol,
                'timeframe_days': timeframe_days,
                'history': history_data,
                'potential': potential_data,
                'current_price': history_data.get('ohlcv_summary', {}).get('current_price', 0)
            }
        except Exception as e:
            logger.error(f"Error getting analysis data for {symbol}: {e}")
            return {'error': str(e)}
    
    async def _get_market_overview(self) -> Dict[str, Any]:
        """Get overall market overview"""
        try:
            # This would integrate with market data APIs
            # For now, return mock data
            return {
                'trend': 'Mixed signals with slight bullish bias',
                'volatility': 'Moderate (30-40%)',
                'sentiment': 'Cautiously optimistic',
                'insights': [
                    'Bitcoin dominance holding steady around 40%',
                    'DeFi tokens showing renewed interest',
                    'Layer 2 solutions gaining traction',
                    'Institutional adoption continuing to grow'
                ],
                'top_performers': [
                    'ETH: +5.2% (24h)',
                    'SOL: +3.8% (24h)',
                    'ADA: +2.1% (24h)'
                ]
            }
        except Exception as e:
            logger.error(f"Error getting market overview: {e}")
            return {'error': str(e)}
    
    def _extract_conversation_context(self, conversation_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract relevant context from conversation history"""
        try:
            context = {
                'recent_topics': [],
                'mentioned_cryptos': set(),
                'investment_preferences': [],
                'previous_questions': []
            }
            
            # Analyze last 10 messages for context
            recent_messages = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
            
            for message in recent_messages:
                if message.get('isUser', False):
                    # Extract crypto symbols from user messages
                    parsed = self.question_parser.parse_question(message.get('content', ''), self.crypto_symbols)
                    if parsed and parsed.get('symbol'):
                        context['mentioned_cryptos'].add(parsed['symbol'])
                        context['previous_questions'].append({
                            'question': message.get('content', ''),
                            'type': parsed.get('question_type', ''),
                            'symbol': parsed.get('symbol', '')
                        })
            
            # Convert set to list for JSON serialization
            context['mentioned_cryptos'] = list(context['mentioned_cryptos'])
            
            return context
            
        except Exception as e:
            logger.error(f"Error extracting conversation context: {e}")
            return {}
    
    def _create_error_response(self, error_message: str, suggestion: str) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            'success': False,
            'error': error_message,
            'suggestion': suggestion,
            'timestamp': timezone.now().isoformat()
        }
    
    async def get_supported_questions(self) -> Dict[str, Any]:
        """Get list of supported question types and examples"""
        return {
            'supported_question_types': [
                {
                    'type': 'greeting',
                    'description': 'Greetings and general help',
                    'examples': ['Hello', 'What can you do?', 'Help']
                },
                {
                    'type': 'will_reach_multiplier',
                    'description': 'Will cryptocurrency reach a specific multiplier',
                    'examples': ['Will BTC be 10x in 1 year?', 'Can ETH reach 5x in 6 months?']
                },
                {
                    'type': 'what_multiplier',
                    'description': 'What will cryptocurrency be worth',
                    'examples': ['How much will BTC be worth in 6 months?', 'What will ETH price be in 1 year?']
                },
                {
                    'type': 'when_multiplier',
                    'description': 'When will cryptocurrency reach a target',
                    'examples': ['When will BTC reach 10x?', 'How long until ETH hits 5x?']
                },
                {
                    'type': 'price_question',
                    'description': 'Current price information',
                    'examples': ['What is the price of BTC?', 'How much is ETH worth?']
                },
                {
                    'type': 'crypto_recommendation',
                    'description': 'Cryptocurrency investment recommendations',
                    'examples': ['What crypto should I buy?', 'Best crypto for 10x returns?']
                },
                {
                    'type': 'general_question',
                    'description': 'General questions about cryptocurrencies',
                    'examples': ['Is BTC a good investment?', 'Should I buy ETH?']
                }
            ],
            'supported_cryptocurrencies': list(self.crypto_symbols.values()),
            'response_formats': ['structured', 'compact', 'json']
        }
    
    async def validate_question(self, question: str) -> Dict[str, Any]:
        """Validate if a question can be processed"""
        try:
            # Use question parser validation
            validation_result = self.question_parser.validate_question(question)
            
            # Additional validation
            if validation_result.get('valid', False):
                parsed = self.question_parser.parse_question(question, self.crypto_symbols)
                if parsed:
                    validation_result['parsed_info'] = {
                        'question_type': parsed.get('question_type'),
                        'symbol': parsed.get('symbol'),
                        'target_multiplier': parsed.get('target_multiplier'),
                        'timeframe_days': parsed.get('timeframe_days')
                    }
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error validating question: {e}")
            return {
                'valid': False,
                'reason': 'Validation error',
                'suggestion': 'Please try rephrasing your question'
            }


# Global instance
_unified_api = None

def get_unified_financial_api():
    """Get global unified financial API instance"""
    global _unified_api
    if _unified_api is None:
        _unified_api = UnifiedFinancialAPI()
    return _unified_api
