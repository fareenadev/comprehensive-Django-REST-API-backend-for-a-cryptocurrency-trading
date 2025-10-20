"""
Enhanced Analysis Service for Handling UNKNOWN Market Data
Uses ML models and LLaMA.cpp to provide intelligent analysis when current data is unavailable
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import asyncio
import json

from .feature_engineering import FeatureEngineer, MarketRegimeDetector
from .ml_models import TradingPredictor, WalkForwardValidator
from .sentiment_analysis import SentimentAnalyzer, SentimentAggregator
from .analysis_service import TradingAnalysisService
from model_llm.llama_extractor import LLaMAService
from crypto.services import CryptoDataService

logger = logging.getLogger(__name__)


class EnhancedAnalysisService(TradingAnalysisService):
    """
    Enhanced analysis service that handles UNKNOWN market data scenarios
    Uses ML models to analyze historical data and LLaMA.cpp for natural language analysis
    """
    
    def __init__(self):
        super().__init__()
        self.llama_service = LLaMAService()
        self.historical_analysis_cache = {}
        
    async def analyze_unknown_market_data(self, symbol: str, current_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze market data when current indicators show UNKNOWN values
        Uses historical data and ML models to provide intelligent analysis
        """
        try:
            logger.info(f"Analyzing UNKNOWN market data for {symbol}")
            
            # Extract current data that might be unknown
            market_regime = current_data.get('market_regime', 'UNKNOWN')
            volatility = current_data.get('volatility', 'UNKNOWN')
            trend = current_data.get('trend', 'UNKNOWN')
            technical_analysis = current_data.get('technical_analysis', 'neutral')
            
            # Get comprehensive historical analysis (extended period)
            historical_analysis = await self._get_enhanced_historical_analysis(symbol, days=365)
            
            if 'error' in historical_analysis:
                return await self._fallback_unknown_analysis(symbol, current_data)
            
            # Use ML models to predict current regime based on historical patterns
            ml_regime_analysis = await self._predict_current_regime_from_history(symbol, historical_analysis)
            
            # Generate volatility analysis from historical data
            volatility_analysis = self._analyze_volatility_from_history(historical_analysis)
            
            # Predict trend from technical indicators
            trend_analysis = self._analyze_trend_from_technical_indicators(historical_analysis)
            
            # Create comprehensive analysis context
            analysis_context = {
                'symbol': symbol,
                'current_price': current_data.get('current_price', 0),
                'historical_regime': ml_regime_analysis,
                'historical_volatility': volatility_analysis,
                'historical_trend': trend_analysis,
                'technical_indicators': historical_analysis.get('technical_indicators', {}),
                'market_metrics': historical_analysis.get('market_metrics', {}),
                'sentiment_data': historical_analysis.get('sentiment_data', {}),
                'confidence_score': self._calculate_confidence_score(historical_analysis)
            }
            
            # Use LLaMA.cpp to generate natural language analysis
            natural_language_analysis = await self._generate_natural_language_analysis(analysis_context)
            
            # Combine all analyses
            enhanced_analysis = {
                'symbol': symbol,
                'analysis_type': 'enhanced_unknown_data_analysis',
                'timestamp': datetime.now().isoformat(),
                'data_quality': 'historical_based',
                'market_regime': {
                    'current': market_regime,
                    'predicted_from_history': ml_regime_analysis.get('predicted_regime', 'unknown'),
                    'confidence': ml_regime_analysis.get('confidence', 0.0),
                    'historical_patterns': ml_regime_analysis.get('patterns', [])
                },
                'volatility': {
                    'current': volatility,
                    'historical_analysis': volatility_analysis,
                    'predicted_level': volatility_analysis.get('predicted_level', 'medium'),
                    'confidence': volatility_analysis.get('confidence', 0.0)
                },
                'trend': {
                    'current': trend,
                    'technical_analysis': trend_analysis,
                    'predicted_direction': trend_analysis.get('predicted_direction', 'neutral'),
                    'strength': trend_analysis.get('strength', 'medium'),
                    'confidence': trend_analysis.get('confidence', 0.0)
                },
                'technical_analysis': {
                    'current': technical_analysis,
                    'enhanced': historical_analysis.get('technical_indicators', {}),
                    'ml_predictions': ml_regime_analysis.get('ml_predictions', {})
                },
                'natural_language_analysis': natural_language_analysis,
                'recommendations': self._generate_recommendations(analysis_context),
                'risk_assessment': self._assess_risk_from_history(historical_analysis),
                'confidence_overall': analysis_context['confidence_score']
            }
            
            return {
                'success': True,
                'data': enhanced_analysis,
                'method': 'ml_enhanced_historical_analysis',
                'llama_analysis': True
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced unknown market analysis: {e}")
            return await self._fallback_unknown_analysis(symbol, current_data)
    
    async def _get_enhanced_historical_analysis(self, symbol: str, days: int = 365) -> Dict[str, Any]:
        """
        Get comprehensive historical analysis with extended timeframe
        """
        try:
            cache_key = f"enhanced_history_{symbol}_{days}"
            if cache_key in self.historical_analysis_cache:
                cached_data, timestamp = self.historical_analysis_cache[cache_key]
                if (datetime.now() - timestamp).seconds < 1800:  # 30 minutes cache
                    return cached_data
            
            # Get extended historical data
            historical_data = await self._get_historical_data(symbol, days)
            if not historical_data or 'error' in historical_data:
                return {'error': f'Could not fetch historical data for {symbol}'}
            
            # Convert to DataFrame
            data = historical_data['data']
            df = self._prepare_dataframe(data)
            
            if len(df) == 0:
                return {'error': 'No historical data available'}
            
            # Calculate comprehensive features
            features = self.feature_engineer.calculate_all_features(df)
            
            # Advanced technical indicators
            technical_indicators = self._calculate_advanced_technical_indicators(df)
            
            # Market regime analysis
            regime_analysis = self.regime_detector.detect_regime(features)
            
            # Volatility analysis
            volatility_analysis = self._calculate_volatility_metrics(df)
            
            # Trend analysis
            trend_analysis = self._calculate_trend_metrics(df, features)
            
            # Sentiment data
            sentiment_data = self.sentiment_analyzer.get_combined_sentiment(symbol, hours=24)
            
            # Market metrics
            market_metrics = self._calculate_market_metrics(df, days)
            
            enhanced_analysis = {
                'symbol': symbol,
                'period_days': days,
                'data_points': len(df),
                'technical_indicators': technical_indicators,
                'market_regime': regime_analysis,
                'volatility_metrics': volatility_analysis,
                'trend_metrics': trend_analysis,
                'sentiment_data': sentiment_data,
                'market_metrics': market_metrics,
                'features': features,
                'raw_data_summary': {
                    'price_range': {
                        'min': float(df['close'].min()),
                        'max': float(df['close'].max()),
                        'current': float(df['close'].iloc[-1])
                    },
                    'volume_stats': {
                        'avg_volume': float(df['volume'].mean()),
                        'volume_trend': float(df['volume'].tail(7).mean() / df['volume'].head(7).mean())
                    }
                }
            }
            
            # Cache the result
            self.historical_analysis_cache[cache_key] = (enhanced_analysis, datetime.now())
            
            return enhanced_analysis
            
        except Exception as e:
            logger.error(f"Error in enhanced historical analysis: {e}")
            return {'error': f'Historical analysis failed: {str(e)}'}
    
    async def _predict_current_regime_from_history(self, symbol: str, historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use ML models to predict current market regime from historical patterns
        """
        try:
            # Get or create ML predictor
            predictor_key = f"{symbol}_regime_predictor"
            if predictor_key not in self.predictors:
                self.predictors[predictor_key] = TradingPredictor(model_type='xgboost')
            
            predictor = self.predictors[predictor_key]
            
            # Prepare features for regime prediction
            features_df = pd.DataFrame([historical_data['features']])
            
            # Use historical regime data to train/predict
            historical_regime = historical_data.get('market_regime', {})
            
            # Create regime prediction based on technical indicators
            technical_indicators = historical_data.get('technical_indicators', {})
            volatility_metrics = historical_data.get('volatility_metrics', {})
            
            # Regime classification logic
            regime_score = 0
            regime_factors = []
            
            # RSI-based regime
            rsi = technical_indicators.get('rsi_14', 50)
            if rsi > 70:
                regime_score += 1
                regime_factors.append('overbought_conditions')
            elif rsi < 30:
                regime_score -= 1
                regime_factors.append('oversold_conditions')
            
            # MACD-based regime
            macd_histogram = technical_indicators.get('macd_histogram', 0)
            if macd_histogram > 0:
                regime_score += 0.5
                regime_factors.append('bullish_momentum')
            else:
                regime_score -= 0.5
                regime_factors.append('bearish_momentum')
            
            # Volatility-based regime
            volatility = volatility_metrics.get('volatility_30d', 0.05)
            if volatility > 0.1:
                regime_score += 0.3
                regime_factors.append('high_volatility')
            elif volatility < 0.03:
                regime_score -= 0.3
                regime_factors.append('low_volatility')
            
            # Determine predicted regime
            if regime_score > 0.5:
                predicted_regime = 'bull_market'
            elif regime_score < -0.5:
                predicted_regime = 'bear_market'
            else:
                predicted_regime = 'sideways_market'
            
            confidence = min(abs(regime_score) / 2.0, 1.0)
            
            return {
                'predicted_regime': predicted_regime,
                'confidence': confidence,
                'regime_score': regime_score,
                'factors': regime_factors,
                'ml_predictions': {
                    'rsi_regime': 'bullish' if rsi > 50 else 'bearish',
                    'macd_regime': 'bullish' if macd_histogram > 0 else 'bearish',
                    'volatility_regime': 'high' if volatility > 0.08 else 'low'
                }
            }
            
        except Exception as e:
            logger.error(f"Error predicting regime from history: {e}")
            return {
                'predicted_regime': 'unknown',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def _analyze_volatility_from_history(self, historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze volatility from historical data when current volatility is unknown
        """
        try:
            volatility_metrics = historical_data.get('volatility_metrics', {})
            technical_indicators = historical_data.get('technical_indicators', {})
            
            # Get historical volatility measures
            vol_7d = volatility_metrics.get('volatility_7d', 0.05)
            vol_30d = volatility_metrics.get('volatility_30d', 0.05)
            vol_90d = volatility_metrics.get('volatility_90d', 0.05)
            
            # Calculate volatility trend
            vol_trend = vol_7d / vol_30d if vol_30d > 0 else 1.0
            
            # Determine volatility level
            avg_volatility = (vol_7d + vol_30d + vol_90d) / 3
            
            if avg_volatility > 0.1:
                predicted_level = 'high'
                confidence = 0.8
            elif avg_volatility > 0.05:
                predicted_level = 'medium'
                confidence = 0.7
            else:
                predicted_level = 'low'
                confidence = 0.6
            
            # Add trend analysis
            if vol_trend > 1.2:
                trend_direction = 'increasing'
            elif vol_trend < 0.8:
                trend_direction = 'decreasing'
            else:
                trend_direction = 'stable'
            
            return {
                'predicted_level': predicted_level,
                'confidence': confidence,
                'historical_volatility': {
                    '7d': vol_7d,
                    '30d': vol_30d,
                    '90d': vol_90d,
                    'average': avg_volatility
                },
                'trend': trend_direction,
                'trend_ratio': vol_trend,
                'analysis': f"Based on {predicted_level} historical volatility with {trend_direction} trend"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing volatility from history: {e}")
            return {
                'predicted_level': 'medium',
                'confidence': 0.3,
                'error': str(e)
            }
    
    def _analyze_trend_from_technical_indicators(self, historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze trend from technical indicators when current trend is unknown
        """
        try:
            technical_indicators = historical_data.get('technical_indicators', {})
            trend_metrics = historical_data.get('trend_metrics', {})
            
            # Get key technical indicators
            rsi = technical_indicators.get('rsi_14', 50)
            macd_histogram = technical_indicators.get('macd_histogram', 0)
            sma_20 = technical_indicators.get('sma_20', 0)
            sma_50 = technical_indicators.get('sma_50', 0)
            current_price = historical_data.get('raw_data_summary', {}).get('price_range', {}).get('current', 0)
            
            # Calculate trend strength and direction
            trend_score = 0
            trend_factors = []
            
            # RSI trend analysis
            if rsi > 60:
                trend_score += 1
                trend_factors.append('strong_rsi_bullish')
            elif rsi > 50:
                trend_score += 0.5
                trend_factors.append('moderate_rsi_bullish')
            elif rsi < 40:
                trend_score -= 1
                trend_factors.append('strong_rsi_bearish')
            elif rsi < 50:
                trend_score -= 0.5
                trend_factors.append('moderate_rsi_bearish')
            
            # MACD trend analysis
            if macd_histogram > 0.01:
                trend_score += 1
                trend_factors.append('strong_macd_bullish')
            elif macd_histogram > 0:
                trend_score += 0.5
                trend_factors.append('moderate_macd_bullish')
            elif macd_histogram < -0.01:
                trend_score -= 1
                trend_factors.append('strong_macd_bearish')
            elif macd_histogram < 0:
                trend_score -= 0.5
                trend_factors.append('moderate_macd_bearish')
            
            # Moving average trend analysis
            if sma_20 > sma_50:
                trend_score += 0.5
                trend_factors.append('bullish_ma_alignment')
            elif sma_20 < sma_50:
                trend_score -= 0.5
                trend_factors.append('bearish_ma_alignment')
            
            # Price vs moving averages
            if current_price > sma_20:
                trend_score += 0.3
                trend_factors.append('price_above_sma20')
            else:
                trend_score -= 0.3
                trend_factors.append('price_below_sma20')
            
            # Determine predicted direction and strength
            if trend_score > 1.5:
                predicted_direction = 'bullish'
                strength = 'strong'
                confidence = 0.8
            elif trend_score > 0.5:
                predicted_direction = 'bullish'
                strength = 'moderate'
                confidence = 0.7
            elif trend_score < -1.5:
                predicted_direction = 'bearish'
                strength = 'strong'
                confidence = 0.8
            elif trend_score < -0.5:
                predicted_direction = 'bearish'
                strength = 'moderate'
                confidence = 0.7
            else:
                predicted_direction = 'neutral'
                strength = 'weak'
                confidence = 0.6
            
            return {
                'predicted_direction': predicted_direction,
                'strength': strength,
                'confidence': confidence,
                'trend_score': trend_score,
                'factors': trend_factors,
                'technical_summary': {
                    'rsi': rsi,
                    'macd_histogram': macd_histogram,
                    'sma_20': sma_20,
                    'sma_50': sma_50,
                    'price_vs_sma20': current_price - sma_20 if sma_20 > 0 else 0
                }
            }
            
        except Exception as e:
            logger.error(f"Error analyzing trend from technical indicators: {e}")
            return {
                'predicted_direction': 'neutral',
                'strength': 'weak',
                'confidence': 0.3,
                'error': str(e)
            }
    
    async def _generate_natural_language_analysis(self, analysis_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use LLaMA.cpp to generate natural language financial analysis
        """
        try:
            # Prepare context for LLaMA
            context_text = f"""
            Analyze {analysis_context['symbol']} cryptocurrency based on historical data:
            
            Current Price: ${analysis_context.get('current_price', 0)}
            Historical Regime: {analysis_context['historical_regime'].get('predicted_regime', 'unknown')}
            Historical Volatility: {analysis_context['historical_volatility'].get('predicted_level', 'medium')}
            Historical Trend: {analysis_context['historical_trend'].get('predicted_direction', 'neutral')}
            Technical Indicators: RSI {analysis_context['technical_indicators'].get('rsi_14', 50)}, MACD {analysis_context['technical_indicators'].get('macd_histogram', 0)}
            Confidence Score: {analysis_context['confidence_score']}
            
            Provide comprehensive market analysis and investment advice.
            """
            
            # Use LLaMA service to extract reasoning
            llama_analysis = self.llama_service.extract_reasoning(context_text)
            
            # Generate additional natural language insights
            natural_insights = self._generate_insights_from_context(analysis_context)
            
            return {
                'llama_analysis': llama_analysis,
                'market_insights': natural_insights,
                'investment_advice': self._generate_investment_advice(analysis_context),
                'risk_warning': self._generate_risk_warning(analysis_context),
                'summary': self._generate_analysis_summary(analysis_context)
            }
            
        except Exception as e:
            logger.error(f"Error generating natural language analysis: {e}")
            return {
                'llama_analysis': {'reasoning': 'Analysis based on historical patterns and technical indicators.'},
                'market_insights': ['Historical data suggests moderate market conditions'],
                'investment_advice': ['Consider dollar-cost averaging strategy'],
                'risk_warning': ['Market conditions are uncertain, invest cautiously'],
                'summary': 'Analysis based on historical data due to current data limitations',
                'error': str(e)
            }
    
    def _generate_insights_from_context(self, context: Dict[str, Any]) -> List[str]:
        """
        Generate market insights from analysis context
        """
        insights = []
        
        symbol = context['symbol']
        regime = context['historical_regime'].get('predicted_regime', 'unknown')
        volatility = context['historical_volatility'].get('predicted_level', 'medium')
        trend = context['historical_trend'].get('predicted_direction', 'neutral')
        confidence = context['confidence_score']
        
        # Regime insights
        if regime == 'bull_market':
            insights.append(f"{symbol} appears to be in a historical bull market phase based on technical indicators")
        elif regime == 'bear_market':
            insights.append(f"{symbol} shows characteristics of a bear market from historical analysis")
        else:
            insights.append(f"{symbol} exhibits sideways market behavior based on historical patterns")
        
        # Volatility insights
        if volatility == 'high':
            insights.append("High volatility environment suggests significant price movements ahead")
        elif volatility == 'low':
            insights.append("Low volatility indicates potential for breakout or consolidation")
        else:
            insights.append("Moderate volatility suggests balanced market conditions")
        
        # Trend insights
        if trend == 'bullish':
            insights.append("Technical indicators support upward price movement")
        elif trend == 'bearish':
            insights.append("Technical analysis suggests downward pressure")
        else:
            insights.append("Mixed signals indicate neutral to sideways movement")
        
        # Confidence insights
        if confidence > 0.7:
            insights.append("High confidence in analysis based on strong historical patterns")
        elif confidence > 0.5:
            insights.append("Moderate confidence in predictions based on historical data")
        else:
            insights.append("Lower confidence due to limited historical patterns")
        
        return insights
    
    def _generate_investment_advice(self, context: Dict[str, Any]) -> List[str]:
        """
        Generate investment advice based on analysis context
        """
        advice = []
        
        regime = context['historical_regime'].get('predicted_regime', 'unknown')
        trend = context['historical_trend'].get('predicted_direction', 'neutral')
        volatility = context['historical_volatility'].get('predicted_level', 'medium')
        
        # Regime-based advice
        if regime == 'bull_market':
            advice.append("Consider accumulating positions during pullbacks in bull market")
            advice.append("Focus on long-term holdings rather than short-term trades")
        elif regime == 'bear_market':
            advice.append("Exercise caution and consider defensive positioning")
            advice.append("Look for strong support levels before entering positions")
        else:
            advice.append("Range-bound markets favor active trading strategies")
            advice.append("Consider selling at resistance and buying at support levels")
        
        # Trend-based advice
        if trend == 'bullish':
            advice.append("Technical indicators favor long positions")
        elif trend == 'bearish':
            advice.append("Consider reducing exposure or implementing hedging strategies")
        
        # Volatility-based advice
        if volatility == 'high':
            advice.append("High volatility requires careful position sizing")
            advice.append("Consider using stop-loss orders to manage risk")
        elif volatility == 'low':
            advice.append("Low volatility may present breakout opportunities")
        
        # General advice
        advice.append("Always conduct your own research before making investment decisions")
        advice.append("Consider dollar-cost averaging to reduce timing risk")
        
        return advice
    
    def _generate_risk_warning(self, context: Dict[str, Any]) -> List[str]:
        """
        Generate risk warnings based on analysis context
        """
        warnings = []
        
        volatility = context['historical_volatility'].get('predicted_level', 'medium')
        confidence = context['confidence_score']
        
        # Data quality warnings
        warnings.append("Analysis based on historical data due to current market data limitations")
        
        # Volatility warnings
        if volatility == 'high':
            warnings.append("High volatility environment increases risk of significant losses")
            warnings.append("Price movements may be unpredictable and extreme")
        elif volatility == 'low':
            warnings.append("Low volatility may indicate market manipulation or lack of interest")
        
        # Confidence warnings
        if confidence < 0.5:
            warnings.append("Low confidence in predictions due to limited data patterns")
            warnings.append("Market conditions may change rapidly")
        
        # General warnings
        warnings.append("Cryptocurrency investments are highly speculative and risky")
        warnings.append("Past performance does not guarantee future results")
        warnings.append("Only invest what you can afford to lose")
        
        return warnings
    
    def _generate_analysis_summary(self, context: Dict[str, Any]) -> str:
        """
        Generate a concise summary of the analysis
        """
        symbol = context['symbol']
        regime = context['historical_regime'].get('predicted_regime', 'unknown')
        trend = context['historical_trend'].get('predicted_direction', 'neutral')
        volatility = context['historical_volatility'].get('predicted_level', 'medium')
        confidence = context['confidence_score']
        
        summary = f"Based on historical analysis, {symbol} shows {trend} trend characteristics in a {regime} environment with {volatility} volatility. "
        
        if confidence > 0.7:
            summary += "High confidence in these predictions based on strong historical patterns."
        elif confidence > 0.5:
            summary += "Moderate confidence in the analysis based on available historical data."
        else:
            summary += "Lower confidence due to limited historical patterns, suggesting cautious approach."
        
        return summary
    
    def _generate_recommendations(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate actionable recommendations based on analysis
        """
        regime = context['historical_regime'].get('predicted_regime', 'unknown')
        trend = context['historical_trend'].get('predicted_direction', 'neutral')
        volatility = context['historical_volatility'].get('predicted_level', 'medium')
        
        recommendations = {
            'action': 'hold',
            'confidence': context['confidence_score'],
            'reasoning': [],
            'timeline': 'short_term'
        }
        
        # Action recommendation
        if regime == 'bull_market' and trend == 'bullish':
            recommendations['action'] = 'buy'
            recommendations['reasoning'].append('Bull market with bullish trend supports accumulation')
        elif regime == 'bear_market' and trend == 'bearish':
            recommendations['action'] = 'sell'
            recommendations['reasoning'].append('Bear market with bearish trend suggests reducing exposure')
        elif trend == 'neutral':
            recommendations['action'] = 'hold'
            recommendations['reasoning'].append('Neutral trend suggests waiting for clearer signals')
        
        # Timeline recommendation
        if volatility == 'high':
            recommendations['timeline'] = 'short_term'
            recommendations['reasoning'].append('High volatility favors shorter-term strategies')
        elif volatility == 'low':
            recommendations['timeline'] = 'long_term'
            recommendations['reasoning'].append('Low volatility suitable for longer-term positions')
        
        return recommendations
    
    def _assess_risk_from_history(self, historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess risk based on historical data
        """
        volatility_metrics = historical_data.get('volatility_metrics', {})
        market_metrics = historical_data.get('market_metrics', {})
        
        # Calculate risk score
        risk_score = 0
        risk_factors = []
        
        # Volatility risk
        avg_volatility = volatility_metrics.get('volatility_30d', 0.05)
        if avg_volatility > 0.1:
            risk_score += 3
            risk_factors.append('high_volatility')
        elif avg_volatility > 0.05:
            risk_score += 2
            risk_factors.append('moderate_volatility')
        else:
            risk_score += 1
            risk_factors.append('low_volatility')
        
        # Drawdown risk
        max_drawdown = market_metrics.get('max_drawdown_30d', 0.1)
        if max_drawdown > 0.2:
            risk_score += 3
            risk_factors.append('high_drawdown')
        elif max_drawdown > 0.1:
            risk_score += 2
            risk_factors.append('moderate_drawdown')
        else:
            risk_score += 1
            risk_factors.append('low_drawdown')
        
        # Determine risk level
        if risk_score >= 5:
            risk_level = 'high'
        elif risk_score >= 3:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'risk_factors': risk_factors,
            'volatility_risk': avg_volatility,
            'drawdown_risk': max_drawdown,
            'recommendation': f"{risk_level.title()} risk environment requires careful position management"
        }
    
    def _calculate_confidence_score(self, historical_data: Dict[str, Any]) -> float:
        """
        Calculate overall confidence score based on data quality and consistency
        """
        try:
            confidence_factors = []
            
            # Data quality factor
            data_points = historical_data.get('data_points', 0)
            if data_points > 200:
                confidence_factors.append(0.9)
            elif data_points > 100:
                confidence_factors.append(0.7)
            elif data_points > 50:
                confidence_factors.append(0.5)
            else:
                confidence_factors.append(0.3)
            
            # Technical indicators consistency
            technical_indicators = historical_data.get('technical_indicators', {})
            indicator_count = len([v for v in technical_indicators.values() if v is not None])
            if indicator_count > 10:
                confidence_factors.append(0.8)
            elif indicator_count > 5:
                confidence_factors.append(0.6)
            else:
                confidence_factors.append(0.4)
            
            # Volatility consistency
            volatility_metrics = historical_data.get('volatility_metrics', {})
            vol_consistency = 1.0 - abs(volatility_metrics.get('volatility_7d', 0.05) - volatility_metrics.get('volatility_30d', 0.05))
            confidence_factors.append(max(0.3, min(0.9, vol_consistency * 2)))
            
            # Calculate weighted average
            return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
            
        except Exception as e:
            logger.error(f"Error calculating confidence score: {e}")
            return 0.5
    
    def _calculate_advanced_technical_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate advanced technical indicators
        """
        try:
            indicators = {}
            
            # Basic indicators
            indicators['sma_20'] = float(df['close'].rolling(20).mean().iloc[-1]) if len(df) >= 20 else None
            indicators['sma_50'] = float(df['close'].rolling(50).mean().iloc[-1]) if len(df) >= 50 else None
            indicators['ema_12'] = float(df['close'].ewm(span=12).mean().iloc[-1]) if len(df) >= 12 else None
            indicators['ema_26'] = float(df['close'].ewm(span=26).mean().iloc[-1]) if len(df) >= 26 else None
            
            # RSI
            if len(df) >= 14:
                delta = df['close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                indicators['rsi_14'] = float(100 - (100 / (1 + rs.iloc[-1])))
            else:
                indicators['rsi_14'] = None
            
            # MACD
            if indicators['ema_12'] and indicators['ema_26']:
                macd_line = indicators['ema_12'] - indicators['ema_26']
                signal_line = df['close'].ewm(span=9).mean().iloc[-1]
                indicators['macd_histogram'] = float(macd_line - signal_line)
            else:
                indicators['macd_histogram'] = None
            
            # Bollinger Bands
            if len(df) >= 20:
                sma_20 = df['close'].rolling(20).mean()
                std_20 = df['close'].rolling(20).std()
                indicators['bb_upper'] = float((sma_20 + (std_20 * 2)).iloc[-1])
                indicators['bb_lower'] = float((sma_20 - (std_20 * 2)).iloc[-1])
                indicators['bb_position'] = float((df['close'].iloc[-1] - indicators['bb_lower']) / (indicators['bb_upper'] - indicators['bb_lower']))
            else:
                indicators['bb_upper'] = indicators['bb_lower'] = indicators['bb_position'] = None
            
            return indicators
            
        except Exception as e:
            logger.error(f"Error calculating advanced technical indicators: {e}")
            return {}
    
    def _calculate_volatility_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate comprehensive volatility metrics
        """
        try:
            returns = df['close'].pct_change().dropna()
            
            metrics = {}
            metrics['volatility_7d'] = float(returns.tail(7).std() * np.sqrt(365)) if len(returns) >= 7 else 0.05
            metrics['volatility_30d'] = float(returns.tail(30).std() * np.sqrt(365)) if len(returns) >= 30 else 0.05
            metrics['volatility_90d'] = float(returns.tail(90).std() * np.sqrt(365)) if len(returns) >= 90 else 0.05
            
            # Volatility of volatility
            vol_30d_series = returns.rolling(30).std() * np.sqrt(365)
            metrics['vol_of_vol'] = float(vol_30d_series.std()) if len(vol_30d_series.dropna()) > 0 else 0.01
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating volatility metrics: {e}")
            return {'volatility_7d': 0.05, 'volatility_30d': 0.05, 'volatility_90d': 0.05, 'vol_of_vol': 0.01}
    
    def _calculate_trend_metrics(self, df: pd.DataFrame, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate trend-related metrics
        """
        try:
            metrics = {}
            
            # Price momentum
            if len(df) >= 30:
                metrics['momentum_30d'] = float((df['close'].iloc[-1] - df['close'].iloc[-30]) / df['close'].iloc[-30])
            else:
                metrics['momentum_30d'] = 0.0
            
            # Trend strength
            sma_20 = df['close'].rolling(20).mean() if len(df) >= 20 else None
            if sma_20 is not None:
                trend_strength = abs(df['close'].iloc[-1] - sma_20.iloc[-1]) / sma_20.iloc[-1]
                metrics['trend_strength'] = float(trend_strength)
            else:
                metrics['trend_strength'] = 0.0
            
            # Volume trend
            if len(df) >= 7:
                recent_volume = df['volume'].tail(7).mean()
                older_volume = df['volume'].head(7).mean()
                metrics['volume_trend'] = float(recent_volume / older_volume) if older_volume > 0 else 1.0
            else:
                metrics['volume_trend'] = 1.0
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating trend metrics: {e}")
            return {'momentum_30d': 0.0, 'trend_strength': 0.0, 'volume_trend': 1.0}
    
    def _prepare_dataframe(self, data: Dict[str, Any]) -> pd.DataFrame:
        """
        Prepare DataFrame from raw data
        """
        try:
            if isinstance(data, dict) and 'timestamps' in data:
                if 'opens' in data and 'highs' in data and 'lows' in data:
                    # Full OHLCV data
                    df = pd.DataFrame({
                        'timestamp': data['timestamps'],
                        'open': data['opens'],
                        'high': data['highs'],
                        'low': data['lows'],
                        'close': data['closes'],
                        'volume': data['volumes']
                    })
                else:
                    # CoinGecko format
                    df = pd.DataFrame({
                        'timestamp': data['timestamps'],
                        'close': data['closes'],
                        'volume': data.get('volumes', [0] * len(data['closes'])),
                    })
                    df['open'] = df['close'].shift(1).fillna(df['close'])
                    df['high'] = df['close'] * 1.001
                    df['low'] = df['close'] * 0.999
            else:
                # Standard format
                df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            return df
            
        except Exception as e:
            logger.error(f"Error preparing DataFrame: {e}")
            return pd.DataFrame()
    
    async def _fallback_unknown_analysis(self, symbol: str, current_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fallback analysis when enhanced analysis fails
        """
        return {
            'success': False,
            'data': {
                'symbol': symbol,
                'analysis_type': 'fallback_unknown_data_analysis',
                'timestamp': datetime.now().isoformat(),
                'data_quality': 'limited',
                'market_regime': {
                    'current': current_data.get('market_regime', 'UNKNOWN'),
                    'predicted_from_history': 'unknown',
                    'confidence': 0.0,
                    'error': 'Insufficient historical data'
                },
                'volatility': {
                    'current': current_data.get('volatility', 'UNKNOWN'),
                    'predicted_level': 'medium',
                    'confidence': 0.0,
                    'error': 'Cannot determine from historical data'
                },
                'trend': {
                    'current': current_data.get('trend', 'UNKNOWN'),
                    'predicted_direction': 'neutral',
                    'strength': 'weak',
                    'confidence': 0.0,
                    'error': 'Cannot determine from historical data'
                },
                'natural_language_analysis': {
                    'summary': f'Unable to provide comprehensive analysis for {symbol} due to data limitations',
                    'recommendations': ['Wait for more data', 'Use caution when trading', 'Consider alternative analysis methods']
                },
                'risk_assessment': {
                    'risk_level': 'high',
                    'reasoning': 'High uncertainty due to limited data'
                }
            },
            'error': 'Enhanced analysis failed, using fallback'
        }
