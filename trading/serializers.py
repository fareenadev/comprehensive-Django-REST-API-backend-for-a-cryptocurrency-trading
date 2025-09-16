"""
Serializers for trading app
"""

from rest_framework import serializers
from .models import (
    Trade, Portfolio, Watchlist, TradingSession, 
    TradingStrategy, Transaction
)


class TradeSerializer(serializers.ModelSerializer):
    """Serializer for trades"""
    
    cryptocurrency = serializers.StringRelatedField(read_only=True)
    cryptocurrency_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Trade
        fields = ('id', 'cryptocurrency', 'cryptocurrency_id', 'trade_type', 
                 'amount', 'price', 'total_amount', 'status', 'transaction_id', 
                 'fees', 'notes', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class PortfolioSerializer(serializers.ModelSerializer):
    """Serializer for portfolio"""
    
    cryptocurrency = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = Portfolio
        fields = ('id', 'cryptocurrency', 'amount', 'average_buy_price', 
                 'total_invested', 'current_value', 'profit_loss', 
                 'profit_loss_percentage', 'last_updated')
        read_only_fields = ('id', 'last_updated')


class WatchlistSerializer(serializers.ModelSerializer):
    """Serializer for watchlist"""
    
    cryptocurrency = serializers.StringRelatedField(read_only=True)
    cryptocurrency_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Watchlist
        fields = ('id', 'cryptocurrency', 'cryptocurrency_id', 'added_at', 'notes')
        read_only_fields = ('id', 'added_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class TradingSessionSerializer(serializers.ModelSerializer):
    """Serializer for trading sessions"""
    
    class Meta:
        model = TradingSession
        fields = ('id', 'session_id', 'started_at', 'ended_at', 'is_active', 
                 'total_trades', 'total_volume', 'profit_loss')
        read_only_fields = ('id', 'session_id', 'started_at')


class TradingStrategySerializer(serializers.ModelSerializer):
    """Serializer for trading strategies"""
    
    class Meta:
        model = TradingStrategy
        fields = ('id', 'name', 'strategy_type', 'description', 'parameters', 
                 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for transactions"""
    
    class Meta:
        model = Transaction
        fields = ('id', 'transaction_type', 'amount', 'currency', 'status', 
                 'description', 'reference_id', 'fees', 'created_at', 'completed_at')
        read_only_fields = ('id', 'created_at', 'completed_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class TradeRequestSerializer(serializers.Serializer):
    """Serializer for trade requests"""
    
    cryptocurrency_id = serializers.IntegerField()
    trade_type = serializers.ChoiceField(choices=['buy', 'sell'])
    amount = serializers.DecimalField(max_digits=20, decimal_places=8)
    price = serializers.DecimalField(max_digits=20, decimal_places=8)
    notes = serializers.CharField(required=False, allow_blank=True)


class PortfolioSummarySerializer(serializers.Serializer):
    """Serializer for portfolio summary"""
    
    total_value = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_invested = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss_percentage = serializers.DecimalField(max_digits=10, decimal_places=4)
    holdings_count = serializers.IntegerField()
    top_holdings = PortfolioSerializer(many=True)
