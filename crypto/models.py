"""
Crypto-related models
"""

from django.db import models
from django.utils import timezone
from accounts.models import User


class Cryptocurrency(models.Model):
    """Cryptocurrency information"""
    
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    coin_id = models.CharField(max_length=100, blank=True)  # CoinGecko ID
    current_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    market_cap = models.BigIntegerField(null=True, blank=True)
    market_cap_rank = models.IntegerField(null=True, blank=True)
    total_volume = models.BigIntegerField(null=True, blank=True)
    price_change_24h = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    price_change_percentage_24h = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    circulating_supply = models.BigIntegerField(null=True, blank=True)
    total_supply = models.BigIntegerField(null=True, blank=True)
    max_supply = models.BigIntegerField(null=True, blank=True)
    ath = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    ath_change_percentage = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    atl = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    atl_change_percentage = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'cryptocurrencies'
        verbose_name = 'Cryptocurrency'
        verbose_name_plural = 'Cryptocurrencies'
        ordering = ['market_cap_rank']
    
    def __str__(self):
        return f"{self.symbol} - {self.name}"


class PriceAlert(models.Model):
    """User price alerts for cryptocurrencies"""
    
    ALERT_TYPES = [
        ('above', 'Price Above'),
        ('below', 'Price Below'),
        ('change', 'Percentage Change'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='price_alerts'
    )
    cryptocurrency = models.ForeignKey(
        Cryptocurrency, 
        on_delete=models.CASCADE, 
        related_name='alerts'
    )
    alert_type = models.CharField(max_length=10, choices=ALERT_TYPES)
    target_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    percentage_change = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_triggered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'price_alerts'
        verbose_name = 'Price Alert'
        verbose_name_plural = 'Price Alerts'
        unique_together = ['user', 'cryptocurrency', 'alert_type', 'target_price']
    
    def __str__(self):
        return f"{self.user.email} - {self.cryptocurrency.symbol} {self.alert_type}"


class CryptoNews(models.Model):
    """Crypto news articles"""
    
    title = models.CharField(max_length=500)
    content = models.TextField()
    url = models.URLField()
    source = models.CharField(max_length=100)
    published_at = models.DateTimeField()
    tags = models.CharField(max_length=500, blank=True)
    categories = models.CharField(max_length=500, blank=True)
    sentiment = models.CharField(max_length=20, blank=True)  # positive, negative, neutral
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'crypto_news'
        verbose_name = 'Crypto News'
        verbose_name_plural = 'Crypto News'
        ordering = ['-published_at']
    
    def __str__(self):
        return self.title[:100]


class TechnicalIndicator(models.Model):
    """Technical indicators for cryptocurrencies"""
    
    cryptocurrency = models.ForeignKey(
        Cryptocurrency, 
        on_delete=models.CASCADE, 
        related_name='technical_indicators'
    )
    indicator_type = models.CharField(max_length=50)  # RSI, SMA, EMA, MACD, etc.
    timeframe = models.CharField(max_length=10)  # 1h, 4h, 1d, 1w
    value = models.DecimalField(max_digits=20, decimal_places=8)
    signal = models.CharField(max_length=20, blank=True)  # buy, sell, hold
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'technical_indicators'
        verbose_name = 'Technical Indicator'
        verbose_name_plural = 'Technical Indicators'
        unique_together = ['cryptocurrency', 'indicator_type', 'timeframe']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} {self.indicator_type} {self.timeframe}"


class Exchange(models.Model):
    """Cryptocurrency exchanges"""
    
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    is_active = models.BooleanField(default=True)
    api_supported = models.BooleanField(default=False)
    trading_fees = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'exchanges'
        verbose_name = 'Exchange'
        verbose_name_plural = 'Exchanges'
    
    def __str__(self):
        return self.name


class MarketData(models.Model):
    """Historical market data for cryptocurrencies"""
    
    cryptocurrency = models.ForeignKey(
        Cryptocurrency, 
        on_delete=models.CASCADE, 
        related_name='market_data'
    )
    exchange = models.ForeignKey(
        Exchange, 
        on_delete=models.CASCADE, 
        related_name='market_data'
    )
    timestamp = models.DateTimeField()
    open_price = models.DecimalField(max_digits=20, decimal_places=8)
    high_price = models.DecimalField(max_digits=20, decimal_places=8)
    low_price = models.DecimalField(max_digits=20, decimal_places=8)
    close_price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'market_data'
        verbose_name = 'Market Data'
        verbose_name_plural = 'Market Data'
        unique_together = ['cryptocurrency', 'exchange', 'timestamp']
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} {self.exchange.name} {self.timestamp}"