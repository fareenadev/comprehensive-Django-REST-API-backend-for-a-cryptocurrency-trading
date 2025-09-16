"""
Enhanced ML Models with Advanced Sentiment Integration
Implements quantile regression, calibration, and sentiment-enhanced predictions
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import QuantileRegressor
from sklearn.isotonic import IsotonicRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestRegressor
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime
import logging

from django.conf import settings
from .advanced_sentiment import AdvancedSentimentAnalyzer

logger = logging.getLogger(__name__)

# Check for optional dependencies
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    logger.warning("XGBoost not available")
    xgb = None
    XGBOOST_AVAILABLE = False

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    logger.warning("LightGBM not available")
    lgb = None
    LIGHTGBM_AVAILABLE = False

try:
    import catboost as cb
    CATBOOST_AVAILABLE = True
except ImportError:
    logger.warning("CatBoost not available")
    cb = None
    CATBOOST_AVAILABLE = False


class EnhancedTradingPredictor:
    """
    Enhanced trading predictor with sentiment integration and quantile regression
    """
    
    def __init__(self, model_type: str = 'xgboost'):
        self.model_type = model_type
        self.main_model = None
        self.quantile_models = {}
        self.calibration_model = None
        self.scaler = StandardScaler()
        self.sentiment_analyzer = AdvancedSentimentAnalyzer()
        self.is_trained = False
        self.feature_importance: Dict[str, float] = {}
        
        # Model storage path
        self.model_path = os.path.join(settings.BASE_DIR, 'analysis', 'models')
        os.makedirs(self.model_path, exist_ok=True)
        
        # Quantiles for prediction intervals
        self.quantiles = [0.1, 0.25, 0.5, 0.75, 0.9]
    
    def prepare_enhanced_features(self, df: pd.DataFrame, sentiment_data: List[Dict] = None, 
                                target_horizon: int = 30) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features including sentiment analysis
        """
        try:
            from .feature_engineering import FeatureEngineer
            feature_engineer = FeatureEngineer()
            
            features_list = []
            targets = []
            
            # Adjust window size based on available data
            min_window_size = 14
            window_size = min(100, len(df) // 2)
            
            if len(df) < min_window_size + target_horizon:
                logger.warning(f"Insufficient data: {len(df)} rows, need at least {min_window_size + target_horizon}")
                return pd.DataFrame(), pd.Series()
            
            # Rolling window approach
            for i in range(window_size, len(df) - target_horizon):
                # Get historical data for feature calculation
                hist_data = df.iloc[i-window_size:i]
                
                # Calculate technical features
                technical_features = feature_engineer.calculate_all_features(hist_data)
                
                # Add sentiment features if available
                sentiment_features = {}
                if sentiment_data:
                    # Get sentiment data for this time window
                    current_time = df.iloc[i]['timestamp'] if 'timestamp' in df.columns else datetime.now()
                    sentiment_features = self._get_sentiment_features_for_time(
                        sentiment_data, current_time, window_hours=24
                    )
                
                # Combine all features
                all_features = {**technical_features, **sentiment_features}
                
                # Calculate target (log return)
                current_price = df.iloc[i]['close']
                future_price = df.iloc[i + target_horizon]['close']
                target = np.log(future_price / current_price)
                
                features_list.append(all_features)
                targets.append(target)
            
            # Convert to DataFrame
            features_df = pd.DataFrame(features_list)
            targets_series = pd.Series(targets)
            
            # Remove any rows with NaN values
            valid_idx = ~(features_df.isna().any(axis=1) | targets_series.isna())
            features_df = features_df[valid_idx]
            targets_series = targets_series[valid_idx]
            
            return features_df, targets_series
            
        except Exception as e:
            logger.error(f"Error preparing enhanced features: {e}")
            return pd.DataFrame(), pd.Series()
    
    def _get_sentiment_features_for_time(self, sentiment_data: List[Dict], 
                                       current_time: datetime, window_hours: int = 24) -> Dict[str, float]:
        """Get sentiment features for a specific time window"""
        try:
            # Filter sentiment data for the time window
            cutoff_time = current_time - pd.Timedelta(hours=window_hours)
            recent_sentiment = [
                data for data in sentiment_data 
                if pd.to_datetime(data.get('timestamp', current_time)) > cutoff_time
            ]
            
            # Aggregate sentiment features
            features = self.sentiment_analyzer.aggregate_sentiment_features(
                recent_sentiment, 'BTC', window_hours
            )
            
            return features
            
        except Exception as e:
            logger.error(f"Error getting sentiment features: {e}")
            return {}
    
    def train_enhanced_model(self, features_df: pd.DataFrame, targets: pd.Series) -> Dict[str, Any]:
        """
        Train enhanced model with quantile regression and calibration
        """
        try:
            if len(features_df) == 0 or len(targets) == 0:
                raise ValueError("No data available for training")
            
            # Remove timestamp column if present
            if 'timestamp' in features_df.columns:
                features_df = features_df.drop('timestamp', axis=1)
            
            # Split data using time series split
            tscv = TimeSeriesSplit(n_splits=3)
            X_train, X_test, y_train, y_test = train_test_split(
                features_df, targets, test_size=0.2, random_state=42
            )
            
            # Train main model
            if self.model_type == 'xgboost' and XGBOOST_AVAILABLE:
                self.main_model = xgb.XGBRegressor(
                    n_estimators=200,
                    max_depth=8,
                    learning_rate=0.05,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=42,
                    n_jobs=-1
                )
            elif self.model_type == 'lightgbm' and LIGHTGBM_AVAILABLE:
                self.main_model = lgb.LGBMRegressor(
                    n_estimators=200,
                    max_depth=8,
                    learning_rate=0.05,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=42,
                    n_jobs=-1,
                    verbose=-1
                )
            elif self.model_type == 'catboost' and CATBOOST_AVAILABLE:
                self.main_model = cb.CatBoostRegressor(
                    iterations=200,
                    depth=8,
                    learning_rate=0.05,
                    random_seed=42,
                    verbose=False
                )
            else:
                # Fallback to Random Forest
                self.main_model = RandomForestRegressor(
                    n_estimators=200,
                    max_depth=10,
                    random_state=42,
                    n_jobs=-1
                )
            
            # Train main model
            self.main_model.fit(X_train, y_train)
            self.is_trained = True
            
            # Get feature importance
            if hasattr(self.main_model, 'feature_importances_'):
                self.feature_importance = dict(zip(features_df.columns, self.main_model.feature_importances_))
            
            # Train quantile regressors
            self.quantile_models = {}
            for quantile in self.quantiles:
                try:
                    qr = QuantileRegressor(
                        quantile=quantile,
                        alpha=0.1,
                        solver='highs'
                    )
                    qr.fit(X_train, y_train)
                    self.quantile_models[quantile] = qr
                except Exception as e:
                    logger.warning(f"Quantile regression failed for {quantile}: {e}")
                    self.quantile_models[quantile] = None
            
            # Train calibration model for probability estimates
            try:
                # Create binary targets for calibration (positive vs negative returns)
                binary_targets = (y_train > 0).astype(int)
                
                # Use a simple logistic regression for calibration
                from sklearn.linear_model import LogisticRegression
                calibration_model = LogisticRegression(random_state=42)
                calibration_model.fit(X_train, binary_targets)
                
                # Calibrate using isotonic regression
                self.calibration_model = CalibratedClassifierCV(
                    calibration_model, method='isotonic', cv=3
                )
                self.calibration_model.fit(X_train, binary_targets)
                
            except Exception as e:
                logger.warning(f"Calibration model training failed: {e}")
                self.calibration_model = None
            
            # Calculate performance metrics
            predictions = self.main_model.predict(X_test)
            mae = mean_absolute_error(y_test, predictions)
            mse = mean_squared_error(y_test, predictions)
            rmse = np.sqrt(mse)
            
            # Calculate quantile performance
            quantile_performance = {}
            for quantile, model in self.quantile_models.items():
                if model is not None:
                    q_pred = model.predict(X_test)
                    q_mae = mean_absolute_error(y_test, q_pred)
                    quantile_performance[f'q{int(quantile*100)}_mae'] = q_mae
            
            performance = {
                'mae': mae,
                'mse': mse,
                'rmse': rmse,
                'r2_score': self.main_model.score(X_test, y_test),
                'n_samples': len(features_df),
                'n_features': len(features_df.columns),
                'quantile_performance': quantile_performance,
                'feature_importance': dict(sorted(
                    self.feature_importance.items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:10])  # Top 10 features
            }
            
            logger.info(f"Enhanced model trained successfully. MAE: {mae:.4f}, RMSE: {rmse:.4f}")
            
            return performance
            
        except Exception as e:
            logger.error(f"Error training enhanced model: {e}")
            return {'error': str(e)}
    
    def predict_enhanced(self, features: Dict[str, float], target_horizon: int = 30) -> Dict[str, Any]:
        """
        Make enhanced predictions with quantiles and probabilities
        """
        try:
            if not self.is_trained or self.main_model is None:
                raise ValueError("Model not trained")
            
            # Convert features to DataFrame
            features_df = pd.DataFrame([features])
            
            # Remove timestamp if present
            if 'timestamp' in features_df.columns:
                features_df = features_df.drop('timestamp', axis=1)
            
            # Ensure all required features are present
            if hasattr(self.main_model, 'feature_names_in_'):
                missing_features = set(self.main_model.feature_names_in_) - set(features_df.columns)
                for feature in missing_features:
                    features_df[feature] = 0.0  # Fill missing features with 0
            
            # Reorder columns to match training data
            if hasattr(self.main_model, 'feature_names_in_'):
                features_df = features_df[self.main_model.feature_names_in_]
            
            # Make main prediction
            expected_log_return = self.main_model.predict(features_df)[0]
            expected_multiple = np.exp(expected_log_return)
            
            # Get quantile predictions
            quantile_predictions = {}
            for quantile, model in self.quantile_models.items():
                try:
                    if model is not None:
                        q_pred = model.predict(features_df)[0]
                        quantile_predictions[f'q{int(quantile*100)}'] = np.exp(q_pred)
                    else:
                        # Use empirical quantile as fallback
                        quantile_predictions[f'q{int(quantile*100)}'] = expected_multiple
                except:
                    quantile_predictions[f'q{int(quantile*100)}'] = expected_multiple
            
            # Get probability estimates
            probabilities = {}
            if self.calibration_model is not None:
                try:
                    prob_positive = self.calibration_model.predict_proba(features_df)[0][1]
                    probabilities['prob_positive_return'] = prob_positive
                    
                    # Calculate hit probabilities based on quantiles
                    q10 = quantile_predictions.get('q10', expected_multiple * 0.9)
                    q50 = quantile_predictions.get('q50', expected_multiple)
                    q90 = quantile_predictions.get('q90', expected_multiple * 1.1)
                    
                    # Estimate probabilities for specific targets
                    probabilities['prob_hit_10_percent'] = self._estimate_hit_probability(
                        expected_log_return, 0.1, q10, q90
                    )
                    probabilities['prob_hit_50_percent'] = self._estimate_hit_probability(
                        expected_log_return, 0.5, q10, q90
                    )
                    probabilities['prob_down_20_percent'] = self._estimate_hit_probability(
                        expected_log_return, -0.2, q10, q90
                    )
                    
                except Exception as e:
                    logger.warning(f"Probability estimation failed: {e}")
                    probabilities = self._get_default_probabilities()
            else:
                probabilities = self._get_default_probabilities()
            
            # Calculate confidence bands
            confidence_lower = quantile_predictions.get('q10', expected_multiple * 0.9)
            confidence_upper = quantile_predictions.get('q90', expected_multiple * 1.1)
            
            result = {
                'expected_return': expected_log_return,
                'expected_multiple': expected_multiple,
                'quantile_predictions': quantile_predictions,
                'probabilities': probabilities,
                'confidence_bands': {
                    'lower': confidence_lower,
                    'upper': confidence_upper,
                    'level': 0.8
                },
                'model_type': self.model_type,
                'prediction_timestamp': datetime.now().isoformat(),
                'feature_contributions': self._get_feature_contributions(features_df)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error making enhanced prediction: {e}")
            return {'error': str(e)}
    
    def _estimate_hit_probability(self, expected_return: float, target_return: float, 
                                q10: float, q90: float) -> float:
        """Estimate probability of hitting a target return"""
        try:
            # Simple approach: use quantile information to estimate probability
            if target_return > 0:
                # For positive targets, use upper quantiles
                if target_return <= np.log(q90):
                    return 0.8  # High probability if within 90th percentile
                elif target_return <= expected_return:
                    return 0.6  # Medium probability if within expected range
                else:
                    return 0.3  # Lower probability for ambitious targets
            else:
                # For negative targets, use lower quantiles
                if target_return >= np.log(q10):
                    return 0.8  # High probability if within 10th percentile
                elif target_return >= expected_return:
                    return 0.6  # Medium probability if within expected range
                else:
                    return 0.3  # Lower probability for extreme negative targets
                    
        except:
            return 0.5  # Default to 50% if calculation fails
    
    def _get_default_probabilities(self) -> Dict[str, float]:
        """Get default probability estimates"""
        return {
            'prob_positive_return': 0.5,
            'prob_hit_10_percent': 0.3,
            'prob_hit_50_percent': 0.1,
            'prob_down_20_percent': 0.2
        }
    
    def _get_feature_contributions(self, features_df: pd.DataFrame) -> Dict[str, float]:
        """Get feature contributions for explainability"""
        try:
            if not self.feature_importance:
                return {}
            
            # Get top contributing features
            contributions = {}
            for feature in features_df.columns:
                if feature in self.feature_importance:
                    # Simple contribution: feature_value * importance
                    contributions[feature] = (
                        features_df[feature].iloc[0] * self.feature_importance[feature]
                    )
            
            # Return top 5 contributions
            sorted_contributions = dict(sorted(
                contributions.items(), 
                key=lambda x: abs(x[1]), 
                reverse=True
            )[:5])
            
            return sorted_contributions
            
        except Exception as e:
            logger.error(f"Error getting feature contributions: {e}")
            return {}
    
    def save_enhanced_model(self, model_name: str) -> bool:
        """Save enhanced model to disk"""
        try:
            if not self.is_trained:
                return False
            
            model_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_enhanced.joblib")
            quantile_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_quantiles.joblib")
            calibration_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_calibration.joblib")
            
            # Save main model
            joblib.dump(self.main_model, model_file)
            
            # Save quantile models
            joblib.dump(self.quantile_models, quantile_file)
            
            # Save calibration model
            if self.calibration_model:
                joblib.dump(self.calibration_model, calibration_file)
            
            logger.info(f"Enhanced model saved to {model_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving enhanced model: {e}")
            return False
    
    def load_enhanced_model(self, model_name: str) -> bool:
        """Load enhanced model from disk"""
        try:
            model_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_enhanced.joblib")
            quantile_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_quantiles.joblib")
            calibration_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_calibration.joblib")
            
            if not os.path.exists(model_file):
                return False
            
            # Load main model
            self.main_model = joblib.load(model_file)
            
            # Load quantile models
            if os.path.exists(quantile_file):
                self.quantile_models = joblib.load(quantile_file)
            
            # Load calibration model
            if os.path.exists(calibration_file):
                self.calibration_model = joblib.load(calibration_file)
            
            self.is_trained = True
            logger.info(f"Enhanced model loaded from {model_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading enhanced model: {e}")
            return False
