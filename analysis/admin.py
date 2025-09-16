from django.contrib import admin
from .models import (
    OHLCVData, TechnicalIndicators, MarketMetrics, PredictionModel,
    PredictionResult, MarketSentiment, MarketExplanation, BacktestResult
)


@admin.register(OHLCVData)
class OHLCVDataAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'timestamp', 'close_price', 'volume', 'timeframe', 'source']
    list_filter = ['timeframe', 'source', 'timestamp']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(TechnicalIndicators)
class TechnicalIndicatorsAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'timestamp', 'timeframe', 'rsi_14', 'sma_20', 'sma_100']
    list_filter = ['timeframe', 'timestamp']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(MarketMetrics)
class MarketMetricsAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'timestamp', 'period_days', 'return_30d', 'volatility_30d', 'max_drawdown_30d']
    list_filter = ['period_days', 'timestamp']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(PredictionModel)
class PredictionModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'model_type', 'target_horizon_days', 'is_active', 'created_at']
    list_filter = ['model_type', 'is_active', 'created_at']
    search_fields = ['name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(PredictionResult)
class PredictionResultAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'model', 'prediction_date', 'target_date', 'expected_multiple', 'prob_up_10_percent']
    list_filter = ['model', 'prediction_date', 'target_date']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-prediction_date']
    date_hierarchy = 'prediction_date'


@admin.register(MarketSentiment)
class MarketSentimentAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'timestamp', 'source', 'sentiment_score', 'sentiment_confidence', 'mention_count']
    list_filter = ['source', 'timestamp']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(MarketExplanation)
class MarketExplanationAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'timestamp', 'analysis_period_days', 'confidence_score', 'data_quality']
    list_filter = ['analysis_period_days', 'data_quality', 'timestamp']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name', 'summary']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(BacktestResult)
class BacktestResultAdmin(admin.ModelAdmin):
    list_display = ['model', 'cryptocurrency', 'start_date', 'end_date', 'total_return', 'sharpe_ratio', 'max_drawdown']
    list_filter = ['model', 'start_date', 'end_date']
    search_fields = ['model__name', 'cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-created_at']
    date_hierarchy = 'start_date'
