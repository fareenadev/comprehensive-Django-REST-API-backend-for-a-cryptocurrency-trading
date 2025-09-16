"""
Trading-related models
"""

from django.db import models
from django.utils import timezone
from accounts.models import User
from crypto.models import Cryptocurrency


class Trade(models.Model):
    """User trades"""
    
    TRADE_TYPES = [
        ('buy', 'Buy'),
        ('sell', 'Sell'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='trades'
    )
    cryptocurrency = models.ForeignKey(
        Cryptocurrency, 
        on_delete=models.CASCADE, 
        related_name='trades'
    )
    trade_type = models.CharField(max_length=10, choices=TRADE_TYPES)
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    price = models.DecimalField(max_digits=20, decimal_places=8)
    total_amount = models.DecimalField(max_digits=20, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=255, blank=True)
    fees = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'trades'
        verbose_name = 'Trade'
        verbose_name_plural = 'Trades'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.trade_type} {self.amount} {self.cryptocurrency.symbol}"


class Portfolio(models.Model):
    """User portfolio holdings"""
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='portfolio'
    )
    cryptocurrency = models.ForeignKey(
        Cryptocurrency, 
        on_delete=models.CASCADE, 
        related_name='holdings'
    )
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    average_buy_price = models.DecimalField(max_digits=20, decimal_places=8)
    total_invested = models.DecimalField(max_digits=20, decimal_places=2)
    current_value = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    profit_loss = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    profit_loss_percentage = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'portfolio'
        verbose_name = 'Portfolio'
        verbose_name_plural = 'Portfolios'
        unique_together = ['user', 'cryptocurrency']
    
    def __str__(self):
        return f"{self.user.email} - {self.amount} {self.cryptocurrency.symbol}"


class Watchlist(models.Model):
    """User watchlist for cryptocurrencies"""
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='watchlist'
    )
    cryptocurrency = models.ForeignKey(
        Cryptocurrency, 
        on_delete=models.CASCADE, 
        related_name='watchers'
    )
    added_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'watchlist'
        verbose_name = 'Watchlist'
        verbose_name_plural = 'Watchlists'
        unique_together = ['user', 'cryptocurrency']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.cryptocurrency.symbol}"


class TradingSession(models.Model):
    """User trading sessions"""
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='trading_sessions'
    )
    session_id = models.CharField(max_length=255, unique=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    total_trades = models.IntegerField(default=0)
    total_volume = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    profit_loss = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'trading_sessions'
        verbose_name = 'Trading Session'
        verbose_name_plural = 'Trading Sessions'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.user.email} - Session {self.session_id}"


class TradingStrategy(models.Model):
    """User trading strategies"""
    
    STRATEGY_TYPES = [
        ('dca', 'Dollar Cost Averaging'),
        ('swing', 'Swing Trading'),
        ('day', 'Day Trading'),
        ('hodl', 'Buy and Hold'),
        ('arbitrage', 'Arbitrage'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='trading_strategies'
    )
    name = models.CharField(max_length=100)
    strategy_type = models.CharField(max_length=20, choices=STRATEGY_TYPES)
    description = models.TextField()
    parameters = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'trading_strategies'
        verbose_name = 'Trading Strategy'
        verbose_name_plural = 'Trading Strategies'
    
    def __str__(self):
        return f"{self.user.email} - {self.name}"


class Transaction(models.Model):
    """Financial transactions (deposits, withdrawals)"""
    
    TRANSACTION_TYPES = [
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('trade', 'Trade'),
        ('fee', 'Fee'),
        ('bonus', 'Bonus'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='transactions'
    )
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    reference_id = models.CharField(max_length=255, blank=True)
    fees = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'transactions'
        verbose_name = 'Transaction'
        verbose_name_plural = 'Transactions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.transaction_type} {self.amount} {self.currency}"