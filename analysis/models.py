"""
Trading Analysis Models for Advanced Crypto Analysis
"""

from django.db import models
from django.contrib.auth import get_user_model
from crypto.models import Cryptocurrency
import json

User = get_user_model()


class OHLCVData(models.Model):
    """OHLCV (Open, High, Low, Close, Volume) data for cryptocurrencies"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_ohlcv_data')
    timestamp = models.DateTimeField()
    open_price = models.DecimalField(max_digits=20, decimal_places=8)
    high_price = models.DecimalField(max_digits=20, decimal_places=8)
    low_price = models.DecimalField(max_digits=20, decimal_places=8)
    close_price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.DecimalField(max_digits=20, decimal_places=8)
    timeframe = models.CharField(max_length=10, choices=[
        ('1m', '1 Minute'),
        ('5m', '5 Minutes'),
        ('15m', '15 Minutes'),
        ('1h', '1 Hour'),
        ('4h', '4 Hours'),
        ('1d', '1 Day'),
        ('1w', '1 Week'),
    ], default='1d')
    source = models.CharField(max_length=50, default='coingecko')
    
    class Meta:
        unique_together = ['cryptocurrency', 'timestamp', 'timeframe']
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['cryptocurrency', 'timestamp']),
            models.Index(fields=['timestamp', 'timeframe']),
        ]
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} {self.timeframe} {self.timestamp}"


class TechnicalIndicators(models.Model):
    """Technical indicators calculated from OHLCV data"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_technical_indicators')
    timestamp = models.DateTimeField()
    timeframe = models.CharField(max_length=10, choices=[
        ('1d', '1 Day'),
        ('7d', '7 Days'),
        ('30d', '30 Days'),
    ], default='1d')
    
    # Momentum indicators
    rsi_14 = models.FloatField(null=True, blank=True)
    macd_signal = models.FloatField(null=True, blank=True)
    macd_histogram = models.FloatField(null=True, blank=True)
    macd_line = models.FloatField(null=True, blank=True)
    
    # Trend indicators
    sma_20 = models.FloatField(null=True, blank=True)
    sma_100 = models.FloatField(null=True, blank=True)
    sma_200 = models.FloatField(null=True, blank=True)
    ema_12 = models.FloatField(null=True, blank=True)
    ema_26 = models.FloatField(null=True, blank=True)
    
    # Volatility indicators
    bollinger_upper = models.FloatField(null=True, blank=True)
    bollinger_middle = models.FloatField(null=True, blank=True)
    bollinger_lower = models.FloatField(null=True, blank=True)
    atr_14 = models.FloatField(null=True, blank=True)
    
    # Volume indicators
    volume_sma_20 = models.FloatField(null=True, blank=True)
    volume_ratio = models.FloatField(null=True, blank=True)
    
    class Meta:
        unique_together = ['cryptocurrency', 'timestamp', 'timeframe']
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} indicators {self.timestamp}"


class MarketMetrics(models.Model):
    """Market metrics and statistics"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_market_metrics')
    timestamp = models.DateTimeField()
    period_days = models.IntegerField(default=30)
    
    # Returns
    return_1d = models.FloatField(null=True, blank=True)
    return_7d = models.FloatField(null=True, blank=True)
    return_30d = models.FloatField(null=True, blank=True)
    return_90d = models.FloatField(null=True, blank=True)
    
    # Volatility
    volatility_7d = models.FloatField(null=True, blank=True)
    volatility_30d = models.FloatField(null=True, blank=True)
    volatility_90d = models.FloatField(null=True, blank=True)
    
    # Risk metrics
    max_drawdown_30d = models.FloatField(null=True, blank=True)
    max_drawdown_90d = models.FloatField(null=True, blank=True)
    sharpe_ratio_30d = models.FloatField(null=True, blank=True)
    sharpe_ratio_90d = models.FloatField(null=True, blank=True)
    
    # Volume metrics
    avg_volume_7d = models.FloatField(null=True, blank=True)
    avg_volume_30d = models.FloatField(null=True, blank=True)
    volume_trend = models.FloatField(null=True, blank=True)  # 7d vs 30d volume ratio
    
    # Market cap and liquidity
    market_cap = models.FloatField(null=True, blank=True)
    volume_market_cap_ratio = models.FloatField(null=True, blank=True)
    
    class Meta:
        unique_together = ['cryptocurrency', 'timestamp', 'period_days']
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} metrics {self.timestamp}"


class PredictionModel(models.Model):
    """ML prediction models for forward estimates"""
    
    name = models.CharField(max_length=100)
    model_type = models.CharField(max_length=50, choices=[
        ('xgboost', 'XGBoost'),
        ('lightgbm', 'LightGBM'),
        ('catboost', 'CatBoost'),
        ('ngboost', 'NGBoost'),
    ])
    target_horizon_days = models.IntegerField(default=30)
    features = models.JSONField(default=list)  # List of feature names
    hyperparameters = models.JSONField(default=dict)
    performance_metrics = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.model_type})"


class PredictionResult(models.Model):
    """Prediction results from ML models"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_predictions')
    model = models.ForeignKey(PredictionModel, on_delete=models.CASCADE, related_name='predictions')
    timestamp = models.DateTimeField()
    prediction_date = models.DateTimeField()
    target_date = models.DateTimeField()
    
    # Prediction outputs
    expected_return = models.FloatField()  # E[y] where y = ln(P_{t+h}/P_t)
    expected_multiple = models.FloatField()  # E[X] = exp(E[y])
    
    # Quantiles
    quantile_10 = models.FloatField(null=True, blank=True)  # P10
    quantile_50 = models.FloatField(null=True, blank=True)  # P50 (median)
    quantile_90 = models.FloatField(null=True, blank=True)  # P90
    
    # Hit probabilities
    prob_up_10_percent = models.FloatField(null=True, blank=True)  # Pr(X≥1.1×)
    prob_up_50_percent = models.FloatField(null=True, blank=True)  # Pr(X≥1.5×)
    prob_down_20_percent = models.FloatField(null=True, blank=True)  # Pr(X≤0.8×)
    
    # Confidence bands
    confidence_lower = models.FloatField(null=True, blank=True)
    confidence_upper = models.FloatField(null=True, blank=True)
    confidence_level = models.FloatField(default=0.8)  # 80% confidence interval
    
    # Model inputs (features used)
    input_features = models.JSONField(default=dict)
    
    class Meta:
        unique_together = ['cryptocurrency', 'model', 'prediction_date', 'target_date']
        ordering = ['-prediction_date']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} prediction {self.prediction_date} -> {self.target_date}"


class MarketSentiment(models.Model):
    """Market sentiment analysis from news and social media"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_sentiment_data')
    timestamp = models.DateTimeField()
    source = models.CharField(max_length=50, choices=[
        ('news', 'News'),
        ('twitter', 'Twitter/X'),
        ('reddit', 'Reddit'),
        ('combined', 'Combined'),
    ])
    
    # Sentiment scores (-1 to +1)
    sentiment_score = models.FloatField()  # Overall sentiment
    sentiment_confidence = models.FloatField()  # Model confidence
    
    # Breakdown by sentiment
    positive_score = models.FloatField(default=0.0)
    neutral_score = models.FloatField(default=0.0)
    negative_score = models.FloatField(default=0.0)
    
    # Volume metrics
    mention_count = models.IntegerField(default=0)
    engagement_score = models.FloatField(null=True, blank=True)
    
    # Raw data
    sample_texts = models.JSONField(default=list)  # Sample texts analyzed
    model_used = models.CharField(max_length=100, default='finbert')
    
    class Meta:
        unique_together = ['cryptocurrency', 'timestamp', 'source']
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} sentiment {self.timestamp}"


class MarketExplanation(models.Model):
    """Plain-English explanations of market drivers"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_explanations')
    timestamp = models.DateTimeField()
    analysis_period_days = models.IntegerField(default=30)
    
    # Driver categories
    trend_drivers = models.JSONField(default=dict)  # Trend analysis
    momentum_drivers = models.JSONField(default=dict)  # Momentum factors
    funding_drivers = models.JSONField(default=dict)  # Funding rates, derivatives
    sentiment_drivers = models.JSONField(default=dict)  # Sentiment analysis
    onchain_drivers = models.JSONField(default=dict)  # On-chain metrics
    
    # Overall explanation
    summary = models.TextField()
    key_factors = models.JSONField(default=list)  # Top 3-5 key factors
    risk_factors = models.JSONField(default=list)  # Risk considerations
    
    # Confidence and metadata
    confidence_score = models.FloatField(default=0.0)
    data_quality = models.CharField(max_length=20, choices=[
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ], default='medium')
    
    class Meta:
        unique_together = ['cryptocurrency', 'timestamp', 'analysis_period_days']
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} explanation {self.timestamp}"


class BacktestResult(models.Model):
    """Backtest results for model evaluation"""
    
    model = models.ForeignKey(PredictionModel, on_delete=models.CASCADE, related_name='backtests')
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='analysis_backtests')
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    # Performance metrics
    total_return = models.FloatField()
    sharpe_ratio = models.FloatField()
    max_drawdown = models.FloatField()
    win_rate = models.FloatField()
    
    # Calibration metrics
    calibration_score = models.FloatField()  # How well calibrated are the confidence intervals
    mae_log_returns = models.FloatField()  # Mean Absolute Error of log returns
    
    # Strategy metrics
    total_trades = models.IntegerField()
    profitable_trades = models.IntegerField()
    avg_trade_return = models.FloatField()
    
    # Detailed results
    trade_log = models.JSONField(default=list)
    performance_by_period = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['model', 'cryptocurrency', 'start_date', 'end_date']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.model.name} backtest {self.cryptocurrency.symbol} {self.start_date} - {self.end_date}"
