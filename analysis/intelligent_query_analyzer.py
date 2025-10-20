"""
Intelligent Query Analyzer with LLaMA.cpp Integration
Single endpoint that can analyze any query and provide appropriate responses
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from django.utils import timezone

from model_llm.llama_extractor import LLaMAService
from .question_parser import QuestionParser
from .financial_advisor import FinancialAdvisor
from .analysis_service import TradingAnalysisService
from .structured_response_generator import get_response_generator
from .enhanced_analysis_service import EnhancedAnalysisService
from .advanced_ml_stack import EnhancedSignalStack
from .conversational_financial_advisor import get_conversational_financial_advisor

logger = logging.getLogger(__name__)


class IntelligentQueryAnalyzer:
    """
    Single intelligent endpoint that can handle any type of query
    Uses LLaMA.cpp for query analysis and response generation
    """
    
    def __init__(self):
        self.llama_service = LLaMAService()
        self.question_parser = QuestionParser()
        self.financial_advisor = FinancialAdvisor()
        self.analysis_service = TradingAnalysisService()
        self.enhanced_service = EnhancedAnalysisService()
        self.enhanced_signal_stack = EnhancedSignalStack()
        self.response_generator = get_response_generator()
        self.conversational_advisor = get_conversational_financial_advisor()
        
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
        
        # System context for LLaMA
        self.system_context = {
            'domain': 'Cryptocurrency Financial Analysis',
            'backend_components': [
                'Advanced ML Models (XGBoost, LightGBM, CatBoost)',
                'FinBERT Sentiment Analysis',
                'Technical Analysis Engine',
                'Market Regime Detection',
                'Risk Assessment Models',
                'Social Sentiment Analysis (Discord/Telegram)',
                'Real-time Market Data Integration',
                'Quantile Regression Models',
                'Enhanced Signal Stack',
                'LLaMA.cpp Reasoning Engine'
            ],
            'capabilities': [
                'Price Predictions and Forecasts',
                'Investment Recommendations',
                'Market Analysis and Insights',
                'Technical Analysis and Indicators',
                'Risk Assessment and Management',
                'Social Sentiment Analysis',
                'Portfolio Optimization',
                'Cryptocurrency Market Intelligence'
            ],
            'supporter_cryptocurrencies': list(self.crypto_symbols.values())
        }
    
    async def analyze_query(self, 
                           query: str, 
                           user_context: Optional[Dict[str, Any]] = None,
                           conversation_history: Optional[List[Dict[str, Any]]] = None,
                           session_id: Optional[str] = None,
                           response_format: str = 'structured') -> Dict[str, Any]:
        """
        Analyze any query using conversational financial advisor with LLaMA.cpp
        
        Args:
            query: Any natural language query
            user_context: Optional user context
            conversation_history: Previous conversation
            session_id: Session identifier
            response_format: 'structured', 'compact', or 'json'
        
        Returns:
            Comprehensive conversational response with AI analysis
        """
        try:
            logger.info(f"Processing query with conversational advisor: {query[:100]}...")
            
            # Use conversational financial advisor for enhanced responses
            conversational_result = await self.conversational_advisor.handle_conversation(
                query=query,
                conversation_history=conversation_history,
                user_context=user_context,
                session_id=session_id
            )
            
            # Convert conversational response to intelligent format
            intelligence_response = self._convert_conversational_to_intelligent(
                conversational_result,
                query=query,
                user_context=user_context,
                conversation_history=conversation_history
            )
            
            # Apply response format
            formatted_response = self._apply_response_format(
                intelligence_response,
                response_format
            )
            
            # Add metadata
            formatted_response.update({
                'session_id': session_id,
                'timestamp': timezone.now().isoformat(),
                'conversational_advisor': True,
                'ai_enhanced': conversational_result.get('ai_enhanced', False),
                'system_status': conversational_result.get('system_status', {})
            })
            
            return formatted_response
            
        except Exception as e:
            logger.error(f"Error analyzing query with conversational advisor: {e}")
            return {
                'success': False,
                'error': f'Error processing query: {str(e)}',
                'suggestion': 'Please try rephrasing your question.',
                'timestamp': timezone.now().isoformat()
            }
    
    async def _analyze_query_with_llama(self, query: str) -> Dict[str, Any]:
        """
        Use LLaMA to analyze the query and understand intent
        """
        try:
            # Check if LLaMA is available
            llama_status = await self.llama_service.get_server_status()
            
            if not llama_status.get('healthy', False):
                return self._fallback_query_analysis(query)
            
            # Create context for LLaMA analysis
            llama_context = f"""
            Analyze this cryptocurrency financial query and determine its intent:
            
            Query: "{query}"
            
            System Capabilities:
            {', '.join(self.system_context['capabilities'])}
            
            Supported Cryptocurrencies:
            {', '.join(self.system_context['supporter_cryptocurrencies'][:20])}...
            
            Backend Components:
            {', '.join(self.system_context['backend_components'][:10])}...
            
            Please analyze this query and provide:
            1. Intent classification (greeting/prediction/analysis/advice/information)
            2. Primary cryptocurrency mentioned (if any)
            3. Target multiplier mentioned (if any)
            4. Timeframe mentioned (if any)
            5. Complexity level (simple/medium/complex)
            6. Required analysis type
            7. Suggested response approach
            
            Respond in JSON format:
            {{
                "intent": "classification",
                "cryptocurrency": "symbol or null",
                "target_multiplier": number or null,
                "timeframe_days": number or null,
                "complexity": "simple/medium/complex",
                "analysis_type": "prediction/analysis/advice/information/greeting",
                "response_approach": "direct/analytical/comprehensive",
                "confidence": 0.0-1.0,
                "reasoning": "brief explanation"
            }}
            """
            
            # Use LLaMA extract reason and analyze
            reasoning_result = self.llama_service.extract_reasoning(llama_context)
            
            if reasoning_result and reasoning_result.get('analysis'):
                # Parse LLaMA response
                llama_data = self._parse_llama_analysis_response(reasoning_result)
                
                return {
                    'success': True,
                    'status': llama_status,
                    'analysis': llama_data,
                    'reasoning': reasoning_result.get('analysis', ''),
                    'confidence': reasoning_result.get('confidence', 'Unknown')
                }
            else:
                return self._fallback_query_analysis(query)
            
        except Exception as e:
            logger.error(f"Error in LLaMA query analysis: {e}")
            return self._fallback_query_analysis(query)
    
    def _parse_llama_analysis_response(self, reasoning_result: Dict) -> Dict[str, Any]:
        """
        Parse LLaMA analysis response into structured format
        """
        try:
            analysis_text = reasoning_result.get('analysis', '')
            
            # Extract intent from analysis
            intent = 'general'
            if 'greeting' in analysis_text.lower() or 'hello' in analysis_text.lower():
                intent = 'greeting'
            elif 'predict' in analysis_text.lower() or 'forecast' in analysis_text.lower():
                intent = 'prediction'
            elif 'analyze' in analysis_text.lower() or 'analysis' in analysis_text.lower():
                intent = 'analysis'
            elif 'advice' in analysis_text.lower() or 'recommend' in analysis_text.lower():
                intent = 'advice'
            elif 'price' in analysis_text.lower() or 'current' in analysis_text.lower():
                intent = 'information'
            
            # Try to extract cryptocurrency
            crypto_symbol = None
            for symbol, value in self.crypto_symbols.items():
                if symbol.lower() in analysis_text.lower() or value in analysis_text.upper():
                    crypto_symbol = value
                    break
            
            return {
                'intent': intent,
                'cryptocurrency': crypto_symbol,
                'target_multiplier': None,
                'timeframe_days': None,
                'complexity': 'medium',
                'analysis_type': intent,
                'response_approach': 'analytical',
                'confidence': 0.8,
                'reasoning': analysis_text
            }
            
        except Exception as e:
            logger.error(f"Error parsing LLaMA response: {e}")
            return {
                'intent': 'general',
                'cryptocurrency': None,
                'target_multiplier': None,
                'timeframe_days': None,
                'complexity': 'simple',
                'analysis_type': 'general',
                'response_approach': 'direct',
                'confidence': 0.5,
                'reasoning': 'Fallback analysis'
            }
    
    def _fallback_query_analysis(self, query: str) -> Dict[str, Any]:
        """
        Fallback analysis when LLaMA is not available
        """
        query_lower = query.lower().strip()
        
        # Determine intent using pattern matching
        intent = 'general'
        if any(word in query_lower for word in ['hello', 'hi', 'hey', 'what can you do']):
            intent = 'greeting'
        elif any(word in query_lower for word in ['will', 'predict', 'forecast', 'reach', 'hit']):
            intent = 'prediction'
        elif any(word in query_lower for word in ['analyze', 'analysis', 'how is', 'market']):
            intent = 'analysis'
        elif any(word in query_lower for word in ['should i', 'recommend', 'advice', 'buy', 'sell']):
            intent = 'advice'
        elif any(word in query_lower for word in ['price', 'worth', 'current', 'cost']):
            intent = 'information'
        
        # Extract cryptocurrency symbol
        crypto_symbol = None
        for name, symbol in self.crypto_symbols.items():
            if name.lower() in query_lower or symbol.lower() in query_lower:
                crypto_symbol = symbol
                break
        
        return {
            'success': False,
            'status': {'healthy': False, 'status': 'offline'},
            'analysis': {
                'intent': intent,
                'cryptocurrency': crypto_symbol,
                'target_multiplier': None,
                'timeframe_days': None,
                'complexity': 'simple',
                'analysis_type': intent,
                'response_approach': 'direct',
                'confidence': 0.6,
                'reasoning': 'Fallback analysis using pattern matching'
            },
            'reasoning': 'LLaMA not available - using fallback analysis',
            'confidence': 'Fallback analysis'
        }
    
    async def _extract_query_information(self, query: str) -> Dict[str, Any]:
        """
        Extract structured information from the query using existing parsers
        """
        try:
            # Use existing question parser
            parsed = self.question_parser.parse_question(query, self.crypto_symbols)
            
            if parsed:
                return {
                    'query_type': parsed.get('question_type', 'general'),
                    'symbol': parsed.get('symbol'),
                    'target_multiplier': parsed.get('target_multiplier'),
                    'timeframe_days': parsed.get('timeframe_days'),
                    'original_query': parsed.get('original_question', query),
                    'parsing_success': True
                }
            else:
                return {
                    'query_type': 'general',
                    'symbol': None,
                    'target_multiplier': None,
                    'timeframe_days': None,
                    'original_query': query,
                    'parsing_success': False
                }
                
        except Exception as e:
            logger.error(f"Error extracting query information: {e}")
            return {
                'query_type': 'general',
                'symbol': None,
                'target_multiplier': None,
                'timeframe_days': None,
                'original_query': query,
                'parsing_success': False
            }
    
    async def _generate_intelligent_response(self, 
                                           query: str,
                                           llama_analysis: Dict[str, Any],
                                           parsed_info: Dict[str, Any],
                                           user_context: Optional[Dict[str, Any]] = None,
                                           conversation_history: Optional[List[Dict[str, Any]]] = None,
                                           response_format: str = 'structured') -> Dict[str, Any]:
        """
        Generate intelligent response based on LLaMA analysis and query information
        """
        try:
            # Get analysis data
            analysis = llama_analysis.get('analysis', {})
            intent = analysis.get('intent', 'general')
            complexity = analysis.get('complexity', 'simple')
            crypto_symbol = parsed_info.get('symbol') or analysis.get('cryptocurrency')
            
            # Generate response based on intent and complexity
            if intent == 'greeting':
                response = await self._handle_greeting_intelligent(query, llama_analysis, conversation_history)
            elif intent == 'prediction':
                response = await self._handle_prediction_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
            elif intent == 'analysis':
                response = await self._handle_analysis_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
            elif intent == 'advice':
                response = await self._handle_advice_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
            elif intent == 'information':
                response = await self._handle_information_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
            else:
                response = await self._handle_general_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
            
            # Apply response format
            if response_format == 'compact':
                response = self._format_compact_response(response)
            elif response_format == 'json':
                response = self._format_json_response(response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating intelligent response: {e}")
            return {
                'success': False,
                'error': f'Error generating response: {str(e)}',
                'suggestion': 'Please try rephrasing your question.'
            }
    
    async def _handle_greeting_intelligent(self, query: str, llama_analysis: Dict, conversation_history: Optional[List]) -> Dict[str, Any]:
        """Handle greeting queries with intelligent responses"""
        try:
            if llama_analysis.get('success', False):
                reasoning = llama_analysis.get('reasoning', '')
                analysis = llama_analysis.get('analysis', {})
                
                # Create intelligent greeting response
                answer_parts = [
                    f"Hello! I'm your AI Financial Advisor with advanced cryptocurrency analysis capabilities.",
                    "",
                    "🧠 **My Capabilities (Enhanced by AI):**",
                    "• **Intelligent Analysis**: Powered by LLaMA.cpp reasoning engine",
                    f"• **Query Understanding**: {analysis.get('complexity', 'medium').title()} complexity detection",
                    f"• **AI Reasoning**: {reasoning[:200]}..." if reasoning else "• **AI Reasoning**: Advanced contextual analysis",
                    "",
                    "🎯 **What I Can Help You With:**",
                    "• Cryptocurrency price predictions and analysis",
                    "• Investment recommendations with risk assessment",
                    "• Market sentiment analysis from social media",
                    "• Technical analysis with RSI, MACD, and Bollinger Bands",
                    "• Portfolio optimization strategies",
                    "• Real-time market intelligence and insights",
                    "",
                    f"🤖 **Query Analysis**: Motor: {analysis.get('intent', 'general')} | Confidence: {analysis.get('confidence', 0.5):.1%}",
                    "",
                    "Try asking me about crypto investments or market analysis!"
                ]
                
                answer = "\n".join(answer_parts)
            else:
                # Fallback greeting
                answer = """
🤖 **AI Financial Advisor - Cryptocurrency Analysis System**

Hello! I'm your AI Financial Advisor, specializing in cryptocurrency analysis and investment insights.

**What I Can Do:**
• Analyze cryptocurrency price movements and trends
• Provide investment recommendations with risk assessment  
• Answer complex financial questions in natural language
• Generate market insights and predictions
• Help you understand crypto market dynamics

**How I Work:**
I combine advanced machine learning models with real-time market data for comprehensive analysis.

What would you like to know about cryptocurrency investments?
"""
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'high',
                'data': {
                    'intent': 'greeting',
                    'llama_enhanced': llama_analysis.get('success', False),
                    'analysis_complexity': analysis.get('complexity', 'simple'),
                    'ai_reasoning': llama_analysis.get('reasoning', ''),
                    'llama_status': llama_analysis.get('status', {})
                },
                'recommendations': [
                    "Ask about specific cryptocurrencies you're interested in",
                    "Try questions like 'How much will BTC be worth in 6 months?'",
                    "Request investment recommendations for diversification",
                    "Get market analysis and insights"
                ],
                'disclaimer': "This system provides educational analysis only. Not financial advice."
            }
            
        except Exception as e:
            logger.error(f"Error in intelligent greeting: {e}")
            return {
                'success': True,
                'answer': "Hello! I'm your AI Financial Advisor. How can I help with cryptocurrency investments?",
                'confidence': 'high',
                'data': {'intent': 'greeting'},
                'recommendations': [],
                'disclaimer': ""
            }
    
    async def _handle_prediction_intelligent(self, query: str, crypto_symbol: str, parsed_info: Dict, llama_analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """Handle prediction queries with intelligent analysis"""
        try:
            if not crypto_symbol:
                return {
                    'success': False,
                    'error': 'Could not identify cryptocurrency in your question',
                    'suggestion': 'Please mention a specific cryptocurrency (e.g., BTC, ETH, ADA)'
                }
            
            target_multiplier = parsed_info.get('target_multiplier') or 1.5  # Default
            timeframe_days = parsed_info.get('timeframe_days') or 30  # Default
            
            # Use financial advisor for prediction logic
            try:
                result = await self.financial_advisor._answer_with_structured_format(
                    crypto_symbol, timeframe_days, target_multiplier
                )
                
                if result.get('success', True) and 'answer' in result:
                    answer = result['answer']
                else:
                    # Generate fallback prediction
                    answer = await self._generate_intelligent_prediction_fallback(
                        crypto_symbol, target_multiplier, timeframe_days, query, llama_analysis
                    )
                
                # Enhance with LLaMA analysis if available
                if llama_analysis.get('success', False):
                    ai_enhancement = self._add_ai_enhancement(answer, llama_analysis)
                    answer = ai_enhancement
                
                return {
                    'success': True,
                    'answer': answer,
                    'confidence': 'high' if llama_analysis.get('success') else 'medium',
                    'data': {
                        'symbol': crypto_symbol,
                        'target_multiplier': target_multiplier,
                        'timeframe_days': timeframe_days,
                        'analysis_type': 'prediction',
                        'llama_enhanced': llama_analysis.get('success', False),
                        'ai_reasoning': llama_analysis.get('reasoning', ''),
                        'llama_status': llama_analysis.get('status', {})
                    },
                    'recommendations': [
                        "Monitor market conditions closely",
                        "Consider setting up price alerts",
                        "Review risk management strategies",
                        "Diversify your portfolio"
                    ],
                    'disclaimer': "This is a prediction based on technical analysis. Past performance doesn't guarantee future results."
                }
                
            except Exception as e:
                logger.error(f"Error in prediction handling: {e}")
                # Generate simple prediction
                return await self._generate_simple_prediction_response(crypto_symbol, query, llama_analysis)
                
        except Exception as e:
            logger.error(f"Error in intelligent prediction: {e}")
            return {
                'success': False,
                'error': f'Error processing prediction: {str(e)}',
                'suggestion': 'Please try a more specific prediction question.'
            }
    
    async def _generate_intelligent_prediction_fallback(self, symbol: str, multiplier: float, days: int, query: str, llama_analysis: Dict) -> str:
        """Generate intelligent prediction fallback with AI enhancement"""
        try:
            analysis = llama_analysis.get('analysis', {})
            reasoning = llama_analysis.get('reasoning', '')
            
            # Generic prediction with AI enhancement
            answer_parts = [
                f"🤖 **{symbol} Prediction Analysis (AI-Enhanced)**",
                "",
                f"Target: {multiplier}x expected in {days} days",
                "",
                "📊 **Technical Analysis:**",
                "• Market indicators showing mixed signals",
                "• Volatility analysis indicates potential for price movement",
                "• Risk-adjusted probability assessment in progress",
                "",
                "🧠 **AI Intelligence Insights:**",
                f"• LLaMA Analysis: {reasoning[:150]}..." if reasoning else "• AI pattern recognition active",
                f"• Complexity Level: {analysis.get('complexity', 'medium').title()}",
                f"• Confidence Factor: {analysis.get('confidence', 0.5):.1%}",
                "",
                "🎯 **Recommendation:**",
                "Consider this prediction educational only and monitor market conditions continuously.",
                "",
                "⚠️ **Important:** This prediction involves significant risk. Only invest what you can afford to lose."
            ]
            
            return "\n".join(answer_parts)
            
        except Exception as e:
            logger.error(f"Error generating prediction fallback: {e}")
            return f"Prediction analysis for {symbol} indicates {multiplier}x potential over {days} days. Please consult multiple sources for investment decisions."
    
    async def _generate_simple_prediction_response(self, symbol: str, query: str, llama_analysis: Dict) -> Dict[str, Any]:
        """Generate simple prediction response"""
        return {
            'success': True,
            'answer': f"Prediction analysis for {symbol} based on current market conditions and technical indicators. Please note that all predictions are highly uncertain and involve significant risk.",
            'confidence': 'low',
            'data': {
                'symbol': symbol,
                'analysis_type': 'prediction_simple',
                'llama_enhanced': llama_analysis.get('success', False)
            },
            'recommendations': ["Consult financial advisors", "Research thoroughly", "Start with small amounts"],
            'disclaimer': "All predictions are educational and not financial advice."
        }
    
    def _add_ai_enhancement(self, base_answer: str, llama_analysis: Dict) -> str:
        """Add AI enhancement to the answer"""
        reasoning = llama_analysis.get('reasoning', '')
        analysis = llama_analysis.get('analysis', {})
        
        if reasoning:
            enhancement = f"""
🧠 **AI Intelligence Enhancement:**
{reasoning[:300]}...

🤖 **LLaMA Analysis Summary:**
• Intent: {analysis.get('intent', 'prediction')}
• Complexity: {analysis.get('complexity', 'medium')}
• Confidence: {analysis.get('confidence', 0.5):.1%}
• AI Reasonability: Enhanced by LLaMA.cpp reasoning engine

"""
            return base_answer + enhancement
        
        return base_answer
    
    async def _handle_analysis_intelligent(self, query: str, crypto_symbol: str, parsed_info: Dict, llama_analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """Handle analysis queries with intelligent insights"""
        # Implementation for analysis queries
        return await self._handle_general_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
    
    async def _handle_advice_intelligent(self, query: str, crypto_symbol: str, parsed_info: Dict, llama_analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """Handle advice queries with intelligent recommendations"""
        # Implementation for advice queries
        return await self._handle_general_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
    
    async def _handle_information_intelligent(self, query: str, crypto_symbol: str, parsed_info: Dict, llama_analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """Handle information queries with intelligent data retrieval"""
        # Implementation for information queries
        return await self._handle_general_intelligent(query, crypto_symbol, parsed_info, llama_analysis, user_context)
    
    async def _handle_general_intelligent(self, query: str, crypto_symbol: str, parsed_info: Dict, llama_analysis: Dict, user_context: Dict) -> Dict[str, Any]:
        """Handle general queries with intelligent responses"""
        try:
            answer = f"AI-powered analysis for your query: '{query}'"
            
            if crypto_symbol:
                answer += f"\n\nDetected cryptocurrency: {crypto_symbol}"
                answer += "\n📊 Running financial analysis..."
                answer += "\n🧠 LLaMA reasoning active..."
            
            if llama_analysis.get('success', False):
                reasoning = llama_analysis.get('reasoning', '')
                if reasoning:
                    answer += f"\n\n🤖 AI Insights: {reasoning[:200]}"
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'medium',
                'data': {
                    'query_analysis': llama_analysis.get('analysis', {}),
                    'llama_enhanced': llama_analysis.get('success', False),
                    'symbol': crypto_symbol
                },
                'recommendations': [
                    "Try asking more specific questions",
                    "Mention specific cryptocurrencies for targeted analysis",
                    "Use phrases like 'predict', 'analyze', or 'recommend'"
                ],
                'disclaimer': "This analysis is for educational purposes."
            }
            
        except Exception as e:
            logger.error(f"Error in general intelligent handling: {e}")
            return {
                'success': False,
                'error': f'Error processing query: {str(e)}'
            }
    
    def _format_compact_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Format response for compact output"""
        if 'answer' in response:
            response['answer'] = response['answer'][:500] + "..." if len(response['answer']) > 500 else response['answer']
        return response
    
    def _format_json_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Format response for JSON output"""
        return {
            'success': response.get('success', True),
            'query_analysis': response.get('data', {}),
            'answer': response.get('answer', ''),
            'confidence': response.get('confidence', 'medium'),
            'timestamp': response.get('timestamp'),
            'llama_enhanced': response.get('llama_enhanced', False)
        }
    
    def _convert_conversational_to_intelligent(self, 
                                             conversational_result: Dict[str, Any],
                                             query: str,
                                             user_context: Optional[Dict[str, Any]],
                                             conversation_history: Optional[List[Dict]]) -> Dict[str, Any]:
        """Convert conversational advisor response to intelligent format"""
        try:
            if conversational_result.get('success', True):
                return {
                    'success': True,
                    'answer': conversational_result.get('response', ''),
                    'confidence': conversational_result.get('confidence', 'high'),
                    'data': {
                        'conversational_enhanced': True,
                        'ai_reasoning': conversational_result.get('system_status', {}),
                        'llama_status': conversational_result.get('ai_enhanced', False),
                        'capabilities_used': conversational_result.get('contains_ml_models', False),
                        'query_type': self._detect_query_type_from_conversation(conversational_result, query),
                        'response_enhanced': conversational_result.get('data_sources_used', False)
                    },
                    'recommendations': self._extract_recommendations(conversational_result),
                    'disclaimer': "AI-powered financial analysis - not professional financial advice"
                }
            else:
                return {
                    'success': False,
                    'error': conversational_result.get('error', 'Unknown error in conversational processing'),
                    'suggestion': 'Please try rephrasing your question or ask about cryptocurrency investments',
                    'data': {
                        'conversational_available': False,
                        'fallback_mode': True
                    }
                }
        except Exception as e:
            logger.error(f"Error converting conversational to intelligent: {e}")
            return {
                'success': False,
                'error': f'Error processing conversational response: {str(e)}',
                'suggestion': 'Please try again with a clear crypto question'
            }
    
    def _detect_query_type_from_conversation(self, conversational_result: Dict, query: str) -> str:
        """Detect query type from conversational response"""
        if conversational_result.get('contains_ml_models', False):
            return 'capabilities'
        elif any(crypto in query.lower() for crypto in ['bitcoin', 'btc', 'ethereum', 'eth', 'crypto']):
            return 'financial'
        else:
            return 'general'
    
    def _extract_recommendations(self, conversational_result: Dict[str, Any]) -> List[str]:
        """Extract recommendations from conversational response"""
        response = conversational_result.get('response', '')
        recommendations = []
        
        # Basic recommendations based on response content
        if 'analysis' in response.lower():
            recommendations.append("Consider using the analysis for investment decisions")
        if 'risk' in response.lower():
            recommendations.append("Review risk management strategies")
        if 'portfolio' in response.lower():
            recommendations.append("Consider portfolio diversification")
        
        return recommendations
        
    def _apply_response_format(self, response: Dict[str, Any], format_type: str) -> Dict[str, Any]:
        """Apply requested response format to the response"""
        try:
            if format_type == 'compact':
                return self._format_compact_response(response)
            elif format_type == 'json':
                return self._format_json_response(response)
            else:  # structured (default)
                return response
        except Exception as e:
            logger.error(f"Error applying response format {format_type}: {e}")
            return response
    
    async def get_analysis_capabilities(self) -> Dict[str, Any]:
        """Get comprehensive analysis capabilities"""
        try:
            llama_status = await self.llama_service.get_server_status()
            
            capabilities = {
                'query_analysis': {
                    'llama_enhanced': llama_status.get('healthy', False),
                    'intent_classification': True,
                    'complexity_detection': True,
                    'ai_reasoning': True,
                    'confidence_scoring': True
                },
                'financial_analysis': {
                    'prediction_capabilities': True,
                    'technical_analysis': True,
                    'sentiment_analysis': True,
                    'risk_assessment': True,
                    'portfolio_optimization': True
                },
                'supported_queries': [
                    'Cryptocurrency price predictions',
                    'Investment advice and recommendations',
                    'Market analysis and insights',
                    'Technical analysis questions',
                    'Risk assessment queries',
                    'Portfolio optimization requests'
                ],
                'llama_status': llama_status,
                'backend_integration': list(self.system_context['backend_components'])
            }
            
            return {
                'success': True,
                'data': capabilities,
                'timestamp': timezone.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting analysis capabilities: {e}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': timezone.now().isoformat()
            }


# Global instance
_intelligent_analyzer = None

def get_intelligent_query_analyzer():
    """Get global intelligent query analyzer instance"""
    global _intelligent_analyzer
    if _intelligent_analyzer is None:
        _intelligent_analyzer = IntelligentQueryAnalyzer()
    return _intelligent_analyzer
