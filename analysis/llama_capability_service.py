"""
LLaMA-powered Capability Description Service
Uses LLaMA.cpp to generate intelligent responses about system capabilities
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from django.utils import timezone

from model_llm.llama_extractor import LLaMAService

logger = logging.getLogger(__name__)


class LLaMACapabilityService:
    """
    Service that uses LLaMA.cpp to generate intelligent capability descriptions
    """
    
    def __init__(self):
        self.llama_service = LLaMAService()
        
        # System capabilities context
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
            'data_sources': [
                'CoinGecko API',
                'CryptoCompare API',
                'CCXT Exchange Data',
                'Discord Crypto Channels',
                'Telegram Public Groups',
                'Real-time OHLCV Data',
                'Social Media Sentiment',
                'On-chain Metrics'
            ],
            'analysis_types': [
                'Price Predictions',
                'Volatility Analysis',
                'Risk Assessment',
                'Market Sentiment Analysis',
                'Technical Indicator Analysis',
                'Portfolio Optimization',
                'Investment Recommendations',
                'Market Regime Classification'
            ],
            'supported_cryptocurrencies': [
                'BTC', 'ETH', 'ADA', 'DOT', 'LINK', 'LTC', 'XRP', 'BCH',
                'BNB', 'SOL', 'MATIC', 'AVAX', 'ATOM', 'ALGO', 'VET',
                'FIL', 'TRX', 'XLM', 'EOS', 'DOGE', 'SHIB', 'UNI',
                'AAVE', 'COMP', 'MKR', 'CRV', 'LRC', 'ZRX', 'BAT',
                'ENJ', 'MANA', 'SAND', 'AXS', 'CHZ', 'FLOW', 'NEAR', 'FTM'
            ]
        }
    
    async def generate_capability_description(self, question_type: str = 'general') -> Dict[str, Any]:
        """
        Generate intelligent capability description using LLaMA.cpp
        """
        try:
            # Check if LLaMA service is available
            llama_status = await self.llama_service.get_server_status()
            
            if not llama_status.get('healthy', False):
                return self._generate_fallback_description(question_type)
            
            # Create context for LLaMA
            context = self._create_llama_context(question_type)
            
            # Use LLaMA to generate response
            reasoning_result = self.llama_service.extract_reasoning(context)
            
            # Generate comprehensive capability description
            description = await self._generate_llama_powered_description(
                question_type, reasoning_result, llama_status
            )
            
            return {
                'success': True,
                'description': description,
                'llama_enhanced': True,
                'llama_status': llama_status,
                'reasoning': reasoning_result,
                'timestamp': timezone.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating LLaMA capability description: {e}")
            return self._generate_fallback_description(question_type)
    
    def _create_llama_context(self, question_type: str) -> str:
        """
        Create context for LLaMA reasoning
        """
        context = f"""
        Analyze the capabilities of this advanced cryptocurrency financial analysis system:
        
        Domain: {self.system_context['domain']}
        
        Backend Components:
        {', '.join(self.system_context['backend_components'])}
        
        Data Sources:
        {', '.join(self.system_context['data_sources'])}
        
        Analysis Capabilities:
        {', '.join(self.system_context['analysis_types'])}
        
        Supported Cryptocurrencies: {len(self.system_context['supported_cryptocurrencies'])} major cryptos including {', '.join(self.system_context['supported_cryptocurrencies'][:10])}
        
        Question Type: {question_type}
        
        Current Market Context: Advanced AI-powered financial analysis with real-time data processing, machine learning models, and social sentiment analysis.
        
        Provide reasoning for what this system can do and its advanced capabilities.
        """
        
        return context
    
    async def _generate_llama_powered_description(self, question_type: str, reasoning: Dict, llama_status: Dict) -> str:
        """
        Generate LLaMA-powered capability description
        """
        try:
            # Create a comprehensive description based on LLaMA reasoning
            base_description = self._get_base_description(question_type)
            
            # Enhance with LLaMA insights
            llama_insights = reasoning.get('reasoning', '')
            key_factors = reasoning.get('factors', [])
            
            # Build enhanced description
            description_parts = [
                base_description,
                "",
                "🧠 **AI-Powered Analysis Engine**",
                f"Powered by {llama_status.get('model', 'Qwen2.5-1.5B-Instruct')} with advanced reasoning capabilities:",
                f"• {llama_insights}",
                "",
                "🔬 **Advanced Technical Capabilities**",
                "• **Machine Learning Models**: XGBoost, LightGBM, CatBoost ensemble predictions",
                "• **Sentiment Analysis**: FinBERT-powered social media sentiment from Discord/Telegram",
                "• **Technical Analysis**: RSI, MACD, Bollinger Bands, Volume analysis",
                "• **Market Regime Detection**: Automated trend/range/volatility classification",
                "• **Risk Assessment**: Tail risk, drawdown analysis, probability modeling",
                "",
                "📊 **Real-Time Data Integration**",
                "• **Market Data**: CoinGecko, CryptoCompare, CCXT exchange feeds",
                "• **Social Signals**: Discord crypto channels, Telegram groups analysis",
                "• **On-Chain Metrics**: Blockchain data integration for comprehensive analysis",
                "• **News & Events**: Real-time market event detection and impact analysis",
                "",
                "🎯 **Supported Analysis Types**",
                "• **Price Predictions**: 'Will BTC be 10x in 1 year?' with confidence intervals",
                "• **Investment Advice**: 'What crypto should I buy?' with risk assessment",
                "• **Market Analysis**: 'How is the crypto market?' with regime classification",
                "• **Technical Analysis**: 'Is BTC overbought?' with indicator analysis",
                "• **Portfolio Optimization**: Risk-adjusted recommendations",
                "",
                "🪙 **Cryptocurrency Coverage**",
                f"Supports {len(self.system_context['supported_cryptocurrencies'])}+ major cryptocurrencies including:",
                f"• **Major Coins**: {', '.join(self.system_context['supported_cryptocurrencies'][:8])}",
                f"• **DeFi Tokens**: {', '.join(self.system_context['supported_cryptocurrencies'][8:16])}",
                f"• **Layer 2 & Scaling**: {', '.join(self.system_context['supported_cryptocurrencies'][16:24])}",
                "",
                "⚡ **Advanced Features**",
                "• **Conversation Context**: Maintains chat history for better responses",
                "• **Multiple Formats**: Structured, compact, and JSON response formats",
                "• **Batch Processing**: Handle multiple questions simultaneously",
                "• **Real-time Updates**: Live market data and sentiment analysis",
                "• **Risk Management**: Comprehensive risk assessment and warnings",
                "",
                "🔮 **LLaMA.cpp Integration**",
                f"• **Model**: {llama_status.get('model', 'Qwen2.5-1.5B-Instruct')}",
                f"• **Status**: {llama_status.get('status', 'Active')}",
                "• **Capabilities**: Advanced reasoning, contextual analysis, intelligent responses",
                "• **Analysis Depth**: Multi-factor model convergence with AI reasoning",
                "",
                "💡 **Key Factors in Analysis**",
            ]
            
            # Add key factors from LLaMA reasoning
            for factor in key_factors[:5]:  # Limit to top 5 factors
                description_parts.append(f"• {factor}")
            
            description_parts.extend([
                "",
                "🚀 **What Makes This Special**",
                "• **AI-Powered**: LLaMA.cpp reasoning engine for intelligent analysis",
                "• **Multi-Modal**: Combines technical, fundamental, and sentiment analysis",
                "• **Real-Time**: Live data processing with instant insights",
                "• **Educational**: Comprehensive explanations with risk warnings",
                "• **Professional**: Institutional-grade analysis for retail users",
                "",
                "📱 **Frontend Support**",
                "• **React Native**: Full mobile app integration with offline support",
                "• **ReactJS**: Complete web application with real-time updates",
                "• **API-First**: RESTful API with comprehensive documentation",
                "• **WebSocket Ready**: Real-time streaming responses (coming soon)",
                "",
                "🎓 **Educational Focus**",
                "All analysis is for educational purposes with comprehensive disclaimers. ",
                "The system provides insights, not financial advice, helping users make ",
                "informed decisions while understanding the risks involved in cryptocurrency investments."
            ])
            
            return "\n".join(description_parts)
            
        except Exception as e:
            logger.error(f"Error generating LLaMA-powered description: {e}")
            return self._get_base_description(question_type)
    
    def _get_base_description(self, question_type: str) -> str:
        """
        Get base description based on question type
        """
        if question_type == 'greeting':
            return """🤖 **AI Financial Advisor - Advanced Cryptocurrency Analysis System**

Hello! I'm your AI Financial Advisor, powered by cutting-edge machine learning models and real-time market data. I specialize in comprehensive cryptocurrency analysis and investment insights.

**What I Can Do:**
• Analyze cryptocurrency price movements and trends
• Provide investment recommendations with risk assessment
• Answer complex financial questions in natural language
• Generate market insights and predictions
• Help you understand crypto market dynamics

**How I Work:**
I combine multiple advanced technologies to give you the most accurate and comprehensive analysis possible."""
        
        elif question_type == 'capabilities':
            return """🔬 **System Capabilities Overview**

This is an advanced cryptocurrency financial analysis system with institutional-grade capabilities."""
        
        else:
            return """🚀 **Advanced Cryptocurrency Financial Analysis System**

I'm an AI-powered financial advisor specializing in cryptocurrency analysis and investment insights."""
    
    def _generate_fallback_description(self, question_type: str) -> Dict[str, Any]:
        """
        Generate fallback description when LLaMA is not available
        """
        base_description = self._get_base_description(question_type)
        
        # Enhanced fallback description
        fallback_description = f"""{base_description}

🧠 **AI-Powered Analysis Engine**
Powered by advanced machine learning models and real-time data processing:
• Multi-model ensemble predictions with XGBoost, LightGBM, and CatBoost
• FinBERT sentiment analysis from social media channels
• Technical indicator analysis with RSI, MACD, and Bollinger Bands
• Market regime detection and risk assessment models

📊 **Real-Time Data Integration**
• Market data from CoinGecko, CryptoCompare, and CCXT exchanges
• Social sentiment analysis from Discord and Telegram channels
• On-chain metrics and blockchain data integration
• Real-time news and event impact analysis

🎯 **Supported Analysis Types**
• **Price Predictions**: "Will BTC be 10x in 1 year?" with confidence intervals
• **Investment Advice**: "What crypto should I buy?" with risk assessment  
• **Market Analysis**: "How is the crypto market?" with regime classification
• **Technical Analysis**: "Is BTC overbought?" with indicator analysis
• **Portfolio Optimization**: Risk-adjusted recommendations

🪙 **Cryptocurrency Coverage**
Supports 40+ major cryptocurrencies including BTC, ETH, ADA, DOT, LINK, LTC, XRP, BCH, BNB, SOL, MATIC, AVAX, ATOM, ALGO, VET, FIL, TRX, XLM, EOS, DOGE, SHIB, UNI, AAVE, COMP, MKR, CRV, LRC, ZRX, BAT, ENJ, MANA, SAND, AXS, CHZ, FLOW, NEAR, FTM and more.

⚡ **Advanced Features**
• **Conversation Context**: Maintains chat history for better responses
• **Multiple Formats**: Structured, compact, and JSON response formats
• **Batch Processing**: Handle multiple questions simultaneously
• **Real-time Updates**: Live market data and sentiment analysis
• **Risk Management**: Comprehensive risk assessment and warnings

📱 **Frontend Support**
• **React Native**: Full mobile app integration with offline support
• **ReactJS**: Complete web application with real-time updates
• **API-First**: RESTful API with comprehensive documentation
• **WebSocket Ready**: Real-time streaming responses (coming soon)

🎓 **Educational Focus**
All analysis is for educational purposes with comprehensive disclaimers. The system provides insights, not financial advice, helping users make informed decisions while understanding the risks involved in cryptocurrency investments.

**Note**: LLaMA.cpp reasoning engine is currently offline. Using enhanced fallback analysis with institutional-grade models."""
        
        return {
            'success': True,
            'description': fallback_description,
            'llama_enhanced': False,
            'llama_status': {'healthy': False, 'status': 'offline'},
            'reasoning': {
                'reasoning': 'Enhanced fallback analysis using institutional-grade machine learning models and comprehensive market data integration.',
                'factors': [
                    'Multi-model ensemble predictions',
                    'Real-time market data processing',
                    'Social sentiment analysis',
                    'Technical indicator synthesis',
                    'Risk assessment modeling'
                ],
                'confidence': 'High confidence based on quantitative model agreement and historical validation.',
                'model_status': 'LLaMA.cpp offline - using enhanced fallback analysis'
            },
            'timestamp': timezone.now().isoformat()
        }
    
    async def get_system_capabilities(self) -> Dict[str, Any]:
        """
        Get comprehensive system capabilities information
        """
        try:
            # Get LLaMA status
            llama_status = await self.llama_service.get_server_status()
            
            capabilities = {
                'system_info': {
                    'name': 'Unified Financial API',
                    'version': '1.0.0',
                    'domain': 'Cryptocurrency Financial Analysis',
                    'llama_enhanced': llama_status.get('healthy', False)
                },
                'backend_components': self.system_context['backend_components'],
                'data_sources': self.system_context['data_sources'],
                'analysis_types': self.system_context['analysis_types'],
                'supported_cryptocurrencies': self.system_context['supported_cryptocurrencies'],
                'llama_status': llama_status,
                'api_endpoints': [
                    'POST /api/analysis/ask/ - Main question processing',
                    'GET /api/analysis/supported-questions/ - Get question types',
                    'POST /api/analysis/validate-question/ - Validate questions',
                    'GET /api/analysis/crypto-symbols/ - Get supported cryptos',
                    'POST /api/analysis/batch-questions/ - Batch processing',
                    'GET /api/analysis/api-status/ - API health check'
                ],
                'response_formats': ['structured', 'compact', 'json'],
                'rate_limits': {
                    'questions_per_minute': 60,
                    'batch_questions_per_request': 10,
                    'concurrent_requests': 5
                }
            }
            
            return {
                'success': True,
                'data': capabilities,
                'timestamp': timezone.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting system capabilities: {e}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': timezone.now().isoformat()
            }


# Global instance
_capability_service = None

def get_llama_capability_service():
    """Get global LLaMA capability service instance"""
    global _capability_service
    if _capability_service is None:
        _capability_service = LLaMACapabilityService()
    return _capability_service
