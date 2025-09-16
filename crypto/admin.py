"""
Admin configuration for crypto app
"""

from django.contrib import admin
from .models import (
    Cryptocurrency, PriceAlert, CryptoNews, TechnicalIndicator, 
    Exchange, MarketData
)


@admin.register(Cryptocurrency)
class CryptocurrencyAdmin(admin.ModelAdmin):
    """Cryptocurrency admin"""
    
    list_display = ('symbol', 'name', 'current_price', 'market_cap_rank', 'price_change_percentage_24h', 'is_active', 'last_updated')
    list_filter = ('is_active', 'market_cap_rank', 'last_updated')
    search_fields = ('symbol', 'name', 'coin_id')
    ordering = ('market_cap_rank',)
    readonly_fields = ('last_updated',)


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    """Price alert admin"""
    
    list_display = ('user', 'cryptocurrency', 'alert_type', 'target_price', 'is_active', 'is_triggered', 'created_at')
    list_filter = ('alert_type', 'is_active', 'is_triggered', 'created_at')
    search_fields = ('user__email', 'cryptocurrency__symbol', 'cryptocurrency__name')
    ordering = ('-created_at',)


@admin.register(CryptoNews)
class CryptoNewsAdmin(admin.ModelAdmin):
    """Crypto news admin"""
    
    list_display = ('title', 'source', 'published_at', 'sentiment', 'created_at')
    list_filter = ('source', 'sentiment', 'published_at', 'created_at')
    search_fields = ('title', 'content', 'source')
    ordering = ('-published_at',)
    readonly_fields = ('created_at',)


@admin.register(TechnicalIndicator)
class TechnicalIndicatorAdmin(admin.ModelAdmin):
    """Technical indicator admin"""
    
    list_display = ('cryptocurrency', 'indicator_type', 'timeframe', 'value', 'signal', 'created_at')
    list_filter = ('indicator_type', 'timeframe', 'signal', 'created_at')
    search_fields = ('cryptocurrency__symbol', 'cryptocurrency__name')
    ordering = ('-created_at',)


@admin.register(Exchange)
class ExchangeAdmin(admin.ModelAdmin):
    """Exchange admin"""
    
    list_display = ('name', 'code', 'is_active', 'api_supported', 'trading_fees', 'created_at')
    list_filter = ('is_active', 'api_supported', 'created_at')
    search_fields = ('name', 'code', 'website')
    ordering = ('name',)


@admin.register(MarketData)
class MarketDataAdmin(admin.ModelAdmin):
    """Market data admin"""
    
    list_display = ('cryptocurrency', 'exchange', 'timestamp', 'close_price', 'volume', 'created_at')
    list_filter = ('exchange', 'timestamp', 'created_at')
    search_fields = ('cryptocurrency__symbol', 'cryptocurrency__name', 'exchange__name')
    ordering = ('-timestamp',)
    readonly_fields = ('created_at',)