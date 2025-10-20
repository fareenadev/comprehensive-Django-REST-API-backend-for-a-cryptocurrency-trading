"""
LLaMA-Powered Query Router for Unified Financial API
Uses LLaMA.cpp to understand and route any type of financial query
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from django.utils import timezone

from model_llm.llama_extractor import LLaMAService
from .unified_financial_api import get_unified_financial_api
from .llama_capability_service import get_llama_capability_service

logger = logging.getLogger(__name__)


class LLaMAQueryRouter:
    """
    Enhanced query router that uses LLaMA.cpp to understand and route any financial query
    """
    
    def __init__(self):
        self.llama_service = LLaMAService()
        self.unified_api = get_unified_financial_api()
        self.capability_service = get_llama_capability_service()
        
        # Query understanding prompt template
        self.query_analysis_prompt = """
        Analyze this financial query and determine the best response approach:
        
        Query: "{query}"
        
        Determine:
        1. Query type (capabilities, price, prediction, recommendation, analysis, general)
        2. Cryptocurrency symbols mentioned
        3. Timeframe if specified
        4. Intent (what the user wants to know)
        5. Required data sources
        6. Response complexity level
        
        Respond with JSON:
        {{
            "query_type": "capabilities|price|prediction|recommendation|analysis|general",
            "symbols": ["BTC", "ETH"],
            "timeframe": "1d|7d|30d|90d|1y",
            "intent": "get_price|predict_price|get_recommendations|analyze_market|show_capabilities",
            "data_sources": ["market_data", "sentiment", "technical", "news"],
            "complexity": "simple|moderate|complex",
            "confidence": 0.0-1.0,
            "suggested_response": "brief|detailed|comprehensive"
        }}
        """
    
    async def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Use LLaMA.cpp to analyze and understand the query
        """
        try:
            # Check if LLaMA service is available
            llama_status = await self.llama_service.get_server_status()
            
            if not llama_status.get('healthy', False):
                return self._fallback_query_analysis(query)
            
            # Prepare analysis prompt
            analysis_prompt = self.query_analysis_prompt.format(query=query)
            
            # Use LLaMA to analyze the query
            analysis_result = await self._call_llama_analysis(analysis_prompt)
            
            if analysis_result.get('success', False):
                return {
                    'success': True,
                    'analysis': analysis_result['data'],
                    'method': 'llama_cpp',
                    'confidence': analysis_result['data'].get('confidence', 0.8)
                }
            else:
                return self._fallback_query_analysis(query)
                
        except Exception as e:
            logger.error(f"Error in LLaMA query analysis: {e}")
            return self._fallback_query_analysis(query)
    
    async def _call_llama_analysis(self, prompt: str) -> Dict[str, Any]:
        """
        Call LLaMA.cpp for query analysis
        """
        try:
            import aiohttp
            import json
            
            server_url = self.llama_service.extractor.server_url
            
            payload = {
                "prompt": prompt,
                "max_tokens": 300,
                "temperature": 0.1,
                "stop": ["\n", "```"],
                "stream": False
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{server_url}/completion",
                    json=payload,
                    timeout=30
                ) as response:
                    if response.status != 200:
                        return {'success': False, 'error': f'LLaMA server error: {response.status}'}
                    
                    result = await response.json()
                    completion = result.get('content', '').strip()
                    
                    # Try to parse JSON response
                    try:
                        import re
                        # Extract JSON from response
                        json_match = re.search(r'\{.*\}', completion, re.DOTALL)
                        if json_match:
                            analysis_data = json.loads(json_match.group(0))
                            return {
                                'success': True,
                                'data': analysis_data
                            }
                        else:
                            return {'success': False, 'error': 'No valid JSON found'}
                    except json.JSONDecodeError as e:
                        return {'success': False, 'error': f'JSON parsing error: {e}'}
                        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _fallback_query_analysis(self, query: str) -> Dict[str, Any]:
        """
        Fallback query analysis using rule-based approach
        """
        query_lower = query.lower()
        
        # Determine query type
        if any(word in query_lower for word in ['capabilities', 'what can you do', 'help', 'features']):
            query_type = 'capabilities'
            intent = 'show_capabilities'
        elif any(word in query_lower for word in ['price', 'cost', 'worth', 'value']):
            query_type = 'price'
            intent = 'get_price'
        elif any(word in query_lower for word in ['predict', 'forecast', 'will', 'be worth']):
            query_type = 'prediction'
            intent = 'predict_price'
        elif any(word in query_lower for word in ['recommend', 'should i buy', 'best crypto', 'invest']):
            query_type = 'recommendation'
            intent = 'get_recommendations'
        elif any(word in query_lower for word in ['analyze', 'analysis', 'market', 'volatile']):
            query_type = 'analysis'
            intent = 'analyze_market'
        else:
            query_type = 'general'
            intent = 'general_inquiry'
        
        # Extract symbols
        symbols = []
        crypto_symbols = self.unified_api.crypto_symbols
        for name, symbol in crypto_symbols.items():
            if name.lower() in query_lower or symbol.lower() in query_lower:
                symbols.append(symbol)
        
        # Extract timeframe
        timeframe = '30d'  # Default
        if any(word in query_lower for word in ['1 day', 'tomorrow', 'today']):
            timeframe = '1d'
        elif any(word in query_lower for word in ['week', '7 days']):
            timeframe = '7d'
        elif any(word in query_lower for word in ['month', '30 days']):
            timeframe = '30d'
        elif any(word in query_lower for word in ['year', '12 months']):
            timeframe = '1y'
        
        # Determine complexity
        if len(query.split()) > 10 or any(word in query_lower for word in ['detailed', 'comprehensive', 'analysis']):
            complexity = 'complex'
            suggested_response = 'comprehensive'
        elif len(query.split()) > 5:
            complexity = 'moderate'
            suggested_response = 'detailed'
        else:
            complexity = 'simple'
            suggested_response = 'brief'
        
        return {
            'success': True,
            'analysis': {
                'query_type': query_type,
                'symbols': symbols,
                'timeframe': timeframe,
                'intent': intent,
                'data_sources': ['market_data', 'sentiment', 'technical'],
                'complexity': complexity,
                'confidence': 0.7,
                'suggested_response': suggested_response
            },
            'method': 'fallback_heuristic',
            'confidence': 0.7
        }
    
    async def route_query(self, query: str, user_context: Dict = None, conversation_history: List = None) -> Dict[str, Any]:
        """
        Route query to appropriate handler based on LLaMA analysis
        """
        try:
            # Analyze the query
            analysis_result = await self.analyze_query(query)
            
            if not analysis_result.get('success', False):
                return {
                    'success': False,
                    'error': 'Could not analyze query',
                    'suggestion': 'Please try rephrasing your question'
                }
            
            analysis = analysis_result['analysis']
            query_type = analysis.get('query_type', 'general')
            
            # Route to appropriate handler
            if query_type == 'capabilities':
                return await self._handle_capabilities_query(query, analysis)
            elif query_type == 'price':
                return await self._handle_price_query(query, analysis, user_context)
            elif query_type == 'prediction':
                return await self._handle_prediction_query(query, analysis, user_context)
            elif query_type == 'recommendation':
                return await self._handle_recommendation_query(query, analysis, user_context)
            elif query_type == 'analysis':
                return await self._handle_analysis_query(query, analysis, user_context)
            else:
                return await self._handle_general_query(query, analysis, user_context)
                
        except Exception as e:
            logger.error(f"Error routing query: {e}")
            return {
                'success': False,
                'error': 'Query routing failed',
                'suggestion': 'Please try a different question'
            }
    
    async def _handle_capabilities_query(self, query: str, analysis: Dict) -> Dict[str, Any]:
        """
        Handle capabilities and help queries
        """
        try:
            # Use LLaMA capability service for enhanced descriptions
            capability_result = await self.capability_service.generate_capability_description('capabilities')
            
            if capability_result.get('success', False):
                return {
                    'success': True,
                    'answer': capability_result['description'],
                    'confidence': 'high',
                    'question_type': 'capabilities',
                    'data': {
                        'capabilities': capability_result,
                        'llama_enhanced': capability_result.get('llama_enhanced', False)
                    },
                    'recommendations': [
                        "Try asking about specific cryptocurrencies",
                        "Ask for price predictions or market analysis",
                        "Request investment recommendations"
                    ]
                }
            else:
                # Fallback capabilities response
                return {
                    'success': True,
                    'answer': """🤖 **AI Financial Advisor - Cryptocurrency Analysis System**

I'm your AI Financial Advisor, powered by advanced machine learning and real-time market data. Here's what I can do:

**📊 Price Information**
• Current cryptocurrency prices
• Historical price data and charts
• Market cap and volume analysis

**🔮 Predictions & Analysis**
• Price predictions with confidence intervals
• Technical analysis and indicators
• Market sentiment analysis
• Volatility and risk assessment

**💡 Investment Guidance**
• Cryptocurrency recommendations
• Portfolio optimization suggestions
• Risk-adjusted investment advice
• Market trend analysis

**📈 Market Intelligence**
• Real-time market data
• Social sentiment analysis
• News and event impact analysis
• Market regime classification

**Supported Cryptocurrencies**: BTC, ETH, ADA, DOT, LINK, LTC, XRP, BCH, BNB, SOL, MATIC, AVAX, ATOM, ALGO, VET, FIL, TRX, XLM, EOS, DOGE, SHIB, UNI, AAVE, COMP, MKR, CRV, LRC, ZRX, BAT, ENJ, MANA, SAND, AXS, CHZ, FLOW, NEAR, FTM and more.

**Example Questions**:
• "What's the current price of BTC?"
• "Will ETH reach $5000 in 6 months?"
• "Give me 3 volatile crypto coins"
• "Should I buy Bitcoin now?"
• "Analyze the crypto market"

Just ask me anything about cryptocurrency investments!""",
                    'confidence': 'high',
                    'question_type': 'capabilities',
                    'data': {
                        'supported_cryptocurrencies': list(self.unified_api.crypto_symbols.values()),
                        'capabilities': [
                            'Price information and analysis',
                            'Predictions and forecasting',
                            'Investment recommendations',
                            'Market sentiment analysis',
                            'Technical analysis',
                            'Risk assessment'
                        ]
                    }
                }
                
        except Exception as e:
            logger.error(f"Error handling capabilities query: {e}")
            return {
                'success': False,
                'error': 'Could not retrieve capabilities',
                'suggestion': 'Please try again later'
            }
    
    async def _handle_price_query(self, query: str, analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """
        Handle price-related queries
        """
        try:
            symbols = analysis.get('symbols', [])
            if not symbols:
                # Try to extract symbols from query
                symbols = self._extract_symbols_from_query(query)
            
            if not symbols:
                return {
                    'success': False,
                    'error': 'No cryptocurrency symbols found in query',
                    'suggestion': 'Please specify a cryptocurrency (e.g., "What is the price of BTC?")'
                }
            
            # Get price data for symbols
            price_data = []
            for symbol in symbols[:5]:  # Limit to 5 symbols
                try:
                    # Use existing crypto service
                    from crypto.services import CryptoDataService
                    crypto_service = CryptoDataService()
                    
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        market_data = loop.run_until_complete(
                            crypto_service.get_market_data(symbol)
                        )
                    finally:
                        loop.close()
                    
                    if market_data:
                        price_data.append({
                            'symbol': symbol,
                            'price': market_data.get('price', 0),
                            'change_24h': market_data.get('change_24h', 0),
                            'volume': market_data.get('volume', 0),
                            'market_cap': market_data.get('market_cap', 0),
                            'high_24h': market_data.get('high_24h', 0),
                            'low_24h': market_data.get('low_24h', 0)
                        })
                except Exception as e:
                    logger.error(f"Error getting price for {symbol}: {e}")
                    continue
            
            if not price_data:
                return {
                    'success': False,
                    'error': 'Could not retrieve price data',
                    'suggestion': 'Please try again or check if the cryptocurrency symbol is correct'
                }
            
            # Generate response
            if len(price_data) == 1:
                data = price_data[0]
                change_pct = data['change_24h']
                change_emoji = "📈" if change_pct > 0 else "📉" if change_pct < 0 else "➡️"
                
                answer = f"{change_emoji} **{data['symbol']} Current Price**: ${data['price']:,.2f}\n\n"
                answer += f"**24h Change**: {change_pct:+.2f}%\n"
                answer += f"**24h High**: ${data['high_24h']:,.2f}\n"
                answer += f"**24h Low**: ${data['low_24h']:,.2f}\n"
                answer += f"**Volume**: ${data['volume']:,.0f}\n"
                answer += f"**Market Cap**: ${data['market_cap']:,.0f}"
            else:
                answer = "📊 **Current Cryptocurrency Prices**\n\n"
                for data in price_data:
                    change_pct = data['change_24h']
                    change_emoji = "📈" if change_pct > 0 else "📉" if change_pct < 0 else "➡️"
                    answer += f"{change_emoji} **{data['symbol']}**: ${data['price']:,.2f} ({change_pct:+.2f}%)\n"
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'high',
                'question_type': 'price',
                'data': {
                    'prices': price_data,
                    'symbols': symbols
                },
                'recommendations': [
                    "Ask for price predictions",
                    "Request technical analysis",
                    "Get market sentiment analysis"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error handling price query: {e}")
            return {
                'success': False,
                'error': 'Could not retrieve price information',
                'suggestion': 'Please try again or check the cryptocurrency symbol'
            }
    
    async def _handle_prediction_query(self, query: str, analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """
        Handle prediction and forecasting queries
        """
        try:
            # Use existing unified API for predictions
            result = await self.unified_api.process_question(
                question=query,
                user_context=user_context or {},
                conversation_history=[],
                session_id=None,
                response_format='structured'
            )
            
            if result.get('success', True):
                return {
                    'success': True,
                    'answer': result.get('answer', 'Prediction analysis completed'),
                    'confidence': result.get('confidence', 'medium'),
                    'question_type': 'prediction',
                    'data': result.get('data', {}),
                    'recommendations': result.get('recommendations', []),
                    'disclaimer': result.get('disclaimer', '')
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Prediction failed'),
                    'suggestion': result.get('suggestion', 'Please try rephrasing your question')
                }
                
        except Exception as e:
            logger.error(f"Error handling prediction query: {e}")
            return {
                'success': False,
                'error': 'Could not generate prediction',
                'suggestion': 'Please try a different prediction question'
            }
    
    async def _handle_recommendation_query(self, query: str, analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """
        Handle investment recommendation queries
        """
        try:
            # Use existing unified API for recommendations
            result = await self.unified_api.process_question(
                question=query,
                user_context=user_context or {},
                conversation_history=[],
                session_id=None,
                response_format='structured'
            )
            
            if result.get('success', True):
                return {
                    'success': True,
                    'answer': result.get('answer', 'Recommendation analysis completed'),
                    'confidence': result.get('confidence', 'medium'),
                    'question_type': 'recommendation',
                    'data': result.get('data', {}),
                    'recommendations': result.get('recommendations', []),
                    'disclaimer': result.get('disclaimer', '')
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Recommendation failed'),
                    'suggestion': result.get('suggestion', 'Please try rephrasing your question')
                }
                
        except Exception as e:
            logger.error(f"Error handling recommendation query: {e}")
            return {
                'success': False,
                'error': 'Could not generate recommendations',
                'suggestion': 'Please try a different recommendation question'
            }
    
    async def _handle_analysis_query(self, query: str, analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """
        Handle market analysis queries
        """
        try:
            # Use existing unified API for analysis
            result = await self.unified_api.process_question(
                question=query,
                user_context=user_context or {},
                conversation_history=[],
                session_id=None,
                response_format='structured'
            )
            
            if result.get('success', True):
                return {
                    'success': True,
                    'answer': result.get('answer', 'Analysis completed'),
                    'confidence': result.get('confidence', 'medium'),
                    'question_type': 'analysis',
                    'data': result.get('data', {}),
                    'recommendations': result.get('recommendations', []),
                    'disclaimer': result.get('disclaimer', '')
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Analysis failed'),
                    'suggestion': result.get('suggestion', 'Please try rephrasing your question')
                }
                
        except Exception as e:
            logger.error(f"Error handling analysis query: {e}")
            return {
                'success': False,
                'error': 'Could not perform analysis',
                'suggestion': 'Please try a different analysis question'
            }
    
    async def _handle_general_query(self, query: str, analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """
        Handle general queries
        """
        try:
            # Use existing unified API for general queries
            result = await self.unified_api.process_question(
                question=query,
                user_context=user_context or {},
                conversation_history=[],
                session_id=None,
                response_format='structured'
            )
            
            if result.get('success', True):
                return {
                    'success': True,
                    'answer': result.get('answer', 'Query processed'),
                    'confidence': result.get('confidence', 'medium'),
                    'question_type': 'general',
                    'data': result.get('data', {}),
                    'recommendations': result.get('recommendations', []),
                    'disclaimer': result.get('disclaimer', '')
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Query processing failed'),
                    'suggestion': result.get('suggestion', 'Please try rephrasing your question')
                }
                
        except Exception as e:
            logger.error(f"Error handling general query: {e}")
            return {
                'success': False,
                'error': 'Could not process query',
                'suggestion': 'Please try a different question'
            }
    
    def _extract_symbols_from_query(self, query: str) -> List[str]:
        """
        Extract cryptocurrency symbols from query using pattern matching
        """
        symbols = []
        query_upper = query.upper()
        
        # Common crypto symbols
        crypto_symbols = self.unified_api.crypto_symbols
        
        for name, symbol in crypto_symbols.items():
            if symbol in query_upper or name.upper() in query_upper:
                symbols.append(symbol)
        
        return symbols


# Global instance
_query_router = None

def get_llama_query_router():
    """Get global LLaMA query router instance"""
    global _query_router
    if _query_router is None:
        _query_router = LLaMAQueryRouter()
    return _query_router

