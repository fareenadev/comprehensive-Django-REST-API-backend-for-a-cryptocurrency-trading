"""
Structured Response Generator
Creates the exact response format with Quick Take, Scenario Map, and JSON output
"""

import json
import math
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from django.utils import timezone

logger = logging.getLogger(__name__)


class StructuredResponseGenerator:
    """
    Generates structured responses in the specified format
    """
    
    def __init__(self):
        pass
    
    def convert_logret_to_price_change(self, logret: float) -> Dict[str, float]:
        """
        Convert log-return to price change, multiple, and target price
        """
        pct_change = (math.exp(logret) - 1) * 100
        multiple = math.exp(logret)
        
        return {
            'pct_change': pct_change,
            'multiple': multiple,
            'logret': logret
        }
    
    def calculate_target_price(self, spot_price: float, logret: float) -> float:
        """
        Calculate target price from spot and log return
        """
        return spot_price * math.exp(logret)
    
    def calculate_user_x_probability(self, spot_price: float, user_multiple: float, 
                                   p10_logret: float, p50_logret: float, p90_logret: float) -> Dict:
        """
        Calculate probability of reaching user's target multiple
        """
        required_price = spot_price * user_multiple
        required_logret = math.log(user_multiple)
        
        # Simple probability estimation based on quantiles
        if required_logret <= p10_logret:
            prob = 90  # Very high
            level = "very high"
        elif required_logret <= p50_logret:
            prob = 70  # High
            level = "high"
        elif required_logret <= p90_logret:
            prob = 30  # Moderate
            level = "moderate"
        elif required_logret <= p90_logret * 1.5:
            prob = 10  # Low
            level = "low"
        else:
            prob = 1   # Very low
            level = "very low"
        
        return {
            'required_price': required_price,
            'required_logret': required_logret,
            'probability': prob,
            'level': level
        }
    
    def get_confidence_level(self, signals: Dict) -> str:
        """
        Determine confidence level based on signals
        """
        msg_count = signals.get('msg_count', 0)
        quality = signals.get('quality', 0)
        
        if msg_count >= 100 and quality >= 0.7:
            return "high"
        elif msg_count >= 50 and quality >= 0.5:
            return "medium"
        else:
            return "low"
    
    def get_regime_description(self, regime: Dict) -> str:
        """
        Get human-readable regime description
        """
        trend = regime.get('trend', 'range')
        vol = regime.get('vol', 'low')
        
        descriptions = {
            ('trend', 'low'): 'Trending with low volatility',
            ('trend', 'med'): 'Trending with moderate volatility', 
            ('trend', 'high'): 'Trending with high volatility',
            ('range', 'low'): 'Range-bound with low volatility',
            ('range', 'med'): 'Range-bound with moderate volatility',
            ('range', 'high'): 'Range-bound with high volatility',
        }
        
        return descriptions.get((trend, vol), f"{trend}/{vol}")
    
    def generate_technical_brief(self, signals: Dict) -> str:
        """
        Generate technical analysis brief
        """
        technicals = signals.get('technicals', {})
        
        if not technicals:
            return "Technical indicators neutral"
        
        # Extract key indicators
        rsi = technicals.get('rsi_14')
        macd = technicals.get('macd_histogram')
        volume_shock = technicals.get('volume_shock_zscore')
        
        brief_parts = []
        
        if rsi:
            if rsi > 70:
                brief_parts.append("RSI overbought")
            elif rsi < 30:
                brief_parts.append("RSI oversold")
            else:
                brief_parts.append("RSI neutral")
        
        if macd:
            if macd > 0:
                brief_parts.append("MACD bullish")
            else:
                brief_parts.append("MACD bearish")
        
        if volume_shock and abs(volume_shock) > 2:
            brief_parts.append("Volume shock detected")
        
        return "; ".join(brief_parts) if brief_parts else "Technical indicators neutral"
    
    def generate_one_sentence_summary(self, prediction_data: Dict, signals: Dict) -> str:
        """
        Generate one-sentence bottom line summary
        """
        regime = prediction_data.get('regime', {})
        p_up = prediction_data.get('prediction_up_pct', 50)
        stance_net = signals.get('stance_net', 0)
        
        trend = regime.get('trend', 'range')
        vol = regime.get('vol', 'low')
        
        if trend == 'range' and vol == 'low':
            if p_up > 60:
                return "Range-bound; mild upside; modest bullish sentiment detected."
            elif p_up < 40:
                return "Range-bound; mild downside; bearish sentiment emerging."
            else:
                return "Range-bound; sideways movement; no high-conviction catalyst detected."
        elif trend == 'trend' and p_up > 60:
            return "Trending higher; momentum building; bullish signals strengthening."
        elif trend == 'trend' and p_up < 40:
            return "Downtrend active; bearish momentum; caution advised."
        else:
            return "Mixed signals; uncertain direction; await clearer catalyst."
    
    def generate_reasonability_note(self, user_multiple: float, horizon_hours: int, prob: float) -> str:
        """
        Generate reasonability comment for user's target
        """
        days = horizon_hours / 24
        
        if user_multiple >= 2.0:  # 2x or more
            if days <= 7:
                return f"Would require a +{(user_multiple-1)*100:.0f}% move in {days:.0f} days—historically rare outside major catalysts."
            elif days <= 30:
                return f"A {user_multiple:.1f}× move in {days:.0f} days is ambitious but possible during strong market cycles."
            else:
                return f"Long-term {user_multiple:.1f}× target is reasonable given crypto's growth potential."
        elif user_multiple >= 1.5:  # 1.5x
            if days <= 7:
                return f"A {(user_multiple-1)*100:.0f}% gain in {days:.0f} days requires strong momentum but is achievable."
            else:
                return f"Moderate {user_multiple:.1f}× target aligns with typical crypto volatility over {days:.0f} days."
        else:  # Less than 1.5x
            return f"Conservative target; achievable in current market conditions."
    
    def generate_structured_response(self, prediction_data: Dict, signals: Dict, user_multiple: Optional[float] = None) -> str:
        """
        Generate the complete structured response
        """
        try:
            # Extract data
            asset = prediction_data.get('asset', 'ETH')
            horizon_hours = prediction_data.get('horizon_hours', 24)
            spot_price = float(prediction_data.get('spot', 0))
            
            # Log returns and prices
            p10_logret = prediction_data.get('p10_logret', -0.1)
            p50_logret = prediction_data.get('p50_logret', 0.0)
            p90_logret = prediction_data.get('p90_logret', 0.1)
            
            p10_price = self.calculate_target_price(spot_price, p10_logret)
            p50_price = self.calculate_target_price(spot_price, p50_logret)
            p90_price = self.calculate_target_price(spot_price, p90_logret)
            
            # Convert to percentages and multiples
            p50_change = self.convert_logret_to_price_change(p50_logret)
            
            # Prediction probability
            p_up = prediction_data.get('prediction_up_pct', 50)
            
            # Regime
            regime = prediction_data.get('regime', {'trend': 'range', 'vol': 'low'})
            
            # Confidence
            confidence = self.get_confidence_level(signals)
            
            # Time formatting
            if horizon_hours < 24:
                horizon_str = f"{horizon_hours}h"
            else:
                days = horizon_hours / 24
                horizon_str = f"{days:.0f}d" if days == int(days) else f"{days:.1f}d"
            
            # As of timestamp
            as_of_utc = prediction_data.get('as_of_utc', timezone.now().strftime('%Y-%m-%d %H:%M UTC'))
            
            # Generate response sections
            response_parts = []
            
            # Quick Take
            response_parts.append("=== QUICK TAKE ===")
            response_parts.append(f"Asset: {asset}")
            response_parts.append(f"Horizon: {horizon_str}")
            response_parts.append(f"Spot: ${spot_price:,.2f} (as of {as_of_utc})")
            response_parts.append(f"Base case (P50): {p50_change['pct_change']:+.1f}% → ~{p50_change['multiple']:.2f}× → ${p50_price:,.2f}")
            response_parts.append(f"Confidence band (80%): ${p10_price:,.2f} – ${p90_price:,.2f}")
            response_parts.append(f"Prediction (% up): {p_up:.0f}% (calibrated)")
            response_parts.append(f"Bottom line: {self.generate_one_sentence_summary(prediction_data, signals)}")
            response_parts.append("")
            
            # User X check if provided
            if user_multiple:
                user_x_data = self.calculate_user_x_probability(spot_price, user_multiple, p10_logret, p50_logret, p90_logret)
                response_parts.append(f"=== CAN IT DO {user_multiple:.1f}× BY {horizon_str.upper()}? ===")
                response_parts.append(f"Required price: ${user_x_data['required_price']:,.2f}")
                response_parts.append(f"Model view: {user_x_data['probability']}% chance ({user_x_data['level']})")
                response_parts.append(f"Comment: {self.generate_reasonability_note(user_multiple, horizon_hours, user_x_data['probability'])}")
                response_parts.append("")
            
            # Scenario Map
            response_parts.append("=== SCENARIO MAP ===")
            response_parts.append(f"Bear (P10): ${p10_price:,.2f} | {self.convert_logret_to_price_change(p10_logret)['pct_change']:+.1f}% downside scenario")
            response_parts.append(f"Base (P50): ${p50_price:,.2f} | {p50_change['pct_change']:+.1f}% expected outcome")
            response_parts.append(f"Bull (P90): ${p90_price:,.2f} | {self.convert_logret_to_price_change(p90_logret)['pct_change']:+.1f}% upside scenario")
            response_parts.append("")
            
            # Signals Snapshot
            response_parts.append("=== SIGNALS SNAPSHOT ===")
            response_parts.append(f"Market regime: {self.get_regime_description(regime)}")
            response_parts.append(f"Technical: {self.generate_technical_brief(signals)}")
            
            stance_net = signals.get('stance_net', 0)
            msg_count = signals.get('msg_count', 0)
            quality = signals.get('quality', 0)
            response_parts.append(f"Sentiment (Discord/Telegram): net {stance_net:+.2f} (msgs: {msg_count}, quality: {quality:.1f})")
            
            hype_fear = signals.get('hype_fear', 0)
            response_parts.append(f"Hype–Fear index: {hype_fear:+.2f}")
            
            topics = signals.get('topics', [])
            events = signals.get('events', [])
            response_parts.append(f"Topics: {', '.join(topics) if topics else 'None detected'}")
            response_parts.append(f"Events: {', '.join(events) if events else 'None detected'}")
            response_parts.append("")
            
            # Guidance
            response_parts.append("=== GUIDANCE ===")
            response_parts.append("(Educational, not financial advice)")
            
            if horizon_hours <= 24:
                timeframe_comment = "Short-term prediction; high uncertainty due to market noise."
            elif horizon_hours <= 168:  # 1 week
                timeframe_comment = "Medium-term outlook; technical factors dominate."
            else:
                timeframe_comment = "Long-term view; fundamentals and adoption trends matter most."
            
            response_parts.append(f"Timeframe fit: {timeframe_comment}")
            
            # Risk assessment
            vol_level = regime.get('vol', 'low')
            if vol_level == 'high':
                risk_note = "High volatility environment; expect large price swings and drawdown risk."
            elif vol_level == 'med':
                risk_note = "Moderate volatility; normal crypto market conditions."
            else:
                risk_note = "Low volatility period; range-bound movement likely."
            
            response_parts.append(f"Risk note: {risk_note}")
            response_parts.append("Playbook: Consider sizing, staged entries, and invalidation levels that match your risk tolerance. Do your own research.")
            response_parts.append("")
            
            # JSON section
            json_data = self.generate_json_data(prediction_data, signals, user_multiple)
            response_parts.append("=== JSON (for your app) ===")
            response_parts.append("```json")
            response_parts.append(json.dumps(json_data, indent=2))
            response_parts.append("```")
            
            return "\n".join(response_parts)
            
        except Exception as e:
            logger.error(f"Error generating structured response: {e}")
            return f"Error generating response: {str(e)}"
    
    def generate_json_data(self, prediction_data: Dict, signals: Dict, user_multiple: Optional[float] = None) -> Dict:
        """
        Generate JSON data structure
        """
        asset = prediction_data.get('asset', 'ETH')
        spot_price = float(prediction_data.get('spot', 0))
        horizon_hours = prediction_data.get('horizon_hours', 24)
        
        # Log returns
        p10_logret = prediction_data.get('p10_logret', -0.1)
        p50_logret = prediction_data.get('p50_logret', 0.0)
        p90_logret = prediction_data.get('p90_logret', 0.1)
        
        # Prices
        p10_price = self.calculate_target_price(spot_price, p10_logret)
        p50_price = self.calculate_target_price(spot_price, p50_logret)
        p90_price = self.calculate_target_price(spot_price, p90_logret)
        
        # Confidence interval (80% band)
        ci80_low = p10_price + (p50_price - p10_price) * 0.1  # Approximate 80% CI
        ci80_high = p90_price - (p90_price - p50_price) * 0.1
        
        # Expected multiple
        expected_multiple_p50 = math.exp(p50_logret)
        
        # User target data
        user_data = {}
        if user_multiple:
            user_x_calc = self.calculate_user_x_probability(spot_price, user_multiple, p10_logret, p50_logret, p90_logret)
            user_data = {
                'user_target_multiple': user_multiple,
                'user_target_price': user_x_calc['required_price'],
                'prob_reaching_user_x': user_x_calc['probability']
            }
        
        # Regime
        regime = prediction_data.get('regime', {'trend': 'range', 'vol': 'low'})
        
        json_data = {
            'asset': asset,
            'as_of_utc': prediction_data.get('as_of_utc', timezone.now().strftime('%Y-%m-%d %H:%M UTC')),
            'spot': spot_price,
            'horizon_hours': horizon_hours,
            'prediction_up_pct': prediction_data.get('prediction_up_pct', 50),
            'p10_logret': p10_logret,
            'p50_logret': p50_logret,
            'p90_logret': p90_logret,
            'price_target_p50': p50_price,
            'ci80_low': ci80_low,
            'ci80_high': ci80_high,
            'expected_multiple_p50': expected_multiple_p50,
            'regime': {
                'trend': regime.get('trend', 'range'),
                'vol': regime.get('vol', 'low')
            },
            'signals': {
                'stance_net': signals.get('stance_net', 0),
                'msg_count': signals.get('msg_count', 0),
                'quality': signals.get('quality', 0),
                'hype_fear': signals.get('hype_fear', 0),
                'topics': signals.get('topics', []),
                'events': signals.get('events', []),
                'technicals': self.generate_technical_brief(signals)
            },
            'disclaimer': 'Informational only; not investment advice. Digital assets carry risk.'
        }
        
        # Add user target data if provided
        json_data.update(user_data)
        
        return json_data
    
    def generate_compact_response(self, prediction_data: Dict, signals: Dict, user_multiple: Optional[float] = None) -> str:
        """
        Generate compact response in the example format
        """
        try:
            asset = prediction_data.get('asset', 'ETH')
            horizon_hours = prediction_data.get('horizon_hours', 24)
            spot_price = float(prediction_data.get('spot', 0))
            
            # Convert horizon to days
            days = horizon_hours / 24
            horizon_str = f"{days:.0f}d" if days == int(days) else f"{days:.1f}d"
            
            # Base case calculation
            p50_logret = prediction_data.get('p50_logret', 0.0)
            p50_change = self.convert_logret_to_price_change(p50_logret)
            p50_price = self.calculate_target_price(spot_price, p50_logret)
            
            # Confidence band
            p10_price = self.calculate_target_price(spot_price, prediction_data.get('p10_logret', -0.1))
            p90_price = self.calculate_target_price(spot_price, prediction_data.get('p90_logret', 0.1))
            
            # Prediction percentage
            p_up = prediction_data.get('prediction_up_pct', 50)
            
            # Regime
            regime = prediction_data.get('regime', {'trend': 'range', 'vol': 'low'})
            
            # Signals
            stance_net = signals.get('stance_net', 0)
            msg_count = signals.get('msg_count', 0)
            quality = signals.get('quality', 0)
            
            # Build compact response
            response = f"{asset}, {horizon_str}: Base case {p50_change['pct_change']:+.1f}% (~{p50_change['multiple']:.2f}×) → ${p50_price:,.0f}. "
            response += f"80% band ${p10_price:,.0f}–${p90_price:,.0f}. Pred. up: {p_up:.0f}%. "
            
            # User X check
            if user_multiple:
                user_x_calc = self.calculate_user_x_probability(spot_price, user_multiple, 
                                                              prediction_data.get('p10_logret'), 
                                                              prediction_data.get('p50_logret'), 
                                                              prediction_data.get('p90_logret'))
                response += f"Can it {user_multiple:.0f}× in {horizon_str}? Needs ~${user_x_calc['required_price']:,.0f}. "
                response += f"Model: {user_x_calc['probability']}% ({user_x_calc['level']}). "
                response += f"{self.generate_reasonability_note(user_multiple, horizon_hours, user_x_calc['probability'])} "
            
            # Signals summary
            regime_desc = f"{regime.get('trend', 'range')}/{regime.get('vol', 'low')}-vol"
            technical_brief = self.generate_technical_brief(signals)
            sentiment_desc = "positive" if stance_net > 0.1 else "negative" if stance_net < -0.1 else "neutral"
            
            response += f"Signals: {regime_desc}; {technical_brief}; sentiment {sentiment_desc}"
            
            if msg_count > 0:
                quality_desc = "high" if quality > 0.7 else "low" if quality < 0.3 else "medium"
                response += f" but {quality_desc} message quality"
            
            response += ". Informational only; not investment advice."
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating compact response: {e}")
            return f"Error generating analysis: {str(e)}"


# Global instance
_response_generator = None

def get_response_generator():
    """Get global response generator instance"""
    global _response_generator
    if _response_generator is None:
        _response_generator = StructuredResponseGenerator()
    return _response_generator
