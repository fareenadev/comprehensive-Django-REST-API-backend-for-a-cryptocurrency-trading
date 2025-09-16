"""
Feature Engineering Module for Trading Analysis
Implements momentum, volatility, trend, and liquidity indicators
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Feature engineering for trading analysis"""
    
    def __init__(self):
        self.feature_cache = {}
    
    def calculate_momentum_features(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate momentum indicators"""
        features = {}
        
        try:
            # Returns
            features['return_1d'] = df['close'].pct_change().iloc[-1] if len(df) > 1 else 0
            features['return_7d'] = (df['close'].iloc[-1] / df['close'].iloc[-8] - 1) if len(df) >= 8 else 0
            features['return_30d'] = (df['close'].iloc[-1] / df['close'].iloc[-31] - 1) if len(df) >= 31 else 0
            
            # RSI (14-period)
            features['rsi_14'] = self._calculate_rsi(df['close'], 14)
            
            # MACD
            macd_line, signal_line, histogram = self._calculate_macd(df['close'])
            features['macd_signal'] = macd_line - signal_line if macd_line and signal_line else 0
            features['macd_histogram'] = histogram if histogram else 0
            features['macd_line'] = macd_line if macd_line else 0
            
        except Exception as e:
            logger.error(f"Error calculating momentum features: {e}")
            # Set default values
            for key in ['return_1d', 'return_7d', 'return_30d', 'rsi_14', 'macd_signal', 'macd_histogram', 'macd_line']:
                features[key] = 0.0
        
        return features
    
    def calculate_volatility_features(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate volatility and risk indicators"""
        features = {}
        
        try:
            # Calculate returns
            returns = df['close'].pct_change().dropna()
            
            # Realized volatility
            features['volatility_7d'] = returns.tail(7).std() * np.sqrt(365) if len(returns) >= 7 else 0
            features['volatility_30d'] = returns.tail(30).std() * np.sqrt(365) if len(returns) >= 30 else 0
            features['volatility_90d'] = returns.tail(90).std() * np.sqrt(365) if len(returns) >= 90 else 0
            
            # Maximum drawdown
            features['max_drawdown_30d'] = self._calculate_max_drawdown(df['close'].tail(30))
            features['max_drawdown_90d'] = self._calculate_max_drawdown(df['close'].tail(90))
            
            # ATR (Average True Range)
            features['atr_14'] = self._calculate_atr(df, 14)
            
            # Bollinger Bands
            bb_upper, bb_middle, bb_lower = self._calculate_bollinger_bands(df['close'], 20, 2)
            features['bollinger_upper'] = bb_upper
            features['bollinger_middle'] = bb_middle
            features['bollinger_lower'] = bb_lower
            
        except Exception as e:
            logger.error(f"Error calculating volatility features: {e}")
            # Set default values
            for key in ['volatility_7d', 'volatility_30d', 'volatility_90d', 'max_drawdown_30d', 
                       'max_drawdown_90d', 'atr_14', 'bollinger_upper', 'bollinger_middle', 'bollinger_lower']:
                features[key] = 0.0
        
        return features
    
    def calculate_trend_features(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate trend indicators"""
        features = {}
        
        try:
            # Simple Moving Averages
            features['sma_20'] = df['close'].tail(20).mean() if len(df) >= 20 else df['close'].iloc[-1]
            features['sma_100'] = df['close'].tail(100).mean() if len(df) >= 100 else df['close'].iloc[-1]
            features['sma_200'] = df['close'].tail(200).mean() if len(df) >= 200 else df['close'].iloc[-1]
            
            # Exponential Moving Averages
            features['ema_12'] = self._calculate_ema(df['close'], 12)
            features['ema_26'] = self._calculate_ema(df['close'], 26)
            
            # Trend regime indicators
            current_price = df['close'].iloc[-1]
            features['price_vs_sma20'] = (current_price / features['sma_20'] - 1) if features['sma_20'] > 0 else 0
            features['price_vs_sma100'] = (current_price / features['sma_100'] - 1) if features['sma_100'] > 0 else 0
            features['price_vs_sma200'] = (current_price / features['sma_200'] - 1) if features['sma_200'] > 0 else 0
            features['sma20_vs_sma100'] = (features['sma_20'] / features['sma_100'] - 1) if features['sma_100'] > 0 else 0
            
        except Exception as e:
            logger.error(f"Error calculating trend features: {e}")
            # Set default values
            for key in ['sma_20', 'sma_100', 'sma_200', 'ema_12', 'ema_26', 
                       'price_vs_sma20', 'price_vs_sma100', 'price_vs_sma200', 'sma20_vs_sma100']:
                features[key] = 0.0
        
        return features
    
    def calculate_liquidity_features(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate liquidity indicators"""
        features = {}
        
        try:
            # Volume metrics
            features['volume_24h'] = df['volume'].iloc[-1] if len(df) > 0 else 0
            features['avg_volume_7d'] = df['volume'].tail(7).mean() if len(df) >= 7 else 0
            features['avg_volume_30d'] = df['volume'].tail(30).mean() if len(df) >= 30 else 0
            
            # Volume trend
            features['volume_trend'] = (features['avg_volume_7d'] / features['avg_volume_30d'] - 1) if features['avg_volume_30d'] > 0 else 0
            
            # Volume ratios
            features['volume_ratio'] = (features['volume_24h'] / features['avg_volume_7d'] - 1) if features['avg_volume_7d'] > 0 else 0
            
            # Volume SMA
            features['volume_sma_20'] = df['volume'].tail(20).mean() if len(df) >= 20 else 0
            
        except Exception as e:
            logger.error(f"Error calculating liquidity features: {e}")
            # Set default values
            for key in ['volume_24h', 'avg_volume_7d', 'avg_volume_30d', 'volume_trend', 'volume_ratio', 'volume_sma_20']:
                features[key] = 0.0
        
        return features
    
    def calculate_all_features(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate all features for a given dataset"""
        features = {}
        
        # Calculate all feature categories
        features.update(self.calculate_momentum_features(df))
        features.update(self.calculate_volatility_features(df))
        features.update(self.calculate_trend_features(df))
        features.update(self.calculate_liquidity_features(df))
        
        # Add timestamp
        features['timestamp'] = datetime.now().isoformat()
        
        return features
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI (Relative Strength Index)"""
        try:
            if len(prices) < period + 1:
                return 50.0  # Neutral RSI
            
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            return float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else 50.0
        except:
            return 50.0
    
    def _calculate_macd(self, prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[float, float, float]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        try:
            if len(prices) < slow:
                return 0.0, 0.0, 0.0
            
            ema_fast = self._calculate_ema(prices, fast)
            ema_slow = self._calculate_ema(prices, slow)
            
            macd_line = ema_fast - ema_slow
            
            # Calculate signal line (EMA of MACD)
            macd_series = pd.Series([macd_line] * len(prices))
            signal_line = self._calculate_ema(macd_series, signal)
            
            histogram = macd_line - signal_line
            
            return macd_line, signal_line, histogram
        except:
            return 0.0, 0.0, 0.0
    
    def _calculate_ema(self, prices: pd.Series, period: int) -> float:
        """Calculate Exponential Moving Average"""
        try:
            if len(prices) < period:
                return float(prices.iloc[-1])
            
            ema = prices.ewm(span=period).mean()
            return float(ema.iloc[-1])
        except:
            return float(prices.iloc[-1]) if len(prices) > 0 else 0.0
    
    def _calculate_max_drawdown(self, prices: pd.Series) -> float:
        """Calculate maximum drawdown"""
        try:
            if len(prices) < 2:
                return 0.0
            
            peak = prices.expanding().max()
            drawdown = (prices - peak) / peak
            max_drawdown = drawdown.min()
            
            return float(max_drawdown) if not pd.isna(max_drawdown) else 0.0
        except:
            return 0.0
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range"""
        try:
            if len(df) < period + 1:
                return 0.0
            
            high = df['high']
            low = df['low']
            close = df['close']
            
            tr1 = high - low
            tr2 = abs(high - close.shift(1))
            tr3 = abs(low - close.shift(1))
            
            true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr = true_range.rolling(window=period).mean()
            
            return float(atr.iloc[-1]) if not pd.isna(atr.iloc[-1]) else 0.0
        except:
            return 0.0
    
    def _calculate_bollinger_bands(self, prices: pd.Series, period: int = 20, std_dev: float = 2) -> Tuple[float, float, float]:
        """Calculate Bollinger Bands"""
        try:
            if len(prices) < period:
                current_price = float(prices.iloc[-1])
                return current_price, current_price, current_price
            
            sma = prices.rolling(window=period).mean()
            std = prices.rolling(window=period).std()
            
            upper_band = sma + (std * std_dev)
            lower_band = sma - (std * std_dev)
            
            return (
                float(upper_band.iloc[-1]) if not pd.isna(upper_band.iloc[-1]) else float(prices.iloc[-1]),
                float(sma.iloc[-1]) if not pd.isna(sma.iloc[-1]) else float(prices.iloc[-1]),
                float(lower_band.iloc[-1]) if not pd.isna(lower_band.iloc[-1]) else float(prices.iloc[-1])
            )
        except:
            current_price = float(prices.iloc[-1]) if len(prices) > 0 else 0.0
            return current_price, current_price, current_price


class MarketRegimeDetector:
    """Detect market regimes (trending, ranging, volatile)"""
    
    @staticmethod
    def detect_regime(features: Dict[str, float]) -> Dict[str, any]:
        """Detect current market regime based on features"""
        regime = {
            'regime': 'unknown',
            'confidence': 0.0,
            'indicators': {}
        }
        
        try:
            # Trend regime
            if features.get('sma20_vs_sma100', 0) > 0.02:  # 2% above
                regime['indicators']['trend'] = 'bullish'
            elif features.get('sma20_vs_sma100', 0) < -0.02:  # 2% below
                regime['indicators']['trend'] = 'bearish'
            else:
                regime['indicators']['trend'] = 'sideways'
            
            # Volatility regime
            vol_30d = features.get('volatility_30d', 0)
            if vol_30d > 0.8:  # 80% annualized volatility
                regime['indicators']['volatility'] = 'high'
            elif vol_30d < 0.3:  # 30% annualized volatility
                regime['indicators']['volatility'] = 'low'
            else:
                regime['indicators']['volatility'] = 'medium'
            
            # Momentum regime
            rsi = features.get('rsi_14', 50)
            if rsi > 70:
                regime['indicators']['momentum'] = 'overbought'
            elif rsi < 30:
                regime['indicators']['momentum'] = 'oversold'
            else:
                regime['indicators']['momentum'] = 'neutral'
            
            # Overall regime classification
            if regime['indicators']['trend'] == 'bullish' and regime['indicators']['volatility'] == 'low':
                regime['regime'] = 'bull_trend'
                regime['confidence'] = 0.8
            elif regime['indicators']['trend'] == 'bearish' and regime['indicators']['volatility'] == 'low':
                regime['regime'] = 'bear_trend'
                regime['confidence'] = 0.8
            elif regime['indicators']['volatility'] == 'high':
                regime['regime'] = 'volatile'
                regime['confidence'] = 0.7
            else:
                regime['regime'] = 'ranging'
                regime['confidence'] = 0.6
                
        except Exception as e:
            logger.error(f"Error detecting market regime: {e}")
            regime['regime'] = 'unknown'
            regime['confidence'] = 0.0
        
        return regime
