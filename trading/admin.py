"""
Admin configuration for trading app
"""

from django.contrib import admin
from .models import (
    Trade, Portfolio, Watchlist, TradingSession, 
    TradingStrategy, Transaction
)


@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    """Trade admin"""
    
    list_display = ('user', 'cryptocurrency', 'trade_type', 'amount', 'price', 'total_amount', 'status', 'created_at')
    list_filter = ('trade_type', 'status', 'created_at')
    search_fields = ('user__email', 'cryptocurrency__symbol', 'transaction_id')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    """Portfolio admin"""
    
    list_display = ('user', 'cryptocurrency', 'amount', 'average_buy_price', 'current_value', 'profit_loss', 'profit_loss_percentage', 'last_updated')
    list_filter = ('last_updated',)
    search_fields = ('user__email', 'cryptocurrency__symbol', 'cryptocurrency__name')
    ordering = ('-last_updated',)
    readonly_fields = ('last_updated',)


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    """Watchlist admin"""
    
    list_display = ('user', 'cryptocurrency', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('user__email', 'cryptocurrency__symbol', 'cryptocurrency__name')
    ordering = ('-added_at',)


@admin.register(TradingSession)
class TradingSessionAdmin(admin.ModelAdmin):
    """Trading session admin"""
    
    list_display = ('user', 'session_id', 'started_at', 'ended_at', 'is_active', 'total_trades', 'total_volume', 'profit_loss')
    list_filter = ('is_active', 'started_at', 'ended_at')
    search_fields = ('user__email', 'session_id')
    ordering = ('-started_at',)


@admin.register(TradingStrategy)
class TradingStrategyAdmin(admin.ModelAdmin):
    """Trading strategy admin"""
    
    list_display = ('user', 'name', 'strategy_type', 'is_active', 'created_at', 'updated_at')
    list_filter = ('strategy_type', 'is_active', 'created_at')
    search_fields = ('user__email', 'name', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Transaction admin"""
    
    list_display = ('user', 'transaction_type', 'amount', 'currency', 'status', 'description', 'created_at', 'completed_at')
    list_filter = ('transaction_type', 'status', 'currency', 'created_at')
    search_fields = ('user__email', 'description', 'reference_id')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'completed_at')