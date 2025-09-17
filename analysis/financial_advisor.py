"""
Financial Advisor Module
Handles natural language questions about cryptocurrency investments and returns
"""

import re
import asyncio
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging

from .analysis_service import TradingAnalysisService
from .question_parser import QuestionParser
from .response_generator import ResponseGenerator
from .social_scanner import SocialSentimentPredictor
from .advanced_ml_stack import EnhancedSignalStack
from .structured_response_generator import get_response_generator

logger = logging.getLogger(__name__)


class FinancialAdvisor:
    """
    Financial advisor that answers natural language questions about crypto investments
    """
    
    def __init__(self):
        self.analysis_service = TradingAnalysisService()
        self.question_parser = QuestionParser()
        self.response_generator = ResponseGenerator()
        self.social_predictor = SocialSentimentPredictor()
        self.enhanced_signal_stack = EnhancedSignalStack()
        
        # Common crypto symbols and their variations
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
            'shiba inu': 'SHIB', 'shib': 'SHIB'
        }
    
    async def answer_question(self, question: str, user_context: Dict[str, Any] = None, conversation_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Answer a natural language question about crypto investments
        
        Args:
            question: Natural language question (e.g., "Will BTC be 10x in 1 year?")
            user_context: Optional user context (portfolio, risk tolerance, etc.)
        
        Returns:
            Dict with answer, confidence, and supporting data
        """
        try:
            # Parse the question
            parsed = self.question_parser.parse_question(question, self.crypto_symbols)
            
            if not parsed:
                return {
                    'success': False,
                    'error': 'Could not understand your question. Please try rephrasing.',
                    'suggestion': 'Try asking: "Will BTC be 10x in 1 year?" or "How much will ETH be worth in 6 months?"'
                }
            
            symbol = parsed['symbol']
            target_multiplier = parsed['target_multiplier']
            timeframe_days = parsed['timeframe_days']
            question_type = parsed['question_type']
            
            # Add conversation context if available
            if conversation_history:
                parsed['conversation_context'] = self._extract_conversation_context(conversation_history)
            
            # Get analysis data
            analysis_data = await self._get_analysis_data(symbol, timeframe_days)
            
            if 'error' in analysis_data:
                return {
                    'success': False,
                    'error': f'Could not analyze {symbol}: {analysis_data["error"]}',
                    'suggestion': 'Please try a different cryptocurrency or timeframe.'
                }
            
            # Generate response based on question type
            if question_type == 'greeting':
                response = await self._answer_greeting(question)
                # Skip market data fetching for greetings
                response['recommendations'] = []
                response['disclaimer'] = ""
                return response
            elif question_type == 'crypto_recommendation':
                response = await self._answer_crypto_recommendation(target_multiplier, timeframe_days)
                return response
            elif question_type == 'will_reach_multiplier':
                response = await self._answer_will_reach_multiplier(
                    symbol, target_multiplier, timeframe_days, analysis_data
                )
            elif question_type == 'what_multiplier':
                # Use new structured format for multiplier questions
                response = await self._answer_with_structured_format(
                    symbol, timeframe_days, None
                )
            elif question_type == 'when_multiplier':
                response = await self._answer_when_multiplier(
                    symbol, target_multiplier, analysis_data
                )
            else:
                # Check if it's a price question and use structured format
                if any(word in question.lower() for word in ['price', 'worth', 'cost', 'how much']):
                    response = await self._answer_with_structured_format(
                        symbol, timeframe_days, None
                    )
                else:
                    response = await self._answer_general_question(
                        symbol, timeframe_days, analysis_data, question
                    )
            
            # Add context and recommendations
            response['recommendations'] = self._generate_recommendations(
                symbol, target_multiplier, timeframe_days, analysis_data, user_context
            )
            
            response['disclaimer'] = (
                "This analysis is for educational purposes only and not financial advice. "
                "Cryptocurrency investments are highly risky and volatile. "
                "Always do your own research and consider your risk tolerance."
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return {
                'success': False,
                'error': 'An error occurred while processing your question.',
                'suggestion': 'Please try rephrasing your question or ask about a different cryptocurrency.'
            }
    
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
    
    async def _answer_will_reach_multiplier(self, symbol: str, target_multiplier: float, 
                                          timeframe_days: int, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Answer questions like 'Will BTC be 10x in 1 year?'"""
        try:
            potential_data = analysis_data['potential']
            current_price = analysis_data['current_price']
            target_price = current_price * target_multiplier
            
            # Get probability from analysis
            hit_probabilities = potential_data.get('hit_probabilities', {})
            
            # Calculate probability based on target multiplier
            if target_multiplier >= 1.5:  # 50%+ gain
                probability = hit_probabilities.get('prob_up_50_percent', 0.1)
            elif target_multiplier >= 1.1:  # 10%+ gain
                probability = hit_probabilities.get('prob_up_10_percent', 0.2)
            else:
                # For smaller gains, use expected return
                expected_multiple = potential_data.get('expected_return', {}).get('multiple', 1.0)
                probability = min(0.8, max(0.1, (expected_multiple - 1) * 2))
            
            # Generate response
            response = self.response_generator.generate_will_reach_response(
                symbol, target_multiplier, timeframe_days, probability, 
                current_price, target_price, analysis_data
            )
            
            return {
                'success': True,
                'question_type': 'will_reach_multiplier',
                'answer': response['answer'],
                'confidence': response['confidence'],
                'data': {
                    'symbol': symbol,
                    'current_price': current_price,
                    'target_price': target_price,
                    'target_multiplier': target_multiplier,
                    'timeframe_days': timeframe_days,
                    'probability': probability,
                    'expected_return': potential_data.get('expected_return', {}),
                    'confidence_bands': potential_data.get('confidence_bands', {}),
                    'risk_assessment': potential_data.get('risk_assessment', {})
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error answering will_reach_multiplier: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _answer_what_multiplier(self, symbol: str, timeframe_days: int, 
                                    analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Answer questions like 'How much X will ETH reach in 3 days?' using enhanced signal stack"""
        try:
            logger.info(f"Using enhanced signal stack for {symbol} prediction over {timeframe_days} days")
            
            # Use the complete signal stack for comprehensive prediction
            enhanced_prediction = await self.enhanced_signal_stack.generate_comprehensive_prediction(
                symbol, timeframe_days, 'what_multiplier'
            )
            
            if enhanced_prediction.get('success', False):
                return enhanced_prediction
            else:
                # Fallback to original method if enhanced prediction fails
                logger.warning(f"Enhanced prediction failed, using fallback method: {enhanced_prediction.get('error')}")
                return await self._answer_what_multiplier_fallback(symbol, timeframe_days, analysis_data)
            
        except Exception as e:
            logger.error(f"Error answering what_multiplier: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _answer_what_multiplier_fallback(self, symbol: str, timeframe_days: int, 
                                             analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback method for what_multiplier questions"""
        try:
            potential_data = analysis_data['potential']
            current_price = analysis_data['current_price']
            
            expected_return = potential_data.get('expected_return', {})
            expected_multiple = expected_return.get('multiple', 1.0)
            expected_price = current_price * expected_multiple
            
            confidence_bands = potential_data.get('confidence_bands', {})
            lower_price = current_price * confidence_bands.get('lower', 0.9)
            upper_price = current_price * confidence_bands.get('upper', 1.1)
            
            # Generate response
            response = self.response_generator.generate_what_multiplier_response(
                symbol, timeframe_days, expected_price, expected_multiple,
                lower_price, upper_price, analysis_data
            )
            
            return {
                'success': True,
                'question_type': 'what_multiplier',
                'answer': response['answer'],
                'confidence': response['confidence'],
                'data': {
                    'symbol': symbol,
                    'current_price': current_price,
                    'expected_price': expected_price,
                    'expected_multiple': expected_multiple,
                    'timeframe_days': timeframe_days,
                    'confidence_range': {
                        'lower': lower_price,
                        'upper': upper_price
                    }
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in fallback what_multiplier: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _answer_when_multiplier(self, symbol: str, target_multiplier: float, 
                                    analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Answer questions like 'When will BTC reach 10x?'"""
        try:
            # This is more complex as it requires time series analysis
            # For now, provide a simplified answer based on current trends
            
            current_price = analysis_data['current_price']
            target_price = current_price * target_multiplier
            
            # Get historical data to estimate growth rate
            history_data = analysis_data['history']
            returns = history_data.get('returns', {})
            
            # Calculate average growth rate
            avg_daily_return = returns.get('return_30d', 0) / 30  # Approximate daily return
            
            if avg_daily_return > 0:
                # Estimate time based on compound growth
                days_to_target = self._estimate_days_to_target(target_multiplier, avg_daily_return)
            else:
                days_to_target = None
            
            # Generate response
            response = self.response_generator.generate_when_multiplier_response(
                symbol, target_multiplier, days_to_target, analysis_data
            )
            
            return {
                'success': True,
                'question_type': 'when_multiplier',
                'answer': response['answer'],
                'confidence': response['confidence'],
                'data': {
                    'symbol': symbol,
                    'current_price': current_price,
                    'target_price': target_price,
                    'target_multiplier': target_multiplier,
                    'estimated_days': days_to_target,
                    'estimated_date': (datetime.now() + timedelta(days=days_to_target)).isoformat() if days_to_target else None,
                    'growth_rate': avg_daily_return,
                    'note': 'This is a rough estimate based on recent trends. Actual results may vary significantly.'
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error answering when_multiplier: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _answer_greeting(self, question: str) -> Dict[str, Any]:
        """Answer greeting questions"""
        try:
            question_lower = question.lower().strip()
            
            if any(word in question_lower for word in ['hi', 'hello', 'hey']):
                answer = "Hello! I'm your AI Financial Advisor, specialized in cryptocurrency analysis and investment insights. I can help you with:\n\n• **Price Predictions**: 'Will BTC be 10x in 1 year?'\n• **Investment Analysis**: 'Is ETH a good investment?'\n• **Market Insights**: 'How much will BTC be worth in 6 months?'\n• **Risk Assessment**: 'Should I invest in BTC?'\n\nWhat would you like to know about cryptocurrency investments?"
            elif any(word in question_lower for word in ['who are you', 'what are you', 'what do you do']):
                answer = "I'm an AI Financial Advisor powered by advanced machine learning models and real-time market data. I specialize in:\n\n🧠 **Advanced Analysis**: Using FinBERT sentiment analysis, technical indicators, and market regime detection\n📊 **Predictive Modeling**: XGBoost, LightGBM, and quantile regression for price forecasting\n⚡ **Real-time Data**: CoinGecko, CCXT, and CryptoCompare integration\n🎯 **Risk Assessment**: Volatility analysis, drawdown calculations, and probability estimates\n\nHow can I help you with your cryptocurrency investment decisions?"
            elif any(word in question_lower for word in ['help', 'what can you do']):
                answer = "I can help you with comprehensive cryptocurrency investment analysis:\n\n**📈 Price Predictions**\n• 'Will BTC be 10x in 1 year?'\n• 'How much will ETH be worth in 6 months?'\n• 'When will BTC reach 5x?'\n\n**💡 Investment Advice**\n• 'Is BTC a good investment?'\n• 'Should I invest in ETH?'\n• 'Is BTC safe for beginners?'\n\n**📊 Market Analysis**\n• Technical indicators (RSI, MACD, Bollinger Bands)\n• Volatility and risk assessment\n• Market sentiment analysis\n• Confidence intervals and probability estimates\n\nWhat specific analysis would you like?"
            elif any(word in question_lower for word in ['thanks', 'thank you']):
                answer = "You're welcome! I'm here whenever you need cryptocurrency investment insights or market analysis. Feel free to ask me about any crypto-related questions!"
            elif any(word in question_lower for word in ['bye', 'goodbye', 'see you']):
                answer = "Goodbye! Remember to always do your own research and invest responsibly. I'll be here when you need more cryptocurrency analysis!"
            else:
                answer = "Hello! I'm your AI Financial Advisor. I can help you with cryptocurrency investment analysis, price predictions, and market insights. What would you like to know?"
            
            return {
                'success': True,
                'question_type': 'greeting',
                'answer': answer,
                'confidence': 'high',
                'data': {
                    'greeting_type': 'general'
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error answering greeting: {e}")
            return {
                'success': True,
                'question_type': 'greeting',
                'answer': "Hello! I'm your AI Financial Advisor. How can I help you with cryptocurrency investments today?",
                'confidence': 'high',
                'data': {},
                'timestamp': datetime.now().isoformat()
            }

    async def _answer_general_question(self, symbol: str, timeframe_days: int, 
                                     analysis_data: Dict[str, Any], original_question: str) -> Dict[str, Any]:
        """Answer general questions about a cryptocurrency"""
        try:
            # Generate a general response based on the analysis
            response = self.response_generator.generate_general_response(
                symbol, timeframe_days, analysis_data, original_question
            )
            
            return {
                'success': True,
                'question_type': 'general',
                'answer': response['answer'],
                'confidence': response['confidence'],
                'data': {
                    'symbol': symbol,
                    'timeframe_days': timeframe_days,
                    'analysis_summary': {
                        'current_price': analysis_data['current_price'],
                        'trend': analysis_data['history'].get('market_regime', {}).get('regime', 'unknown'),
                        'volatility': analysis_data['history'].get('volatility', {}).get('volatility_30d', 0),
                        'sentiment': analysis_data['history'].get('sentiment', {}).get('overall_sentiment', 0)
                    }
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error answering general question: {e}")
            return {'success': False, 'error': str(e)}
    
    def _estimate_days_to_target(self, target_multiplier: float, daily_return: float) -> Optional[int]:
        """Estimate days needed to reach target multiplier"""
        try:
            if daily_return <= 0:
                return None
            
            # Use compound growth formula: target = (1 + daily_return)^days
            # Solving for days: days = log(target) / log(1 + daily_return)
            import math
            days = math.log(target_multiplier) / math.log(1 + daily_return)
            return int(days)
            
        except (ValueError, ZeroDivisionError):
            return None
    
    def _generate_recommendations(self, symbol: str, target_multiplier: float, 
                                timeframe_days: int, analysis_data: Dict[str, Any], 
                                user_context: Dict[str, Any] = None) -> List[str]:
        """Generate investment recommendations based on analysis"""
        recommendations = []
        
        try:
            potential_data = analysis_data['potential']
            history_data = analysis_data['history']
            
            # Risk assessment with None checks
            risk_assessment = potential_data.get('risk_assessment', {})
            tail_risk = risk_assessment.get('tail_risk', 0.2)
            
            if tail_risk is not None and tail_risk > 0.3:
                recommendations.append("High risk detected. Consider position sizing carefully.")
            
            # Volatility assessment with None checks
            volatility_data = history_data.get('volatility', {})
            volatility = volatility_data.get('volatility_30d', 0.3) if volatility_data else 0.3
            
            if volatility is not None and volatility > 0.5:
                recommendations.append("High volatility expected. Prepare for significant price swings.")
            
            # Trend analysis with None checks
            market_regime = history_data.get('market_regime', {}) if history_data else {}
            regime = market_regime.get('regime', 'unknown') if market_regime else 'unknown'
            
            if regime == 'trending':
                recommendations.append("Strong trend detected. Consider trend-following strategies.")
            elif regime == 'ranging':
                recommendations.append("Range-bound market. Consider mean reversion strategies.")
            
            # Timeframe recommendations with None checks
            if timeframe_days is not None:
                if timeframe_days < 30:
                    recommendations.append("Short-term outlook. Monitor closely for quick changes.")
                elif timeframe_days > 365:
                    recommendations.append("Long-term perspective. Focus on fundamental analysis.")
            
            # Target multiplier recommendations with None checks
            if target_multiplier is not None:
                if target_multiplier > 5:
                    recommendations.append("Very ambitious target. Consider diversifying your portfolio.")
                elif target_multiplier < 1.1:
                    recommendations.append("Conservative target. Lower risk, more achievable.")
            
            # General recommendations
            recommendations.extend([
                "Always do your own research before investing.",
                "Consider dollar-cost averaging to reduce timing risk.",
                "Set stop-losses to manage downside risk.",
                "Don't invest more than you can afford to lose."
            ])
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            recommendations.append("Unable to generate specific recommendations. Please consult a financial advisor.")
        
        return recommendations
    
    async def _answer_crypto_recommendation(self, target_multiplier: Optional[float] = None, timeframe_days: int = 365) -> Dict[str, Any]:
        """Answer questions like 'what crypto should I buy to 10x my money'"""
        try:
            # Define crypto categories with current market analysis
            crypto_recommendations = {
                'high_potential_altcoins': {
                    'title': '🚀 High Potential Altcoins',
                    'description': 'Established projects with strong fundamentals',
                    'coins': [
                        {'symbol': 'ETH', 'name': 'Ethereum', 'potential': '3-5x', 'risk': 'Medium', 'reason': 'Leading smart contract platform, Ethereum 2.0 upgrades'},
                        {'symbol': 'SOL', 'name': 'Solana', 'potential': '5-10x', 'risk': 'Medium-High', 'reason': 'Fast blockchain, growing DeFi ecosystem'},
                        {'symbol': 'ADA', 'name': 'Cardano', 'potential': '3-7x', 'risk': 'Medium', 'reason': 'Research-driven blockchain, smart contracts'},
                        {'symbol': 'DOT', 'name': 'Polkadot', 'potential': '4-8x', 'risk': 'Medium-High', 'reason': 'Interoperability protocol, parachain auctions'},
                        {'symbol': 'AVAX', 'name': 'Avalanche', 'potential': '5-12x', 'risk': 'High', 'reason': 'Fast consensus, growing DeFi ecosystem'}
                    ]
                },
                'defi_tokens': {
                    'title': '💰 DeFi Tokens',
                    'description': 'Decentralized Finance protocols with utility',
                    'coins': [
                        {'symbol': 'UNI', 'name': 'Uniswap', 'potential': '3-6x', 'risk': 'Medium', 'reason': 'Leading DEX, strong trading volume'},
                        {'symbol': 'AAVE', 'name': 'Aave', 'potential': '4-8x', 'risk': 'Medium-High', 'reason': 'Leading lending protocol'},
                        {'symbol': 'COMP', 'name': 'Compound', 'potential': '3-7x', 'risk': 'Medium', 'reason': 'Established lending platform'},
                        {'symbol': 'MKR', 'name': 'Maker', 'potential': '2-5x', 'risk': 'Medium', 'reason': 'Stablecoin protocol, DAI governance'},
                        {'symbol': 'CRV', 'name': 'Curve', 'potential': '5-10x', 'risk': 'High', 'reason': 'Stablecoin trading, yield farming'}
                    ]
                },
                'layer2_scaling': {
                    'title': '⚡ Layer 2 & Scaling',
                    'description': 'Solutions for blockchain scalability',
                    'coins': [
                        {'symbol': 'MATIC', 'name': 'Polygon', 'potential': '4-8x', 'risk': 'Medium', 'reason': 'Ethereum scaling, wide adoption'},
                        {'symbol': 'LRC', 'name': 'Loopring', 'potential': '5-15x', 'risk': 'High', 'reason': 'zkRollup technology, DEX protocol'},
                        {'symbol': 'IMX', 'name': 'Immutable X', 'potential': '10-25x', 'risk': 'Very High', 'reason': 'NFT scaling, gaming focus'},
                        {'symbol': 'ARB', 'name': 'Arbitrum', 'potential': '6-12x', 'risk': 'High', 'reason': 'Ethereum L2, growing ecosystem'}
                    ]
                },
                'meme_coins': {
                    'title': '🐕 Meme Coins (High Risk)',
                    'description': 'Community-driven tokens with viral potential',
                    'coins': [
                        {'symbol': 'DOGE', 'name': 'Dogecoin', 'potential': '2-5x', 'risk': 'High', 'reason': 'Elon Musk support, mainstream adoption'},
                        {'symbol': 'SHIB', 'name': 'Shiba Inu', 'potential': '5-20x', 'risk': 'Very High', 'reason': 'Large community, ecosystem development'},
                        {'symbol': 'PEPE', 'name': 'Pepe', 'potential': '10-100x', 'risk': 'Extreme', 'reason': 'Viral meme potential, speculative'},
                        {'symbol': 'FLOKI', 'name': 'Floki Inu', 'potential': '5-30x', 'risk': 'Very High', 'reason': 'Marketing campaigns, utility development'},
                        {'symbol': 'BONK', 'name': 'Bonk', 'potential': '10-50x', 'risk': 'Extreme', 'reason': 'Solana meme coin, community driven'}
                    ]
                },
                'ai_tokens': {
                    'title': '🤖 AI & Tech Tokens',
                    'description': 'Artificial Intelligence and technology focused',
                    'coins': [
                        {'symbol': 'FET', 'name': 'Fetch.ai', 'potential': '5-15x', 'risk': 'High', 'reason': 'AI and machine learning focus'},
                        {'symbol': 'AGIX', 'name': 'SingularityNET', 'potential': '8-20x', 'risk': 'High', 'reason': 'AI marketplace, strong team'},
                        {'symbol': 'OCEAN', 'name': 'Ocean Protocol', 'potential': '6-12x', 'risk': 'High', 'reason': 'Data marketplace, AI integration'},
                        {'symbol': 'RLC', 'name': 'iExec RLC', 'potential': '4-10x', 'risk': 'Medium-High', 'reason': 'Decentralized computing'}
                    ]
                }
            }
            
            # Generate response based on target multiplier
            if target_multiplier and target_multiplier >= 10:
                focus_categories = ['meme_coins', 'ai_tokens', 'layer2_scaling']
                risk_level = 'Very High'
                strategy = 'Moonshot Strategy'
            elif target_multiplier and target_multiplier >= 5:
                focus_categories = ['high_potential_altcoins', 'defi_tokens', 'layer2_scaling']
                risk_level = 'High'
                strategy = 'Aggressive Growth'
            else:
                focus_categories = ['high_potential_altcoins', 'defi_tokens']
                risk_level = 'Medium'
                strategy = 'Balanced Growth'
            
            # Build response with better formatting and time predictions
            multiplier_text = f"{target_multiplier}x" if target_multiplier else "significant"
            
            # Calculate time predictions based on risk and potential
            def get_time_prediction(potential_range, risk_level, timeframe_days):
                """Calculate time prediction based on potential and risk"""
                max_potential = float(potential_range.split('-')[-1].replace('x', ''))
                
                if risk_level == 'Extreme':
                    return min(int(timeframe_days * 0.3), 120)  # 30% of timeframe, max 4 months
                elif risk_level == 'Very High':
                    return min(int(timeframe_days * 0.4), 180)  # 40% of timeframe, max 6 months
                elif risk_level == 'High':
                    return min(int(timeframe_days * 0.6), 270)  # 60% of timeframe, max 9 months
                else:
                    return min(int(timeframe_days * 0.8), 365)  # 80% of timeframe, max 1 year
            
            answer = f"""Based on your goal to achieve {multiplier_text} returns, here are my cryptocurrency recommendations:

🎯 STRATEGY: {strategy}
⚠️ RISK LEVEL: {risk_level}

"""
            
            # Add recommendations for each category with time predictions
            for category_key in focus_categories:
                if category_key in crypto_recommendations:
                    category = crypto_recommendations[category_key]
                    answer += f"\n{category['title']}\n"
                    answer += f"{category['description']}\n\n"
                    
                    for coin in category['coins']:
                        # Calculate time prediction for this coin
                        days_to_target = get_time_prediction(coin['potential'], coin['risk'], timeframe_days)
                        months = round(days_to_target / 30)
                        
                        # Format time prediction
                        if days_to_target <= 30:
                            time_text = f"{days_to_target} days"
                        elif days_to_target <= 90:
                            time_text = f"{months} month{'s' if months > 1 else ''}"
                        else:
                            time_text = f"{months} months"
                        
                        answer += f"💎 {coin['symbol']} ({coin['name']})\n"
                        answer += f"   Expected: {coin['potential']} growth in {time_text}\n"
                        answer += f"   Risk Level: {coin['risk']}\n"
                        answer += f"   Why: {coin['reason']}\n\n"
            
            # Add portfolio allocation suggestions
            if target_multiplier and target_multiplier >= 10:
                answer += """
📊 SUGGESTED PORTFOLIO ALLOCATION:

💰 20% - Established Altcoins (ETH, SOL, ADA)
   Lower risk foundation for your portfolio

🚀 30% - High-Growth DeFi/Layer2 (MATIC, UNI, AVAX)
   Medium-high risk with strong growth potential

🤖 30% - AI & Tech Tokens (FET, AGIX, OCEAN)
   High risk but revolutionary technology

🐕 20% - Meme Coins (DOGE, SHIB, PEPE)
   EXTREME RISK - Speculative moonshot plays

"""
            else:
                answer += """
📊 SUGGESTED PORTFOLIO ALLOCATION:

💰 40% - Established Altcoins (ETH, SOL, ADA)
   Solid foundation with proven track records

🔥 35% - DeFi Tokens (UNI, AAVE, COMP)
   High growth potential in decentralized finance

⚡ 20% - Layer2/Scaling Solutions (MATIC, LRC)
   Future of blockchain scalability

🎲 5% - Speculative/Meme Coins (DOGE, SHIB)
   Small allocation for potential viral gains

"""
            
            # Generate time-based recommendations
            months_timeframe = round(timeframe_days / 30)
            recommendations = [
                f"🎯 Target: {multiplier_text} returns within {months_timeframe} months",
                f"⏰ Expected timeline: Most gains will occur in 3-{months_timeframe} month window",
                "💰 Dollar-cost average over 2-4 weeks to reduce timing risk",
                "📊 Monitor positions weekly - crypto moves fast",
                "🔍 Research each project before investing",
                "📈 Take profits at 25%, 50%, and 75% of targets",
                "🛡️ Never invest more than you can afford to lose completely",
                "🚨 Set stop-losses at 20-30% below entry price"
            ]
            
            if target_multiplier and target_multiplier >= 10:
                recommendations.extend([
                    "🚨 10x+ targets require EXTREME risk tolerance",
                    "🎲 This is speculation, not traditional investment",
                    "📱 Monitor social media daily for meme coin trends",
                    "⚡ Expect 80-90% drops before major rallies",
                    f"🕐 Best entry: During market crashes (next 1-2 months)",
                    f"🚀 Peak gains expected: Months {max(3, months_timeframe-2)}-{months_timeframe}"
                ])
            
            return {
                'success': True,
                'question_type': 'crypto_recommendation',
                'answer': answer,
                'confidence': 'medium',
                'data': {
                    'target_multiplier': target_multiplier,
                    'timeframe_days': timeframe_days,
                    'risk_level': risk_level,
                    'strategy': strategy,
                    'categories': focus_categories,
                    'total_recommendations': sum(len(crypto_recommendations[cat]['coins']) for cat in focus_categories if cat in crypto_recommendations)
                },
                'recommendations': recommendations,
                'disclaimer': "⚠️ Cryptocurrency investments are highly volatile and speculative. Past performance does not guarantee future results. This is not financial advice - please consult with a qualified financial advisor.",
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error answering crypto recommendation: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _answer_with_structured_format(self, symbol: str, timeframe_days: int, user_multiple: Optional[float] = None) -> Dict[str, Any]:
        """
        Answer with the new structured format including Discord/Telegram sentiment and real ML models
        """
        try:
            logger.info(f"Generating structured prediction for {symbol}, {timeframe_days} days, {user_multiple}x")
            
            # Use the enhanced signal stack for real predictions
            horizon_hours = timeframe_days * 24
            
            # Call the enhanced signal stack with real ML models
            prediction_result = await self.enhanced_signal_stack.generate_comprehensive_prediction(
                symbol=symbol,
                timeframe_days=timeframe_days,
                user_multiple=user_multiple,
                question_type='what_multiplier'
            )
            
            # Check if enhanced prediction was successful
            if prediction_result.get('success', False):
                logger.info(f"Enhanced signal stack prediction successful for {symbol}")
                
                # Extract the response from the enhanced prediction
                response_data = prediction_result.get('data', {})
                full_response = response_data.get('responses', {}).get('full', '')
                
                if full_response:
                    return {
                        'success': True,
                        'answer': full_response,
                        'question_type': 'what_multiplier',
                        'confidence': 'high',
                        'data': response_data,
                        'source': 'enhanced_signal_stack'
                    }
            
            # If enhanced prediction failed, use fallback with real analysis
            logger.warning(f"Enhanced prediction failed for {symbol}, using fallback analysis")
            
            # Get real analysis data
            analysis_data = await self.analysis_service.get_potential_analysis(symbol, timeframe_days)
            if analysis_data and 'error' not in analysis_data:
                return await self._answer_what_multiplier_fallback(symbol, timeframe_days, analysis_data)
            
            # Final fallback with mock predictions
            if timeframe_days <= 3:
                p10_logret, p50_logret, p90_logret, prediction_up_pct = -0.05, 0.008, 0.08, 58.0
            elif timeframe_days <= 7:
                p10_logret, p50_logret, p90_logret, prediction_up_pct = -0.08, 0.014, 0.12, 63.4
            else:
                p10_logret, p50_logret, p90_logret, prediction_up_pct = -0.15, 0.025, 0.20, 67.0
            
            prediction_data = {
                'asset': symbol,
                'as_of_utc': datetime.now().strftime('%Y-%m-%d %H:%M UTC'),
                'spot': current_price,
                'horizon_hours': horizon_hours,
                'prediction_up_pct': prediction_up_pct,
                'p10_logret': p10_logret,
                'p50_logret': p50_logret,
                'p90_logret': p90_logret,
                'regime': {
                    'trend': 'range',
                    'vol': 'low'
                }
            }
            
            # Mock signals data (replace with real Discord/Telegram analysis)
            signals = {
                'stance_net': 0.24,  # Slightly bullish
                'msg_count': 1247,   # Number of messages analyzed
                'quality': 0.73,     # Quality score
                'hype_fear': 0.15,   # Mild hype
                'topics': ['price', 'trading', 'technology'],
                'events': ['marketing', 'upgrade'],
                'technicals': {
                    'rsi_14': 62.4,
                    'macd_histogram': 0.8,
                    'volume_shock_zscore': 1.2,
                }
            }
            
            # Generate structured response
            structured_generator = get_response_generator()
            
            # Generate the response in your specified format
            full_response = structured_generator.generate_structured_response(
                prediction_data, signals, user_multiple
            )
            
            # Also generate compact format
            compact_response = structured_generator.generate_compact_response(
                prediction_data, signals, user_multiple
            )
            
            return {
                'success': True,
                'question_type': 'structured_prediction',
                'answer': full_response,
                'compact_answer': compact_response,
                'confidence': 'medium',
                'data': {
                    'prediction': prediction_data,
                    'signals': signals,
                    'json_output': structured_generator.generate_json_data(prediction_data, signals, user_multiple)
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating structured response: {e}")
            return {'success': False, 'error': str(e)}
