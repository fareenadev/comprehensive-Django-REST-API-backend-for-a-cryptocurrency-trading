"""
Response Generator Module
Generates natural language responses for financial advisor questions
"""

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class ResponseGenerator:
    """
    Generates natural language responses for different types of financial questions
    """
    
    def __init__(self):
        self.confidence_thresholds = {
            'high': 0.7,
            'medium': 0.5,
            'low': 0.3
        }
    
    def generate_will_reach_response(self, symbol: str, target_multiplier: float, 
                                   timeframe_days: int, probability: float,
                                   current_price: float, target_price: float, 
                                   analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate response for 'Will X be Yx in Z time?' questions"""
        try:
            # Determine confidence level
            confidence_level = self._get_confidence_level(probability)
            
            # Format prices
            current_price_str = self._format_price(current_price)
            target_price_str = self._format_price(target_price)
            timeframe_str = self._format_timeframe(timeframe_days)
            
            # Generate main answer
            if probability >= 0.7:
                answer = f"Based on current analysis, {symbol} has a {probability:.1%} probability of reaching {target_multiplier}x ({target_price_str}) within {timeframe_str}. This represents a STRONG POSSIBILITY given current market conditions."
            elif probability >= 0.4:
                answer = f"Based on current analysis, {symbol} has a {probability:.1%} probability of reaching {target_multiplier}x ({target_price_str}) within {timeframe_str}. This represents a MODERATE POSSIBILITY with significant upside potential."
            elif probability >= 0.2:
                answer = f"Based on current analysis, {symbol} has a {probability:.1%} probability of reaching {target_multiplier}x ({target_price_str}) within {timeframe_str}. This represents a CHALLENGING BUT POSSIBLE scenario."
            else:
                answer = f"Based on current analysis, {symbol} has a {probability:.1%} probability of reaching {target_multiplier}x ({target_price_str}) within {timeframe_str}. This represents a LOW PROBABILITY scenario that would require exceptional market conditions."
            
            # Add context
            context = self._get_market_context(analysis_data)
            if context:
                answer += f"\n\nMARKET CONTEXT: {context}"
            
            # Add risk warning
            if target_multiplier > 5:
                answer += f"\n\n⚠️ HIGH RISK WARNING: A {target_multiplier}x return is extremely ambitious and carries significant risk. Consider this a speculative investment."
            
            return {
                'answer': answer,
                'confidence': confidence_level,
                'probability': probability
            }
            
        except Exception as e:
            logger.error(f"Error generating will_reach_response: {e}")
            return {
                'answer': f"I cannot provide a reliable prediction for {symbol} reaching {target_multiplier}x in {timeframe_days} days due to analysis limitations.",
                'confidence': 'low',
                'probability': 0.1
            }
    
    def generate_what_multiplier_response(self, symbol: str, timeframe_days: int,
                                        expected_price: float, expected_multiple: float,
                                        lower_price: float, upper_price: float,
                                        analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate response for 'What will X be worth in Y time?' questions"""
        try:
            # Determine confidence level based on volatility
            volatility = analysis_data['history'].get('volatility', {}).get('volatility_30d', 0.3)
            confidence_level = self._get_confidence_level_from_volatility(volatility)
            
            # Format prices and timeframe
            expected_price_str = self._format_price(expected_price)
            lower_price_str = self._format_price(lower_price)
            upper_price_str = self._format_price(upper_price)
            timeframe_str = self._format_timeframe(timeframe_days)
            
            # Calculate percentage change
            percentage_change = (expected_multiple - 1) * 100
            
            # Generate main answer with multiplier focus
            if expected_multiple >= 2.0:
                multiplier_text = f"{expected_multiple:.1f}x"
                direction = "significantly UP"
                answer = f"Based on current analysis, {symbol} is expected to reach {multiplier_text} ({expected_price_str}) within {timeframe_str}. This means the price will go {direction}, representing a {percentage_change:+.1f}% gain."
            elif expected_multiple >= 1.5:
                multiplier_text = f"{expected_multiple:.1f}x"
                direction = "UP"
                answer = f"Based on current analysis, {symbol} is expected to reach {multiplier_text} ({expected_price_str}) within {timeframe_str}. This means the price will go {direction}, representing a {percentage_change:+.1f}% gain."
            elif expected_multiple >= 1.1:
                multiplier_text = f"{expected_multiple:.1f}x"
                direction = "slightly UP"
                answer = f"Based on current analysis, {symbol} is expected to reach {multiplier_text} ({expected_price_str}) within {timeframe_str}. This means the price will go {direction}, representing a {percentage_change:+.1f}% gain."
            elif expected_multiple <= 0.8:
                multiplier_text = f"{expected_multiple:.1f}x"
                direction = "DOWN"
                answer = f"Based on current analysis, {symbol} is expected to reach {multiplier_text} ({expected_price_str}) within {timeframe_str}. This means the price will go {direction}, representing a {percentage_change:+.1f}% loss."
            elif expected_multiple <= 0.9:
                multiplier_text = f"{expected_multiple:.1f}x"
                direction = "slightly DOWN"
                answer = f"Based on current analysis, {symbol} is expected to reach {multiplier_text} ({expected_price_str}) within {timeframe_str}. This means the price will go {direction}, representing a {percentage_change:+.1f}% decline."
            else:
                multiplier_text = f"{expected_multiple:.1f}x"
                direction = "SIDEWAYS"
                answer = f"Based on current analysis, {symbol} is expected to reach {multiplier_text} ({expected_price_str}) within {timeframe_str}. This means the price will move {direction}, staying relatively stable with a {percentage_change:+.1f}% change."
            
            # Add confidence range
            answer += f"\n\nCONFIDENCE RANGE: {lower_price_str} - {upper_price_str} (80% confidence interval)"
            
            # Add market context
            context = self._get_market_context(analysis_data)
            if context:
                answer += f"\n\nMARKET CONTEXT: {context}"
            
            return {
                'answer': answer,
                'confidence': confidence_level,
                'expected_multiple': expected_multiple
            }
            
        except Exception as e:
            logger.error(f"Error generating what_multiplier_response: {e}")
            return {
                'answer': f"I cannot provide a reliable price prediction for {symbol} in {timeframe_days} days due to analysis limitations.",
                'confidence': 'low',
                'expected_multiple': 1.0
            }
    
    def generate_when_multiplier_response(self, symbol: str, target_multiplier: float,
                                        estimated_days: int, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate response for 'When will X reach Yx?' questions"""
        try:
            # Determine confidence level
            confidence_level = 'low'  # Time predictions are inherently uncertain
            
            if estimated_days is None:
                answer = f"Based on current market conditions, it's difficult to predict when {symbol} will reach {target_multiplier}x. The current trend suggests this target may not be achievable in the near term."
            else:
                timeframe_str = self._format_timeframe(estimated_days)
                answer = f"Based on current growth trends, {symbol} could potentially reach {target_multiplier}x in approximately {timeframe_str}. However, this is a rough estimate and actual results may vary significantly."
            
            # Add context about uncertainty
            answer += f"\n\n⚠️ IMPORTANT NOTE: Time predictions are highly uncertain due to market volatility and changing conditions. This estimate is based on recent trends and should not be considered a guarantee."
            
            # Add market context
            context = self._get_market_context(analysis_data)
            if context:
                answer += f"\n\nMARKET CONTEXT: {context}"
            
            return {
                'answer': answer,
                'confidence': confidence_level,
                'estimated_days': estimated_days
            }
            
        except Exception as e:
            logger.error(f"Error generating when_multiplier_response: {e}")
            return {
                'answer': f"I cannot provide a reliable timeline for {symbol} reaching {target_multiplier}x due to analysis limitations.",
                'confidence': 'low',
                'estimated_days': None
            }
    
    def generate_general_response(self, symbol: str, timeframe_days: int,
                                analysis_data: Dict[str, Any], original_question: str) -> Dict[str, Any]:
        """Generate response for general questions about a cryptocurrency"""
        try:
            # Get key metrics
            current_price = analysis_data['current_price']
            history_data = analysis_data['history']
            potential_data = analysis_data['potential']
            
            # Format current price
            current_price_str = self._format_price(current_price)
            
            # Get market regime
            market_regime = history_data.get('market_regime', {})
            regime = market_regime.get('regime', 'unknown')
            
            # Get volatility
            volatility = history_data.get('volatility', {}).get('volatility_30d', 0)
            
            # Get expected return
            expected_return = potential_data.get('expected_return', {})
            expected_multiple = expected_return.get('multiple', 1.0)
            percentage_change = (expected_multiple - 1) * 100
            
            # Generate response
            answer = f"Based on current analysis of {symbol}:\n\n"
            answer += f"CURRENT PRICE: {current_price_str}\n"
            answer += f"MARKET REGIME: {regime.title()}\n"
            answer += f"VOLATILITY (30d): {volatility:.1%}\n"
            answer += f"EXPECTED RETURN: {percentage_change:+.1f}% over {timeframe_days} days\n\n"
            
            # Add market context
            context = self._get_market_context(analysis_data)
            if context:
                answer += f"MARKET CONTEXT: {context}\n\n"
            
            # Add specific insights based on the question
            if 'volatile' in original_question.lower() or 'volatility' in original_question.lower():
                if volatility > 0.5:
                    answer += "⚠️ HIGH VOLATILITY: This cryptocurrency is experiencing high volatility, which means significant price swings are expected."
                else:
                    answer += "📊 MODERATE VOLATILITY: This cryptocurrency has relatively stable price movements."
            
            if 'safe' in original_question.lower() or 'risk' in original_question.lower():
                risk_assessment = potential_data.get('risk_assessment', {})
                tail_risk = risk_assessment.get('tail_risk', 0.2)
                if tail_risk > 0.3:
                    answer += "⚠️ HIGH RISK: This investment carries significant downside risk."
                else:
                    answer += "📈 MODERATE RISK: This investment has moderate risk levels."
            
            return {
                'answer': answer,
                'confidence': 'medium'
            }
            
        except Exception as e:
            logger.error(f"Error generating general_response: {e}")
            return {
                'answer': f"I can provide general information about {symbol}, but I need a more specific question to give you a detailed analysis.",
                'confidence': 'low'
            }
    
    def _get_confidence_level(self, probability: float) -> str:
        """Determine confidence level based on probability"""
        if probability >= self.confidence_thresholds['high']:
            return 'high'
        elif probability >= self.confidence_thresholds['medium']:
            return 'medium'
        else:
            return 'low'
    
    def _get_confidence_level_from_volatility(self, volatility: float) -> str:
        """Determine confidence level based on volatility"""
        if volatility < 0.2:
            return 'high'
        elif volatility < 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _format_price(self, price: float) -> str:
        """Format price for display"""
        if price >= 1000:
            return f"${price:,.0f}"
        elif price >= 1:
            return f"${price:,.2f}"
        else:
            return f"${price:.4f}"
    
    def _format_timeframe(self, days: int) -> str:
        """Format timeframe for display"""
        if days >= 365:
            years = days / 365
            if years == 1:
                return "1 year"
            else:
                return f"{years:.1f} years"
        elif days >= 30:
            months = days / 30
            if months == 1:
                return "1 month"
            else:
                return f"{months:.1f} months"
        elif days >= 7:
            weeks = days / 7
            if weeks == 1:
                return "1 week"
            else:
                return f"{weeks:.1f} weeks"
        else:
            if days == 1:
                return "1 day"
            else:
                return f"{days} days"
    
    def _get_market_context(self, analysis_data: Dict[str, Any]) -> str:
        """Get market context for the response"""
        try:
            history_data = analysis_data['history']
            potential_data = analysis_data['potential']
            
            context_parts = []
            
            # Market regime
            market_regime = history_data.get('market_regime', {})
            regime = market_regime.get('regime', 'unknown')
            if regime != 'unknown':
                context_parts.append(f"Market is in a {regime} phase")
            
            # Trend indicators
            technical_indicators = history_data.get('technical_indicators', {})
            rsi = technical_indicators.get('rsi_14', 50)
            if rsi > 70:
                context_parts.append("RSI indicates overbought conditions")
            elif rsi < 30:
                context_parts.append("RSI indicates oversold conditions")
            
            # Volatility
            volatility = history_data.get('volatility', {}).get('volatility_30d', 0)
            if volatility > 0.5:
                context_parts.append("High volatility environment")
            elif volatility < 0.2:
                context_parts.append("Low volatility environment")
            
            # Sentiment
            sentiment = history_data.get('sentiment', {})
            overall_sentiment = sentiment.get('overall_sentiment', 0)
            if overall_sentiment > 0.3:
                context_parts.append("Positive market sentiment")
            elif overall_sentiment < -0.3:
                context_parts.append("Negative market sentiment")
            
            return ". ".join(context_parts) + "." if context_parts else ""
            
        except Exception as e:
            logger.error(f"Error getting market context: {e}")
            return ""
