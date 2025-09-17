"""
Main Analysis Service for Trading Analysis
Integrates all components: features, ML models, sentiment, explanations
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import asyncio

from .feature_engineering import FeatureEngineer, MarketRegimeDetector
from .ml_models import TradingPredictor, WalkForwardValidator
from .sentiment_analysis import SentimentAnalyzer, SentimentAggregator
from crypto.services import CryptoDataService

logger = logging.getLogger(__name__)


class TradingAnalysisService:
    """Main service for comprehensive trading analysis"""
    
    def __init__(self):
        self.feature_engineer = FeatureEngineer()
        self.regime_detector = MarketRegimeDetector()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.sentiment_aggregator = SentimentAggregator()
        self.crypto_service = CryptoDataService()
        
        # ML models cache
        self.predictors = {}
        
        # Analysis cache
        self.analysis_cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    async def get_history_analysis(self, symbol: str, days: int = 90) -> Dict[str, Any]:
        """
        /history BTC 90d → OHLCV, returns, volatility, drawdowns, top stats
        """
        try:
            # Check cache
            cache_key = f"history_{symbol}_{days}"
            if self._is_cache_valid(cache_key):
                return self.analysis_cache[cache_key]
            
            # Get historical data
            historical_data = await self._get_historical_data(symbol, days)
            if not historical_data or 'error' in historical_data:
                return {'error': f'Could not fetch historical data for {symbol}'}
            
            # Convert to DataFrame - handle both CoinGecko and CCXT formats
            data = historical_data['data']
            source = historical_data.get('source', 'coingecko')
            
            if isinstance(data, dict) and 'timestamps' in data:
                # Check if we have full OHLCV data (from CCXT) or just close data (from CoinGecko)
                if 'opens' in data and 'highs' in data and 'lows' in data:
                    # Full OHLCV data from CCXT - use it directly
                    df = pd.DataFrame({
                        'timestamp': data['timestamps'],
                        'open': data['opens'],
                        'high': data['highs'],
                        'low': data['lows'],
                        'close': data['closes'],
                        'volume': data['volumes']
                    })
                    logger.info(f"Using full OHLCV data from {source} for {symbol}")
                else:
                    # CoinGecko format: only close prices and volumes
                    df = pd.DataFrame({
                        'timestamp': data['timestamps'],
                        'close': data['closes'],
                        'volume': data.get('volumes', [0] * len(data['closes'])),
                        'market_cap': data.get('market_caps', [0] * len(data['closes']))
                    })
                    # Add OHLC data (using close as approximation)
                    df['open'] = df['close'].shift(1).fillna(df['close'])
                    df['high'] = df['close'] * 1.001  # Add small variance for high
                    df['low'] = df['close'] * 0.999   # Add small variance for low
                    logger.info(f"Using approximated OHLC data from {source} for {symbol}")
            else:
                # Standard OHLCV format (list of lists)
                df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            if len(df) == 0:
                return {'error': 'No historical data available'}
            
            # Calculate features
            features = self.feature_engineer.calculate_all_features(df)
            
            # Calculate market metrics
            metrics = self._calculate_market_metrics(df, days)
            
            # Detect market regime
            regime = self.regime_detector.detect_regime(features)
            
            # Get sentiment data
            sentiment = self.sentiment_analyzer.get_combined_sentiment(symbol, hours=24)
            
            # Compile results
            result = {
                'symbol': symbol.upper(),
                'analysis_period_days': days,
                'data_points': len(df),
                'ohlcv_summary': {
                    'current_price': float(df['close'].iloc[-1]),
                    'price_change_1d': float(features.get('return_1d', 0)),
                    'price_change_7d': float(features.get('return_7d', 0)),
                    'price_change_30d': float(features.get('return_30d', 0)),
                    'high_24h': float(df['high'].iloc[-1]),
                    'low_24h': float(df['low'].iloc[-1]),
                    'volume_24h': float(df['volume'].iloc[-1]),
                },
                'returns': {
                    'return_1d': float(features.get('return_1d', 0)),
                    'return_7d': float(features.get('return_7d', 0)),
                    'return_30d': float(features.get('return_30d', 0)),
                    'return_90d': float(metrics.get('return_90d', 0)),
                },
                'volatility': {
                    'volatility_7d': float(features.get('volatility_7d', 0)),
                    'volatility_30d': float(features.get('volatility_30d', 0)),
                    'volatility_90d': float(features.get('volatility_90d', 0)),
                    'atr_14': float(features.get('atr_14', 0)),
                },
                'risk_metrics': {
                    'max_drawdown_30d': float(features.get('max_drawdown_30d', 0)),
                    'max_drawdown_90d': float(features.get('max_drawdown_90d', 0)),
                    'sharpe_ratio_30d': float(metrics.get('sharpe_ratio_30d', 0)),
                    'sharpe_ratio_90d': float(metrics.get('sharpe_ratio_90d', 0)),
                },
                'technical_indicators': {
                    'rsi_14': float(features.get('rsi_14', 50)),
                    'macd_signal': float(features.get('macd_signal', 0)),
                    'sma_20': float(features.get('sma_20', 0)),
                    'sma_100': float(features.get('sma_100', 0)),
                    'sma_200': float(features.get('sma_200', 0)),
                },
                'market_regime': regime,
                'sentiment': sentiment,
                'top_stats': self._calculate_top_stats(df, features, metrics),
                'timestamp': datetime.now().isoformat()
            }
            
            # Cache result
            self._cache_result(cache_key, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in history analysis for {symbol}: {e}")
            return {'error': f'Analysis failed: {str(e)}'}
    
    async def get_potential_analysis(self, symbol: str, days: int = 30) -> Dict[str, Any]:
        """
        /potential BTC 30d → "Expected return + confidence bands," probability of ≥+10%, ≥+50%, and tail-risk (≤-20%)
        """
        try:
            # Check cache
            cache_key = f"potential_{symbol}_{days}"
            if self._is_cache_valid(cache_key):
                return self.analysis_cache[cache_key]
            
            # Get historical data for training
            historical_data = await self._get_historical_data(symbol, max(days * 3, 180))  # Need more data for training
            if not historical_data or 'error' in historical_data:
                return {'error': f'Could not fetch historical data for {symbol}'}
            
            # Convert to DataFrame - handle CoinGecko format
            data = historical_data['data']
            if isinstance(data, dict) and 'timestamps' in data:
                # CoinGecko format: separate arrays for timestamps, closes, volumes, etc.
                df = pd.DataFrame({
                    'timestamp': data['timestamps'],
                    'close': data['closes'],
                    'volume': data.get('volumes', [0] * len(data['closes'])),
                    'market_cap': data.get('market_caps', [0] * len(data['closes']))
                })
                # Add OHLC data (using close as approximation for open, high, low)
                df['open'] = df['close'].shift(1).fillna(df['close'])
                df['high'] = df['close']  # Simplified - would need actual high data
                df['low'] = df['close']   # Simplified - would need actual low data
            else:
                # Standard OHLCV format
                df = pd.DataFrame(data)
            
            if len(df) < 50:  # Reduced minimum requirement
                return {'error': 'Insufficient historical data for prediction'}
            
            # Get or train predictor
            predictor = await self._get_predictor(symbol, df)
            if not predictor or not predictor.is_trained:
                return {'error': 'Could not train prediction model'}
            
            # Get current features
            current_features = self.feature_engineer.calculate_all_features(df)
            
            # Make prediction
            prediction = predictor.predict(current_features, days)
            if 'error' in prediction:
                return {'error': f'Prediction failed: {prediction["error"]}'}
            
            # Get sentiment for context
            sentiment = self.sentiment_analyzer.get_combined_sentiment(symbol, hours=24)
            
            # Compile results
            result = {
                'symbol': symbol.upper(),
                'target_horizon_days': days,
                'prediction_date': datetime.now().isoformat(),
                'target_date': (datetime.now() + timedelta(days=days)).isoformat(),
                'expected_return': {
                    'log_return': float(prediction['expected_return']),
                    'multiple': float(prediction['expected_multiple']),
                    'percentage': float((prediction['expected_multiple'] - 1) * 100),
                },
                'confidence_bands': {
                    'lower': float(prediction['confidence_lower']),
                    'upper': float(prediction['confidence_upper']),
                    'level': float(prediction['confidence_level']),
                },
                'quantiles': {
                    'p10': float(prediction['quantile_10']),
                    'p50': float(prediction['quantile_50']),
                    'p90': float(prediction['quantile_90']),
                },
                'hit_probabilities': {
                    'prob_up_10_percent': float(prediction['prob_up_10_percent']),
                    'prob_up_50_percent': float(prediction['prob_up_50_percent']),
                    'prob_down_20_percent': float(prediction['prob_down_20_percent']),
                },
                'risk_assessment': {
                    'tail_risk': float(prediction['prob_down_20_percent']),
                    'upside_potential': float(prediction['prob_up_50_percent']),
                    'risk_reward_ratio': self._calculate_risk_reward_ratio(prediction),
                },
                'model_info': {
                    'model_type': prediction.get('model_type', 'unknown'),
                    'prediction_timestamp': prediction.get('prediction_timestamp'),
                },
                'sentiment_context': sentiment,
                'timestamp': datetime.now().isoformat()
            }
            
            # Cache result
            self._cache_result(cache_key, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in potential analysis for {symbol}: {e}")
            return {'error': f'Potential analysis failed: {str(e)}'}
    
    async def get_explanation_analysis(self, symbol: str, days: int = 30) -> Dict[str, Any]:
        """
        /explain BTC 30d → Short, plain-English drivers: trend, momentum, funding, sentiment, on-chain (if available)
        """
        try:
            # Check cache
            cache_key = f"explain_{symbol}_{days}"
            if self._is_cache_valid(cache_key):
                return self.analysis_cache[cache_key]
            
            # Get historical data
            historical_data = await self._get_historical_data(symbol, days)
            if not historical_data or 'error' in historical_data:
                return {'error': f'Could not fetch historical data for {symbol}'}
            
            # Convert to DataFrame - handle both CoinGecko and CCXT formats
            data = historical_data['data']
            source = historical_data.get('source', 'coingecko')
            
            if isinstance(data, dict) and 'timestamps' in data:
                # Check if we have full OHLCV data (from CCXT) or just close data (from CoinGecko)
                if 'opens' in data and 'highs' in data and 'lows' in data:
                    # Full OHLCV data from CCXT - use it directly
                    df = pd.DataFrame({
                        'timestamp': data['timestamps'],
                        'open': data['opens'],
                        'high': data['highs'],
                        'low': data['lows'],
                        'close': data['closes'],
                        'volume': data['volumes']
                    })
                    logger.info(f"Using full OHLCV data from {source} for {symbol}")
                else:
                    # CoinGecko format: only close prices and volumes
                    df = pd.DataFrame({
                        'timestamp': data['timestamps'],
                        'close': data['closes'],
                        'volume': data.get('volumes', [0] * len(data['closes'])),
                        'market_cap': data.get('market_caps', [0] * len(data['closes']))
                    })
                    # Add OHLC data (using close as approximation)
                    df['open'] = df['close'].shift(1).fillna(df['close'])
                    df['high'] = df['close'] * 1.001  # Add small variance for high
                    df['low'] = df['close'] * 0.999   # Add small variance for low
                    logger.info(f"Using approximated OHLC data from {source} for {symbol}")
            else:
                # Standard OHLCV format (list of lists)
                df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            if len(df) == 0:
                return {'error': 'No historical data available'}
            
            # Calculate features
            features = self.feature_engineer.calculate_all_features(df)
            
            # Detect market regime
            regime = self.regime_detector.detect_regime(features)
            
            # Get sentiment data
            sentiment = self.sentiment_analyzer.get_combined_sentiment(symbol, hours=24)
            
            # Generate explanations
            explanations = self._generate_explanations(symbol, features, regime, sentiment, days)
            
            # Compile results
            result = {
                'symbol': symbol.upper(),
                'analysis_period_days': days,
                'summary': explanations['summary'],
                'key_factors': explanations['key_factors'],
                'risk_factors': explanations['risk_factors'],
                'drivers': {
                    'trend': explanations['trend_drivers'],
                    'momentum': explanations['momentum_drivers'],
                    'funding': explanations['funding_drivers'],
                    'sentiment': explanations['sentiment_drivers'],
                    'onchain': explanations['onchain_drivers'],
                },
                'market_regime': regime,
                'confidence_score': explanations['confidence_score'],
                'data_quality': explanations['data_quality'],
                'timestamp': datetime.now().isoformat()
            }
            
            # Cache result
            self._cache_result(cache_key, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in explanation analysis for {symbol}: {e}")
            return {'error': f'Explanation analysis failed: {str(e)}'}
    
    async def _get_historical_data(self, symbol: str, days: int) -> Dict[str, Any]:
        """Get historical data from crypto service"""
        try:
            # Use the existing crypto service to get historical data
            historical_data = await self.crypto_service.get_historical_data(symbol, limit=days)
            return historical_data
        except Exception as e:
            logger.error(f"Error getting historical data for {symbol}: {e}")
            return {'error': str(e)}
    
    async def _get_predictor(self, symbol: str, df: pd.DataFrame) -> Optional[TradingPredictor]:
        """Get or train a predictor for the symbol"""
        try:
            # Check if we have a cached predictor
            if symbol in self.predictors:
                return self.predictors[symbol]
            
            # Create new predictor
            predictor = TradingPredictor(model_type='xgboost')
            
            # Prepare features and targets
            features_df, targets = predictor.prepare_features(df, target_horizon=30)
            
            if len(features_df) == 0:
                return None
            
            # Train model
            performance = predictor.train_model(features_df, targets)
            if 'error' in performance:
                return None
            
            # Cache predictor
            self.predictors[symbol] = predictor
            
            return predictor
            
        except Exception as e:
            logger.error(f"Error getting predictor for {symbol}: {e}")
            return None
    
    def _calculate_market_metrics(self, df: pd.DataFrame, days: int) -> Dict[str, float]:
        """Calculate additional market metrics"""
        try:
            metrics = {}
            
            # Calculate returns
            if len(df) >= 90:
                metrics['return_90d'] = (df['close'].iloc[-1] / df['close'].iloc[-90] - 1)
            
            # Calculate Sharpe ratios (simplified)
            returns = df['close'].pct_change().dropna()
            if len(returns) >= 30:
                metrics['sharpe_ratio_30d'] = returns.tail(30).mean() / returns.tail(30).std() * np.sqrt(365)
            if len(returns) >= 90:
                metrics['sharpe_ratio_90d'] = returns.tail(90).mean() / returns.tail(90).std() * np.sqrt(365)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating market metrics: {e}")
            return {}
    
    def _calculate_top_stats(self, df: pd.DataFrame, features: Dict[str, float], metrics: Dict[str, float]) -> Dict[str, Any]:
        """Calculate top statistics"""
        try:
            stats = {
                'best_day': float(df['close'].pct_change().max()) if len(df) > 1 else 0,
                'worst_day': float(df['close'].pct_change().min()) if len(df) > 1 else 0,
                'avg_daily_return': float(df['close'].pct_change().mean()) if len(df) > 1 else 0,
                'volatility_rank': 'high' if features.get('volatility_30d', 0) > 0.6 else 'medium' if features.get('volatility_30d', 0) > 0.3 else 'low',
                'trend_strength': abs(features.get('sma20_vs_sma100', 0)),
                'momentum_score': features.get('rsi_14', 50),
            }
            return stats
        except Exception as e:
            logger.error(f"Error calculating top stats: {e}")
            return {}
    
    def _calculate_risk_reward_ratio(self, prediction: Dict[str, Any]) -> float:
        """Calculate risk-reward ratio"""
        try:
            upside = prediction.get('prob_up_50_percent', 0.5)
            downside = prediction.get('prob_down_20_percent', 0.5)
            
            if downside > 0:
                return upside / downside
            else:
                return upside * 2  # If no downside risk, reward is doubled
        except:
            return 1.0
    
    def _generate_explanations(self, symbol: str, features: Dict[str, float], 
                             regime: Dict[str, Any], sentiment: Dict[str, Any], days: int) -> Dict[str, Any]:
        """Generate plain-English explanations"""
        try:
            explanations = {
                'summary': '',
                'key_factors': [],
                'risk_factors': [],
                'trend_drivers': {},
                'momentum_drivers': {},
                'funding_drivers': {},
                'sentiment_drivers': {},
                'onchain_drivers': {},
                'confidence_score': 0.0,
                'data_quality': 'medium'
            }
            
            # Trend analysis
            trend_strength = abs(features.get('sma20_vs_sma100', 0))
            if trend_strength > 0.05:  # 5% difference
                if features.get('sma20_vs_sma100', 0) > 0:
                    explanations['trend_drivers'] = {
                        'direction': 'bullish',
                        'strength': 'strong' if trend_strength > 0.1 else 'moderate',
                        'description': f'{symbol} is in a strong uptrend with price {trend_strength*100:.1f}% above the 100-day average'
                    }
                else:
                    explanations['trend_drivers'] = {
                        'direction': 'bearish',
                        'strength': 'strong' if trend_strength > 0.1 else 'moderate',
                        'description': f'{symbol} is in a downtrend with price {trend_strength*100:.1f}% below the 100-day average'
                    }
            else:
                explanations['trend_drivers'] = {
                    'direction': 'sideways',
                    'strength': 'weak',
                    'description': f'{symbol} is trading sideways with no clear trend direction'
                }
            
            # Momentum analysis
            rsi = features.get('rsi_14', 50)
            if rsi > 70:
                explanations['momentum_drivers'] = {
                    'condition': 'overbought',
                    'description': f'{symbol} is overbought (RSI: {rsi:.1f}), suggesting potential for a pullback'
                }
            elif rsi < 30:
                explanations['momentum_drivers'] = {
                    'condition': 'oversold',
                    'description': f'{symbol} is oversold (RSI: {rsi:.1f}), suggesting potential for a bounce'
                }
            else:
                explanations['momentum_drivers'] = {
                    'condition': 'neutral',
                    'description': f'{symbol} momentum is neutral (RSI: {rsi:.1f})'
                }
            
            # Sentiment analysis
            sentiment_score = sentiment.get('overall_sentiment', 0)
            if sentiment_score > 0.2:
                explanations['sentiment_drivers'] = {
                    'mood': 'bullish',
                    'description': f'Market sentiment is positive for {symbol}, with {sentiment.get("mention_count", 0)} mentions'
                }
            elif sentiment_score < -0.2:
                explanations['sentiment_drivers'] = {
                    'mood': 'bearish',
                    'description': f'Market sentiment is negative for {symbol}, with {sentiment.get("mention_count", 0)} mentions'
                }
            else:
                explanations['sentiment_drivers'] = {
                    'mood': 'neutral',
                    'description': f'Market sentiment is neutral for {symbol}'
                }
            
            # Funding analysis (mock - would integrate with derivatives data)
            explanations['funding_drivers'] = {
                'funding_rate': 'neutral',
                'description': 'Funding rates are within normal ranges (derivatives data not available)'
            }
            
            # On-chain analysis (mock - would integrate with on-chain data)
            explanations['onchain_drivers'] = {
                'network_activity': 'normal',
                'description': 'On-chain metrics show normal network activity (on-chain data not available)'
            }
            
            # Generate summary
            trend_desc = explanations['trend_drivers']['description']
            momentum_desc = explanations['momentum_drivers']['description']
            sentiment_desc = explanations['sentiment_drivers']['description']
            
            explanations['summary'] = f"{symbol} Analysis: {trend_desc}. {momentum_desc}. {sentiment_desc}."
            
            # Key factors
            explanations['key_factors'] = [
                f"Trend: {explanations['trend_drivers']['direction']}",
                f"Momentum: {explanations['momentum_drivers']['condition']}",
                f"Sentiment: {explanations['sentiment_drivers']['mood']}"
            ]
            
            # Risk factors
            risk_factors = []
            if rsi > 70:
                risk_factors.append("Overbought conditions may lead to correction")
            if rsi < 30:
                risk_factors.append("Oversold conditions may indicate further weakness")
            if features.get('volatility_30d', 0) > 0.8:
                risk_factors.append("High volatility increases risk")
            
            explanations['risk_factors'] = risk_factors if risk_factors else ["Standard market risks apply"]
            
            # Confidence score
            explanations['confidence_score'] = 0.7  # Base confidence
            if regime.get('confidence', 0) > 0.8:
                explanations['confidence_score'] += 0.1
            if sentiment.get('confidence', 0) > 0.7:
                explanations['confidence_score'] += 0.1
            
            explanations['confidence_score'] = min(1.0, explanations['confidence_score'])
            
            return explanations
            
        except Exception as e:
            logger.error(f"Error generating explanations: {e}")
            return {
                'summary': f'Analysis for {symbol} is currently unavailable',
                'key_factors': ['Data processing error'],
                'risk_factors': ['Unable to assess risks'],
                'trend_drivers': {},
                'momentum_drivers': {},
                'funding_drivers': {},
                'sentiment_drivers': {},
                'onchain_drivers': {},
                'confidence_score': 0.0,
                'data_quality': 'low'
            }
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached result is still valid"""
        if cache_key not in self.analysis_cache:
            return False
        
        cached_time = self.analysis_cache[cache_key].get('_cached_at', 0)
        return (datetime.now().timestamp() - cached_time) < self.cache_ttl
    
    def _cache_result(self, cache_key: str, result: Dict[str, Any]):
        """Cache analysis result"""
        result['_cached_at'] = datetime.now().timestamp()
        self.analysis_cache[cache_key] = result
