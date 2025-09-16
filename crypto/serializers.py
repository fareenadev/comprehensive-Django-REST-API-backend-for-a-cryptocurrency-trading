"""
Serializers for crypto app
"""

from rest_framework import serializers
from .models import (
    Cryptocurrency, PriceAlert, CryptoNews, TechnicalIndicator, 
    Exchange, MarketData
)


class CryptocurrencySerializer(serializers.ModelSerializer):
    """Serializer for cryptocurrency data"""
    
    class Meta:
        model = Cryptocurrency
        fields = '__all__'


class CryptocurrencyListSerializer(serializers.ModelSerializer):
    """Simplified serializer for cryptocurrency list"""
    
    class Meta:
        model = Cryptocurrency
        fields = ('id', 'symbol', 'name', 'current_price', 'market_cap_rank', 
                 'price_change_percentage_24h', 'market_cap')


class PriceAlertSerializer(serializers.ModelSerializer):
    """Serializer for price alerts"""
    
    cryptocurrency = CryptocurrencyListSerializer(read_only=True)
    cryptocurrency_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = PriceAlert
        fields = ('id', 'cryptocurrency', 'cryptocurrency_id', 'alert_type', 
                 'target_price', 'percentage_change', 'is_active', 'is_triggered', 
                 'created_at', 'triggered_at')
        read_only_fields = ('id', 'created_at', 'triggered_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class CryptoNewsSerializer(serializers.ModelSerializer):
    """Serializer for crypto news"""
    
    class Meta:
        model = CryptoNews
        fields = ('id', 'title', 'content', 'url', 'source', 'published_at', 
                 'tags', 'categories', 'sentiment', 'created_at')
        read_only_fields = ('id', 'created_at')


class TechnicalIndicatorSerializer(serializers.ModelSerializer):
    """Serializer for technical indicators"""
    
    cryptocurrency = CryptocurrencyListSerializer(read_only=True)
    
    class Meta:
        model = TechnicalIndicator
        fields = ('id', 'cryptocurrency', 'indicator_type', 'timeframe', 
                 'value', 'signal', 'created_at')
        read_only_fields = ('id', 'created_at')


class ExchangeSerializer(serializers.ModelSerializer):
    """Serializer for exchanges"""
    
    class Meta:
        model = Exchange
        fields = '__all__'


class MarketDataSerializer(serializers.ModelSerializer):
    """Serializer for market data"""
    
    cryptocurrency = CryptocurrencyListSerializer(read_only=True)
    exchange = ExchangeSerializer(read_only=True)
    
    class Meta:
        model = MarketData
        fields = ('id', 'cryptocurrency', 'exchange', 'timestamp', 'open_price', 
                 'high_price', 'low_price', 'close_price', 'volume', 'created_at')
        read_only_fields = ('id', 'created_at')


class CryptoPriceRequestSerializer(serializers.Serializer):
    """Serializer for crypto price requests"""
    
    symbol = serializers.CharField(max_length=10)
    exchange = serializers.CharField(max_length=20, required=False, default='binance')


class CryptoMarketRequestSerializer(serializers.Serializer):
    """Serializer for crypto market data requests"""
    
    symbol = serializers.CharField(max_length=10)


class CryptoAnalysisRequestSerializer(serializers.Serializer):
    """Serializer for crypto analysis requests"""
    
    symbol = serializers.CharField(max_length=10)


class CryptoHistoricalRequestSerializer(serializers.Serializer):
    """Serializer for crypto historical data requests"""
    
    symbol = serializers.CharField(max_length=10)
    timeframe = serializers.CharField(max_length=10, required=False, default='1d')
    limit = serializers.IntegerField(required=False, default=100, min_value=1, max_value=1000)


class CryptoNewsRequestSerializer(serializers.Serializer):
    """Serializer for crypto news requests"""
    
    symbol = serializers.CharField(max_length=10, required=False)


class TopCryptosRequestSerializer(serializers.Serializer):
    """Serializer for top cryptocurrencies requests"""
    
    limit = serializers.IntegerField(required=False, default=50, min_value=1, max_value=100)
