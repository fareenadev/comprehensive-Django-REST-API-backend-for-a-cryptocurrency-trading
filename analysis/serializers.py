from rest_framework import serializers
from .models import (
    OHLCVData, TechnicalIndicators, MarketMetrics, PredictionModel,
    PredictionResult, MarketSentiment, MarketExplanation, BacktestResult
)
from crypto.serializers import CryptocurrencySerializer


class OHLCVDataSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    
    class Meta:
        model = OHLCVData
        fields = '__all__'


class TechnicalIndicatorsSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    
    class Meta:
        model = TechnicalIndicators
        fields = '__all__'


class MarketMetricsSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    
    class Meta:
        model = MarketMetrics
        fields = '__all__'


class PredictionModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionModel
        fields = '__all__'


class PredictionResultSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    model = PredictionModelSerializer(read_only=True)
    
    class Meta:
        model = PredictionResult
        fields = '__all__'


class MarketSentimentSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    
    class Meta:
        model = MarketSentiment
        fields = '__all__'


class MarketExplanationSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    
    class Meta:
        model = MarketExplanation
        fields = '__all__'


class BacktestResultSerializer(serializers.ModelSerializer):
    cryptocurrency = CryptocurrencySerializer(read_only=True)
    model = PredictionModelSerializer(read_only=True)
    
    class Meta:
        model = BacktestResult
        fields = '__all__'
