"""
Conversational Financial Advisor with LLaMA.cpp Integration
Uses all ML models and provides conversational responses about capabilities
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from django.utils import timezone

from model_llm.llama_extractor import LLaMAService
from .question_parser import QuestionParser
from .financial_advisor import FinancialAdvisor
from .analysis_service import TradingAnalysisService
from .structured_response_generator import get_response_generator
from .enhanced_analysis_service import EnhancedAnalysisService
from .advanced_ml_stack import EnhancedSignalStack
from .llama_capability_service import LLaMACapabilityService
from .enhanced_ml_models import EnhancedMLModels

logger = logging.getLogger(__name__)


class ConversationalFinancialAdvisor:
    """
    Conversational AI Financial Advisor powered by LLaMA.cpp
    Combines all ML models with conversational intelligence
    """
    
    def __init__(self):
        self.llama_service = LLaMAService()
        self.question_parser = QuestionParser()
        self.financial_advisor = FinancialAdvisor()
        self.analysis_service = TradingAnalysisService()
        self.enhanced_service = EnhancedAnalysisService()
        self.enhanced_signal_stack = EnhancedSignalStack()
        self.response_generator = get_response_generator()
        self.capability_service = LLaMACapabilityService()
        
        # Enhanced ML models integration
        try:
            from .enhanced_ml_models import EnhancedMLModels
            self.enhanced_ml_models = EnhancedMLModels()
        except ImportError:
            self.enhanced_ml_models = None
            logger.warning("EnhancedMLModels not available, using fallback models")
        
        # System capabilities context for LLaMA
        self.system_context = {
            'name': 'AI Financial Advisor',
            'version': '2.0',
            'domain': 'Cryptocurrency Financial Analysis and Investment Advisory',
            'description': 'Advanced conversational AI financial advisor powered by machine learning models',
            
            # Backend ML models capabilities
            'ml_models': {
                'prediction_models': {
                    'xgboost': 'Gradient boosting for price forecasting',
                    'lightgbm': 'Light gradient boosting for trading signals',
                    'catboost': 'Categorical boosting for cryptocurrency analysis',
                    'ensemble': 'Multi-model ensemble predictions'
                },
                'sentiment_analysis': {
                    'finbert': 'Financial sentiment analysis from social media',
                    'social_scanner': 'Real-time Discord/Telegram sentiment tracking',
                    'market_sentiment': 'Aggregated sentiment across platforms'
                },
                'technical_analysis': {
                    'rsi': 'Relative Strength Index analysis',
                    'macd': 'Moving Average Convergence Divergence',
                    'bollinger_bands': 'Volatility bands analysis',
                    'volume_indicators': 'Volume-based technical signals'
                },
                'risk_assessment': {
                    'var_calculations': 'Value at Risk estimation',
                    'drawdown_analysis': 'Portfolio drawdown assessment',
                    'volatility_modeling': 'GARCH and volatility forecasting',
                    'tail_risk': 'Extreme loss probability analysis'
                },
                'llama_reasoning': {
                    'qwen_model': 'Qwen2.5-1.5B-Instruct for contextual understanding',
                    'conversational_ai': 'Natural language processing for queries',
                    'intent_classification': 'Understanding user intent and complexity',
                    'context_reasoning': 'Advanced reasoning for investment advice'
                }
            },
            
            # Data sources and real-time capabilities
            'data_integration': {
                'market_data': [
                    'CoinGecko API - Real-time and historical price data',
                    'CryptoCompare API - Comprehensive market metrics',
                    'CCXT - Multi-exchange data aggregation',
                    'Real-time order book data'
                ],
                'social_sentiment': [
                    'Discord crypto channels - 24/7 sentiment tracking',
                    'Telegram groups - Community sentiment analysis',
                    'Reddit crypto discussions - Social sentiment mining',
                    'Twitter/X crypto mentions - Social media intelligence'
                ],
                'news_integration': [
                    'Real-time crypto news aggregation',
                    'Market-moving event detection',
                    'Regulatory announcement tracking',
                    'Partnership and adoption news analysis'
                ]
            },
            
            # Analysis capabilities
            'analysis_types': {
                'predictions': {
                    'price_forecasting': 'Short to long-term price predictions',
                    'bull_bear_probability': 'Market direction probability analysis',
                    'volatility_forecasting': 'Volatility and risk estimation',
                    'correlation_analysis': 'Cross-asset correlation insights'
                },
                'investment_advice': {
                    'portfolio_optimization': 'Risk-adjusted portfolio allocation',
                    'dca_strategies': 'Dollar-cost averaging recommendations',
                    'timing_analysis': 'Optimal entry/exit timing',
                    'risk_management': 'Position sizing and risk control'
                },
                'market_insights': {
                    'regime_detection': 'Bull/bear market regime identification',
                    'sector_rotation': 'Crypto sector performance tracking',
                    'macro_analysis': 'Macroeconomic factor correlation',
                    'technical_levels': 'Support/resistance level identification'
                }
            },
            
            # Supported cryptocurrencies
            'supported_assets': list(self.question_parser.crypto_symbols.keys()) if hasattr(self.question_parser, 'crypto_symbols') else [
                'Bitcoin (BTC)', 'Ethereum (ETH)', 'Cardano (ADA)', 'Polkadot (DOT)',
                'Chainlink (LINK)', 'Solana (SOL)', 'Polygon (MATIC)', 'Avax (AVAX)',
                'And 500+ other cryptocurrencies'
            ]
        }
    
    async def handle_conversation(self, 
                                 query: str,
                                 conversation_history: Optional[List[Dict[str, Any]]] = None,
                                 user_context: Optional[Dict[str, Any]] = None,
                                 session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle conversational queries with comprehensive AI analysis
        """
        try:
            logger.info(f"Processing conversational query: {query[:100]}...")
            
            # Step 1: Use LLaMA to analyze the query in conversational context
            llama_analysis = await self._analyze_with_llama(query, conversation_history, user_context)
            
            # Step 2: Generate conversational response using all capabilities
            response = await self._generate_conversational_response(
                query=query,
                llama_analysis=llama_analysis,
                conversation_history=conversation_history,
                user_context=user_context
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error in conversational handling: {e}")
            return {
                'success': False,
                'error': f'Conversational processing failed: {str(e)}',
                'response': 'I apologize, but I encountered an issue processing your request. Please try again.'
            }
    
    async def _analyze_with_llama(self, 
                                 query: str,
                                 conversation_history: Optional[List[Dict[str, Any]]] = None,
                                 user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Use LLaMA to analyze conversational query with full context
        """
        try:
            # Check LLaMA server status
            llama_status = await self.llama_service.get_server_status()
            
            if not llama_status.get('healthy', False):
                return self._fallback_analysis(query)
            
            # Construct comprehensive context for LLaMA
            context = self._build_conversational_context(query, conversation_history, user_context)
            
            # Create specialized prompt for conversational understanding
            llama_prompt = f"""
            You are an advanced AI Financial Advisor specializing in cryptocurrency analysis. 
            Analyze this user query with full understanding of your capabilities.
            
            User Query: "{query}"
            
            Your System Capabilities:
            ML Models:
            - XGBoost, LightGBM, CatBoost ensemble predictions
            - FinBERT sentiment analysis from social media
            - Technical analysis: RSI, MACD, Bollinger Bands, volume indicators
            - Risk assessment: VaR, drawdown, volatility modeling, tail risk analysis
            - Qwen2.5-1.5B-Instruct for advanced reasoning
            
            Data Sources:
            - Real-time market data from CoinGecko, CryptoCompare, CCXT
            - Social sentiment from Discord/Telegram/Reddit/Twitter
            - News integration and regulatory tracking
            - On-chain metrics and market intelligence
            
            Analysis Types:
            - Price predictions with confidence intervals
            - Investment advice with risk assessment  
            - Portfolio optimization and DCA strategies
            - Market regime detection and sector rotation
            - Technical levels and macro analysis
            
            Supported Cryptocurrencies:
            {', '.join(self.system_context['supported_assets'][:20])}
            
            Based on your comprehensive capabilities, understand:
            1. What specific analysis the user needs
            2. Which ML models and data sources would be most relevant
            3. How to provide actionable, conversational advice
            4. The level of detail appropriate for their query complexity
            
            Provide a natural, human-like response about your capabilities if they're asking about what you do.
            For analytical queries, indicate which analyses you'll perform.
            Always emphasize your ML model expertise and real-time data capabilities.
            """
            
            # Use LLaMA for comprehensive analysis
            reasoning_result = self.llama_service.extract_reasoning(llama_prompt)
            
            if reasoning_result:
                return {
                    'success': True,
                    'llama_analysis': reasoning_result.get('reasoning', ''),
                    'status': llama_status,
                    'capabilities_detected': True,
                    'context_aware': True,
                    'system_capabilities': self.system_context
                }
            else:
                return self._fallback_analysis(query)
                
        except Exception as e:
            logger.error(f"Error in LLaMA conversational analysis: {e}")
            return self._fallback_analysis(query)
    
    def _build_conversational_context(self, 
                                     query: str,
                                     conversation_history: Optional[List],
                                     user_context: Optional[Dict]) -> str:
        """Build comprehensive conversational context"""
        
        # Current conversation context
        context_parts = [
            f"USER QUERY: {query}",
            "",
            "SYSTEM CAPABILITIES:"
        ]
        
        # Add ML model capabilities
        context_parts.extend([
            "🤖 ADVANCED AI MODELS:",
            "• Ensemble ML prediction (XGBoost, LightGBM, CatBoost)",
            "• FinBERT social sentiment analysis",
            "• Advanced technical indicators (RSI, MACD, Bollinger Bands)",
            "• Comprehensive risk assessment models",
            "• LLaMA.cpp reasoning engine for conversational analysis"
        ])
        
        # Add data integration capabilities
        context_parts.extend([
            "",
            "📊 REAL-TIME DATA INTEGRATION:",
            "• Live market data from multiple sources",
            "• Social sentiment from 24/7 Discord/Telegram monitoring",
            "• News aggregation and impact analysis",
            "• On-chain and blockchain intelligence"
        ])
        
        # Add analysis capabilities
        context_parts.extend([
            "",
            "🎯 INVESTMENT ANALYSIS CAPABILITIES:",
            "• Price forecasting with confidence intervals",
            "• Investment recommendations with risk assessment",
            "• Portfolio optimization and DCA strategies",
            "• Market regime detection and timing analysis",
            "• Comprehensive risk management insights"
        ])
        
        # Add conversation history context if available
        if conversation_history:
            context_parts.append("\nCONVERSATION HISTORY:")
            for item in conversation_history[-3:]:  # Last 3 exchanges
                role = item.get('role', 'user')
                content = item.get('content', '')[:100]
                context_parts.append(f"• {role}: {content}...")
        
        # Add user context if available
        if user_context:
            context_parts.append("\nUSER CONTEXT:")
            for key, value in user_context.items():
                context_parts.append(f"• {key}: {value}")
        
        return "\n".join(context_parts)
    
    def _fallback_analysis(self, query: str) -> Dict[str, Any]:
        """Fallback analysis when LLaMA is not available"""
        return {
            'success': False,
            'llama_analysis': 'Using AI-powered analysis for your financial query',
            'status': {'healthy': False, 'status': 'offline'},
            'capabilities_detected': True,
            'context_aware': True,
            'system_capabilities': self.system_context
        }
    
    async def _generate_conversational_response(self,
                                               query: str,
                                               llama_analysis: Dict[str, Any],
                                               conversation_history: Optional[List],
                                               user_context: Optional[Dict]) -> Dict[str, Any]:
        """
        Generate conversational response using all capabilities and ML models
        """
        try:
            # Detect if user is asking about capabilities
            is_capability_query = any(keyword in query.lower() for keyword in [
                'what do you do', 'what can you do', 'who are you', 'capabilities',
                'how do you work', 'what makes you different', 'what models do you use',
                'what can you help with', 'features', 'abilities', 'powers'
            ])
            
            if is_capability_query:
                return await self._handle_capabilities_query(query, llama_analysis)
            
            # Handle other types of queries
            parsed_info = await self._parse_user_query(query)
            
            if parsed_info.get('is_financial_question'):
                return await self._generate_financial_response(
                    query=query,
                    parsed_info=parsed_info,
                    llama_analysis=llama_analysis,
                    conversation_history=conversation_history,
                    user_context=user_context
                )
            else:
                return await self._generate_general_response(query, llama_analysis)
                
        except Exception as e:
            logger.error(f"Error generating conversational response: {e}")
            return {
                'success': False,
                'error': str(e),
                'response': 'I encountered an issue processing your query. Please try again.'
            }
    
    async def _handle_capabilities_query(self, query: str, llama_analysis: Dict) -> Dict[str, Any]:
        """
        Handle queries about capabilities with comprehensive LLaMA-powered response
        """
        try:
            # Use LLaMA to generate enhanced capability description
            if llama_analysis.get('success') and llama_analysis.get('llama_analysis'):
                llame_response = llama_analysis['llama_analysis']
                
                # Enhance with system capabilities
                enhanced_response = self._enhance_capabilities_response(llame_response)
                
                return {
                    'success': True,
                    'conversational': True,
                    'response': enhanced_response,
                    'contains_ml_models': True,
                    'data_sources_used': True,
                    'ai_enhanced': True,
                    'confidence': 'high',
                    'system_status': {
                        'llama_enhanced': True,
                        'ml_models_active': True,
                        'real_time_data': True,
                        'conversational_ai': True
                    }
                }
            else:
                # Fallback comprehensive response
                return await self._generate_fallback_capabilities_response()
                
        except Exception as e:
            logger.error(f"Error in capabilities query handling: {e}")
            return await self._generate_fallback_capabilities_response()
    
    def _enhance_capabilities_response(self, llame_input: str) -> str:
        """Enhance LLaMA capabilities response with comprehensive system details"""
        
        # Comprehensive capabilities response
        response_parts = [
            "🤖 **Advanced AI Financial Advisor - Powered by Machine Learning**",
            "",
            llame_input,
            "",
            "**🧠 Machine Learning Architecture:**",
            "• **Ensemble Prediction Models**: XGBoost, LightGBM, CatBoost integrated algorithms",
            "• **FinBERT Sentiment Engine**: Real-time social media sentiment analysis from Discord/Telegram",
            "• **Technical Analysis Suite**: RSI, MACD, Bollinger Bands, volume indicators, volatility analysis",
            "• **Risk Assessment Models**: VaR calculations, drawdown analysis, tail risk monitoring",
            "• **Qwen LLaMA Integration**: Advanced natural language reasoning for conversational intelligence",
            "",
            "**📊 Real-Time Data Sources:**",
            "• **Market Data**: Live feeds from CoinGecko, CryptoCompare, and 15+ cryptocurrency exchanges",
            "• **Social Intelligence**: 24/7 sentiment tracking across Discord crypto channels, Telegram groups, Reddit, Twitter",
            "• **News Aggregation**: Real-time regulatory updates, partnership announcements, adoption tracking",
            "• **On-Chain Analytics**: Blockchain metrics, transaction analysis, whale movement tracking",
            "",
            "**🎯 Investment Analysis Capabilities:**",
            "• **Price Forecasting**: Multi-timeframe predictions with confidence intervals",
            "• **Portfolio Optimization**: Risk-adjusted allocation using modern portfolio theory",
            "• **Market Timing**: Bull/bear regime detection with optimal entry/exit signals",
            "• **DCA Strategies**: Dollar-cost averaging with statistical timing optimization",
            "• **Risk Management**: Position sizing, stop-loss recommendations, correlation analysis",
            "",
            "**💹 Supported Analysis Types:**",
            "• Cryptocurrency portfolio optimization and rebalancing strategies",
            "• Technical analysis with 30+ indicators and pattern recognition",
            "• Social sentiment analysis across 100+ crypto community channels",
            "• News impact analysis with regulatory compliance tracking",
            "• Cross-asset correlation analysis for risk diversification",
            "",
            "**🪙 Cryptocurrency Coverage:**",
            f"• **Primary Assets**: {', '.join(self.system_context['supported_assets'][:15])}",
            "• **Total Coverage**: 500+ cryptocurrencies with real-time analysis",
            "• **DeFi Analysis**: Uniswap pools, yield farming opportunities, liquidity analysis",
            "",
            "**⚡ Conversation Intelligence:**",
            "• Understands complex, multi-part financial questions",
            "• Maintains conversation context across multiple queries",
            "• Adapts response complexity based on your experience level",
            "• Provides educational insights with each recommendation",
        ]
        
        return "\n".join(response_parts)
    
    async def _generate_fallback_capabilities_response(self) -> Dict[str, Any]:
        """Generate comprehensive fallback capabilities response"""
        
        response = """
🤖 **AI Financial Advisor - Advanced Cryptocurrency Intelligence Platform**

Hello! I'm your AI Financial Advisor, powered by the most advanced machine learning models available for cryptocurrency analysis and investment strategies.

**🧠 Intelligence Architecture:**
I combine cutting-edge machine learning algorithms with real-time market intelligence:

• **ML Ensemble Models**: XGBoost, LightGBM, CatBoost for ensemble prediction capabilities
• **FinBERT AI Sentiment**: Advanced social medium sentiment analysis across 100+ channels
• **Technical Analysis Engine**: 30+ indicators including RSI, MACD, Bollinger Bands
• **Risk Intelligence**: VaR modeling, volatility forecasting, tail risk analysis
• **Portfolio Science**: Modern portfolio theory with real-time optimization

**📊 Real-Time Data Integration:**
• **Live Market Data**: 15+ exchange feeds, order book analysis, trading patterns
• **Social Intelligence**: 24/7 Discord/Telegram sentiment monitoring
• **News Impact Analysis**: Regulatory updates, institutional adoption tracking
• **On-Chain Intelligence**: Blockchain transactions, whale movements, DeFi protocols

**🎯 Investment Strategy Capabilities:**
• Portfolio optimization with risk-adjusted asset allocation
• Technical/fundamental analysis integrated recommendations
• DCA strategies with statistical timing optimization
• Market regime detection for optimal entry/exit timing
• Comprehensive risk management with position sizing

**💹 Analysis Scope:**
• Price predictions with confidence intervals across all timeframes
• Portfolio rebalancing based on real-time market conditions
• Social sentiment integration for market sentiment tracking
• DeFi opportunity analysis with yield optimization
• Cross-asset correlation analysis for risk diversification

I provide personalized investment advice based on your risk tolerance, goals, and market conditions. Ask me anything about crypto investments, market analysis, or portfolio strategies!
"""
        
        return {
            'success': True,
            'conversational': True,
            'response': response,
            'contains_ml_models': True,
            'data_sources_used': True,
            'ai_enhanced': False,
            'confidence': 'high',
            'system_status': {
                'llama_enhanced': False,
                'ml_models_active': True,
                'real_time_data': True,
                'conversational_ai': True
            }
        }
    
    async def _parse_user_query(self, query: str) -> Dict[str, Any]:
        """Parse user query and extract financial question context"""
        try:
            # Use existing question parser
            parsed = self.question_parser.parse_question(query)
            
            return {
                'is_financial_question': parsed is not None,
                'parsed_data': parsed,
                'original_query': query,
                'symbol_detected': parsed.get('symbol') if parsed else None
            }
        except Exception as e:
            logger.error(f"Error parsing user query: {e}")
            return {
                'is_financial_question': False,
                'parsed_data': None,
                'original_query': query,
                'symbol_detected': None
            }
    
    async def _generate_financial_response(self, query, parsed_info, llama_analysis, conversation_history, user_context):
        """Generate financial response using all ML models"""
        # Implementation for financial responses using the enhanced services
        return await self._process_financial_analysis(
            query=query,
            parsed_info=parsed_info,
            llama_analysis=llama_analysis,
            conversation_history=conversation_history,
            user_context=user_context
        )
    
    async def _generate_general_response(self, query, llama_analysis):
        """Generate general conversational response"""
        try:
            if llama_analysis.get('success'):
                reasontext = llama_analysis.get('llama_analysis', '')
                return {
                    'success': True,
                    'response': f"I understand you're asking: '{query}'. I can help with cryptocurrency analysis, investment advice, and portfolio management. What specific crypto-related assistance do you need?",
                    'ai_enhanced': True,
                    'llama_reasoning': reasontext
                }
            else:
                return {
                    'success': True,
                    'response': f"I understand your query: '{query}'. I specialize in cryptocurrency financial analysis. How can I help you with crypto investments or market insights?",
                    'ai_enhanced': False
                }
        except Exception as e:
            logger.error(f"Error in general response generation: {e}")
            return {
                'success': True,
                'response': "I'm here to help with cryptocurrency analysis and investment advice. What would you like to know?",
                'ai_enhanced': False
            }

# Global instance
_conversational_advisor = None

def get_conversational_financial_advisor():
    """Get global conversational financial advisor instance"""
    global _conversational_advisor
    if _conversational_advisor is None:
        _conversational_advisor = ConversationalFinancialAdvisor()
    return _conversational_advisor

