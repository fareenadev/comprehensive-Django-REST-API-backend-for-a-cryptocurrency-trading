"""
ML Models for Trading Analysis
Implements XGBoost, LightGBM, and quantile regression for predictions
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import joblib
import os
from django.conf import settings

logger = logging.getLogger(__name__)

# Try to import ML libraries
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    logger.warning("XGBoost not available")

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    logger.warning("LightGBM not available")

try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import QuantileRegressor
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.metrics import mean_absolute_error, mean_squared_error
    from sklearn.model_selection import TimeSeriesSplit
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("Scikit-learn not available")


class TradingPredictor:
    """Main class for trading predictions"""
    
    def __init__(self, model_type: str = 'xgboost'):
        self.model_type = model_type
        self.model = None
        self.quantile_models = {}
        self.feature_importance = {}
        self.is_trained = False
        
        # Model storage path
        self.model_path = os.path.join(settings.BASE_DIR, 'analysis', 'models')
        os.makedirs(self.model_path, exist_ok=True)
    
    def prepare_features(self, df: pd.DataFrame, target_horizon: int = 30) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare features and targets for training"""
        try:
            # Calculate features
            from .feature_engineering import FeatureEngineer
            feature_engineer = FeatureEngineer()
            
            features_list = []
            targets = []
            
            # Adjust window size based on available data
            min_window_size = 14  # Minimum for RSI calculation
            window_size = min(100, len(df) // 2)  # Use half the data or 100, whichever is smaller
            
            if len(df) < min_window_size + target_horizon:
                logger.warning(f"Insufficient data: {len(df)} rows, need at least {min_window_size + target_horizon}")
                return pd.DataFrame(), pd.Series()
            
            # Rolling window approach
            for i in range(window_size, len(df) - target_horizon):
                # Get historical data for feature calculation
                hist_data = df.iloc[i-window_size:i]
                
                # Calculate features
                features = feature_engineer.calculate_all_features(hist_data)
                
                # Calculate target (log return)
                current_price = df.iloc[i]['close']
                future_price = df.iloc[i + target_horizon]['close']
                target = np.log(future_price / current_price)
                
                features_list.append(features)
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
            logger.error(f"Error preparing features: {e}")
            return pd.DataFrame(), pd.Series()
    
    def train_model(self, features_df: pd.DataFrame, targets: pd.Series, 
                   quantiles: List[float] = [0.1, 0.5, 0.9]) -> Dict[str, Any]:
        """Train the prediction model and quantile regressors"""
        try:
            if len(features_df) == 0 or len(targets) == 0:
                raise ValueError("No data available for training")
            
            # Remove timestamp column if present
            if 'timestamp' in features_df.columns:
                features_df = features_df.drop('timestamp', axis=1)
            
            # Train main model
            if self.model_type == 'xgboost' and XGBOOST_AVAILABLE:
                self.model = xgb.XGBRegressor(
                    n_estimators=100,
                    max_depth=6,
                    learning_rate=0.1,
                    random_state=42,
                    n_jobs=-1
                )
            elif self.model_type == 'lightgbm' and LIGHTGBM_AVAILABLE:
                self.model = lgb.LGBMRegressor(
                    n_estimators=100,
                    max_depth=6,
                    learning_rate=0.1,
                    random_state=42,
                    n_jobs=-1,
                    verbose=-1
                )
            else:
                # Fallback to Random Forest
                self.model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    n_jobs=-1
                )
            
            # Train main model
            self.model.fit(features_df, targets)
            self.is_trained = True
            
            # Get feature importance
            if hasattr(self.model, 'feature_importances_'):
                self.feature_importance = dict(zip(features_df.columns, self.model.feature_importances_))
            
            # Train quantile regressors
            self.quantile_models = {}
            for quantile in quantiles:
                if SKLEARN_AVAILABLE:
                    try:
                        qr = QuantileRegressor(quantile=quantile, alpha=0.1, solver='highs')  # Add regularization and better solver
                        qr.fit(features_df, targets)
                        self.quantile_models[quantile] = qr
                    except Exception as e:
                        logger.warning(f"Quantile regression failed for {quantile}: {e}")
                        # Use simple quantile as fallback
                        self.quantile_models[quantile] = None
            
            # Calculate performance metrics
            predictions = self.model.predict(features_df)
            mae = mean_absolute_error(targets, predictions)
            mse = mean_squared_error(targets, predictions)
            rmse = np.sqrt(mse)
            
            performance = {
                'mae': mae,
                'mse': mse,
                'rmse': rmse,
                'r2_score': self.model.score(features_df, targets),
                'n_samples': len(features_df),
                'n_features': len(features_df.columns)
            }
            
            logger.info(f"Model trained successfully. MAE: {mae:.4f}, RMSE: {rmse:.4f}")
            
            return performance
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            return {'error': str(e)}
    
    def predict(self, features: Dict[str, float], target_horizon: int = 30) -> Dict[str, Any]:
        """Make predictions for given features"""
        try:
            if not self.is_trained or self.model is None:
                raise ValueError("Model not trained")
            
            # Convert features to DataFrame
            features_df = pd.DataFrame([features])
            
            # Remove timestamp if present
            if 'timestamp' in features_df.columns:
                features_df = features_df.drop('timestamp', axis=1)
            
            # Ensure all required features are present
            if hasattr(self.model, 'feature_names_in_'):
                missing_features = set(self.model.feature_names_in_) - set(features_df.columns)
                for feature in missing_features:
                    features_df[feature] = 0.0  # Fill missing features with 0
            
            # Reorder columns to match training data
            if hasattr(self.model, 'feature_names_in_'):
                features_df = features_df[self.model.feature_names_in_]
            
            # Make prediction
            expected_log_return = self.model.predict(features_df)[0]
            expected_multiple = np.exp(expected_log_return)
            
            # Get quantile predictions
            quantile_predictions = {}
            for quantile, model in self.quantile_models.items():
                try:
                    if model is not None:
                        q_pred = model.predict(features_df)[0]
                        quantile_predictions[f'quantile_{int(quantile*100)}'] = np.exp(q_pred)
                    else:
                        # Use empirical quantile as fallback
                        quantile_predictions[f'quantile_{int(quantile*100)}'] = expected_multiple
                except:
                    quantile_predictions[f'quantile_{int(quantile*100)}'] = expected_multiple
            
            # Calculate hit probabilities (simplified approach)
            # These would be more accurate with a proper probabilistic model
            prob_up_10 = self._estimate_probability(expected_log_return, 0.1, 'up')
            prob_up_50 = self._estimate_probability(expected_log_return, 0.5, 'up')
            prob_down_20 = self._estimate_probability(expected_log_return, -0.2, 'down')
            
            # Confidence bands (using quantiles)
            confidence_lower = quantile_predictions.get('quantile_10', expected_multiple * 0.9)
            confidence_upper = quantile_predictions.get('quantile_90', expected_multiple * 1.1)
            
            result = {
                'expected_return': expected_log_return,
                'expected_multiple': expected_multiple,
                'quantile_10': quantile_predictions.get('quantile_10', expected_multiple * 0.9),
                'quantile_50': quantile_predictions.get('quantile_50', expected_multiple),
                'quantile_90': quantile_predictions.get('quantile_90', expected_multiple * 1.1),
                'prob_up_10_percent': prob_up_10,
                'prob_up_50_percent': prob_up_50,
                'prob_down_20_percent': prob_down_20,
                'confidence_lower': confidence_lower,
                'confidence_upper': confidence_upper,
                'confidence_level': 0.8,
                'model_type': self.model_type,
                'prediction_timestamp': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return {'error': str(e)}
    
    def _estimate_probability(self, expected_return: float, threshold: float, direction: str) -> float:
        """Estimate probability of hitting a threshold (simplified)"""
        try:
            # This is a simplified approach - in practice, you'd use a proper probabilistic model
            if direction == 'up':
                # Higher expected return = higher probability of hitting positive threshold
                prob = min(0.9, max(0.1, 0.5 + (expected_return - threshold) * 2))
            else:  # down
                # Lower expected return = higher probability of hitting negative threshold
                prob = min(0.9, max(0.1, 0.5 + (threshold - expected_return) * 2))
            
            return prob
        except:
            return 0.5  # Default to 50% if calculation fails
    
    def save_model(self, model_name: str) -> bool:
        """Save trained model to disk"""
        try:
            if not self.is_trained:
                return False
            
            model_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}.joblib")
            quantile_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_quantiles.joblib")
            
            # Save main model
            joblib.dump(self.model, model_file)
            
            # Save quantile models
            joblib.dump(self.quantile_models, quantile_file)
            
            logger.info(f"Model saved to {model_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            return False
    
    def load_model(self, model_name: str) -> bool:
        """Load trained model from disk"""
        try:
            model_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}.joblib")
            quantile_file = os.path.join(self.model_path, f"{model_name}_{self.model_type}_quantiles.joblib")
            
            if not os.path.exists(model_file):
                return False
            
            # Load main model
            self.model = joblib.load(model_file)
            
            # Load quantile models
            if os.path.exists(quantile_file):
                self.quantile_models = joblib.load(quantile_file)
            
            self.is_trained = True
            logger.info(f"Model loaded from {model_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False


class WalkForwardValidator:
    """Walk-forward validation for model evaluation"""
    
    def __init__(self, n_splits: int = 5):
        self.n_splits = n_splits
    
    def validate(self, features_df: pd.DataFrame, targets: pd.Series, 
                model_type: str = 'xgboost') -> Dict[str, Any]:
        """Perform walk-forward validation"""
        try:
            if len(features_df) == 10:  # Need at least 10 samples
                return {'error': 'Insufficient data for validation'}
            
            # Use TimeSeriesSplit for proper time series validation
            tscv = TimeSeriesSplit(n_splits=self.n_splits)
            
            results = {
                'mae_scores': [],
                'rmse_scores': [],
                'r2_scores': [],
                'calibration_scores': [],
                'sharpe_ratios': []
            }
            
            for train_idx, test_idx in tscv.split(features_df):
                # Split data
                X_train, X_test = features_df.iloc[train_idx], features_df.iloc[test_idx]
                y_train, y_test = targets.iloc[train_idx], targets.iloc[test_idx]
                
                # Train model
                predictor = TradingPredictor(model_type)
                predictor.train_model(X_train, y_train)
                
                # Make predictions
                predictions = []
                for _, row in X_test.iterrows():
                    pred_result = predictor.predict(row.to_dict())
                    if 'error' not in pred_result:
                        predictions.append(pred_result['expected_return'])
                    else:
                        predictions.append(0.0)
                
                predictions = np.array(predictions)
                
                # Calculate metrics
                mae = mean_absolute_error(y_test, predictions)
                rmse = np.sqrt(mean_squared_error(y_test, predictions))
                r2 = predictor.model.score(X_test, y_test) if hasattr(predictor.model, 'score') else 0.0
                
                results['mae_scores'].append(mae)
                results['rmse_scores'].append(rmse)
                results['r2_scores'].append(r2)
                
                # Calculate calibration (simplified)
                calibration_score = self._calculate_calibration(y_test, predictions)
                results['calibration_scores'].append(calibration_score)
                
                # Calculate Sharpe ratio (simplified)
                sharpe = self._calculate_sharpe_ratio(y_test, predictions)
                results['sharpe_ratios'].append(sharpe)
            
            # Aggregate results
            final_results = {
                'mean_mae': np.mean(results['mae_scores']),
                'std_mae': np.std(results['mae_scores']),
                'mean_rmse': np.mean(results['rmse_scores']),
                'std_rmse': np.std(results['rmse_scores']),
                'mean_r2': np.mean(results['r2_scores']),
                'std_r2': np.std(results['r2_scores']),
                'mean_calibration': np.mean(results['calibration_scores']),
                'mean_sharpe': np.mean(results['sharpe_ratios']),
                'n_splits': self.n_splits,
                'total_samples': len(features_df)
            }
            
            return final_results
            
        except Exception as e:
            logger.error(f"Error in walk-forward validation: {e}")
            return {'error': str(e)}
    
    def _calculate_calibration(self, actual: np.ndarray, predicted: np.ndarray) -> float:
        """Calculate calibration score (how well confidence intervals match reality)"""
        try:
            # Simplified calibration score
            # In practice, you'd calculate how often actual values fall within predicted confidence intervals
            residuals = np.abs(actual - predicted)
            calibration_score = 1.0 - np.mean(residuals) / np.std(actual) if np.std(actual) > 0 else 0.0
            return max(0.0, min(1.0, calibration_score))
        except:
            return 0.5
    
    def _calculate_sharpe_ratio(self, actual: np.ndarray, predicted: np.ndarray) -> float:
        """Calculate Sharpe ratio of a simple strategy"""
        try:
            # Simple strategy: go long when predicted return > 0, short when < 0
            positions = np.sign(predicted)
            strategy_returns = positions * actual
            
            if np.std(strategy_returns) == 0:
                return 0.0
            
            sharpe = np.mean(strategy_returns) / np.std(strategy_returns) * np.sqrt(252)  # Annualized
            return sharpe
        except:
            return 0.0
