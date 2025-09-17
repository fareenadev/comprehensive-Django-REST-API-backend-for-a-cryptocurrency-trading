"""
Models for data collection and storage
"""

from django.db import models
from django.utils import timezone
import json


class RawMessage(models.Model):
    """
    Raw messages from Discord/Telegram with metadata
    """
    
    SOURCE_CHOICES = [
        ('discord', 'Discord'),
        ('telegram', 'Telegram'),
        ('twitter', 'Twitter'),
        ('reddit', 'Reddit'),
    ]
    
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, db_index=True)
    channel = models.CharField(max_length=200, db_index=True)
    message_id = models.CharField(max_length=100)  # Platform-specific message ID
    timestamp = models.DateTimeField(db_index=True)
    text = models.TextField()
    author = models.CharField(max_length=100, blank=True)
    meta = models.JSONField(default=dict)  # Additional metadata
    
    # Quality control fields
    language = models.CharField(max_length=10, default='en')
    is_spam = models.BooleanField(default=False)
    is_toxic = models.BooleanField(default=False)
    quality_score = models.FloatField(default=1.0)  # 0-1 quality rating
    
    # Processing status
    is_processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    # Deduplication
    content_hash = models.CharField(max_length=64, db_index=True)  # For deduplication
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'raw_messages'
        unique_together = ['source', 'channel', 'message_id']
        indexes = [
            models.Index(fields=['source', 'channel', 'timestamp']),
            models.Index(fields=['timestamp', 'is_processed']),
            models.Index(fields=['content_hash']),
        ]
    
    def __str__(self):
        return f"{self.source}:{self.channel} - {self.text[:50]}"


class TextFeatures(models.Model):
    """
    Aggregated text features per time bucket
    """
    
    BUCKET_CHOICES = [
        ('15m', '15 minutes'),
        ('1h', '1 hour'),
        ('4h', '4 hours'),
        ('1d', '1 day'),
    ]
    
    bucket_ts = models.DateTimeField(db_index=True)
    bucket_type = models.CharField(max_length=5, choices=BUCKET_CHOICES, db_index=True)
    asset = models.CharField(max_length=20, db_index=True)  # ETH, BTC, etc.
    
    # Aggregated features (stored as JSON)
    values = models.JSONField(default=dict)
    
    # Key metrics for quick access
    stance_net = models.FloatField(default=0.0)  # bullish - bearish
    hype_fear = models.FloatField(default=0.0)   # (joy+surprise) - (fear+sadness)
    msg_count = models.IntegerField(default=0)
    unique_authors = models.IntegerField(default=0)
    quality = models.FloatField(default=1.0)     # Average quality score
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'text_features'
        unique_together = ['bucket_ts', 'bucket_type', 'asset']
        indexes = [
            models.Index(fields=['asset', 'bucket_type', 'bucket_ts']),
            models.Index(fields=['bucket_ts', 'asset']),
        ]
    
    def __str__(self):
        return f"{self.asset} {self.bucket_type} - {self.bucket_ts}"


class TAFeatures(models.Model):
    """
    Technical Analysis features per time bucket
    """
    
    BUCKET_CHOICES = [
        ('15m', '15 minutes'),
        ('1h', '1 hour'),
        ('4h', '4 hours'),
        ('1d', '1 day'),
    ]
    
    bucket_ts = models.DateTimeField(db_index=True)
    bucket_type = models.CharField(max_length=5, choices=BUCKET_CHOICES, db_index=True)
    asset = models.CharField(max_length=20, db_index=True)
    
    # OHLCV data
    open_price = models.DecimalField(max_digits=20, decimal_places=8)
    high_price = models.DecimalField(max_digits=20, decimal_places=8)
    low_price = models.DecimalField(max_digits=20, decimal_places=8)
    close_price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.DecimalField(max_digits=20, decimal_places=8)
    
    # Technical indicators
    rsi_14 = models.FloatField(null=True, blank=True)
    macd_line = models.FloatField(null=True, blank=True)
    macd_signal = models.FloatField(null=True, blank=True)
    macd_histogram = models.FloatField(null=True, blank=True)
    sma_20 = models.FloatField(null=True, blank=True)
    sma_100 = models.FloatField(null=True, blank=True)
    bollinger_percent_b = models.FloatField(null=True, blank=True)
    volume_shock_zscore = models.FloatField(null=True, blank=True)
    realized_vol_7d = models.FloatField(null=True, blank=True)
    realized_vol_30d = models.FloatField(null=True, blank=True)
    max_drawdown_90d = models.FloatField(null=True, blank=True)
    
    # Market regime
    regime_trend = models.CharField(max_length=20, default='range')  # trend/range
    regime_vol = models.CharField(max_length=20, default='low')      # low/med/high
    
    # Additional features (JSON for flexibility)
    values = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ta_features'
        unique_together = ['bucket_ts', 'bucket_type', 'asset']
        indexes = [
            models.Index(fields=['asset', 'bucket_type', 'bucket_ts']),
            models.Index(fields=['bucket_ts', 'asset']),
        ]
    
    def __str__(self):
        return f"{self.asset} TA {self.bucket_type} - {self.bucket_ts}"


class PredictionResult(models.Model):
    """
    Store prediction results with confidence intervals
    """
    
    asset = models.CharField(max_length=20, db_index=True)
    horizon_hours = models.IntegerField()
    prediction_timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    # Current market data
    spot_price = models.DecimalField(max_digits=20, decimal_places=8)
    
    # Predictions
    p10_logret = models.FloatField()  # 10th percentile log return
    p50_logret = models.FloatField()  # Median log return
    p90_logret = models.FloatField()  # 90th percentile log return
    
    # Derived prices
    p10_price = models.DecimalField(max_digits=20, decimal_places=8)
    p50_price = models.DecimalField(max_digits=20, decimal_places=8)
    p90_price = models.DecimalField(max_digits=20, decimal_places=8)
    
    # Classification
    prediction_up_pct = models.FloatField()  # Calibrated probability of upward movement
    
    # Regime and confidence
    regime_trend = models.CharField(max_length=20)
    regime_vol = models.CharField(max_length=20)
    confidence = models.CharField(max_length=20)  # low/medium/high
    
    # Signals snapshot
    signals = models.JSONField(default=dict)
    
    # Realized outcome (filled later)
    actual_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    actual_logret = models.FloatField(null=True, blank=True)
    is_realized = models.BooleanField(default=False)
    realized_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'prediction_results'
        indexes = [
            models.Index(fields=['asset', 'prediction_timestamp']),
            models.Index(fields=['prediction_timestamp', 'is_realized']),
        ]
    
    def __str__(self):
        return f"{self.asset} {self.horizon_hours}h prediction - {self.prediction_timestamp}"
