"""
URLs for crypto app
"""

from django.urls import path
from . import views

urlpatterns = [
    # Cryptocurrency data
    path('cryptocurrencies/', views.CryptocurrencyListView.as_view(), name='crypto-list'),
    path('cryptocurrencies/<str:symbol>/', views.CryptocurrencyDetailView.as_view(), name='crypto-detail'),
    
    # Price alerts
    path('alerts/', views.PriceAlertListCreateView.as_view(), name='price-alerts'),
    path('alerts/<int:pk>/', views.PriceAlertDetailView.as_view(), name='price-alert-detail'),
    
    # News and indicators
    path('news/', views.CryptoNewsListView.as_view(), name='crypto-news'),
    path('indicators/', views.TechnicalIndicatorListView.as_view(), name='technical-indicators'),
    
    # Exchanges and market data
    path('exchanges/', views.ExchangeListView.as_view(), name='exchanges'),
    path('market-data/', views.MarketDataListView.as_view(), name='market-data'),
    
    # API endpoints
    path('price/', views.get_crypto_price, name='crypto-price'),
    path('market/', views.get_crypto_market_data, name='crypto-market'),
    path('analysis/', views.get_crypto_analysis, name='crypto-analysis'),
    path('historical/', views.get_crypto_historical_data, name='crypto-historical'),
    path('news-api/', views.get_crypto_news, name='crypto-news-api'),
    path('top/', views.get_top_cryptos, name='top-cryptos'),
    path('exchange-rates/', views.get_exchange_rates, name='exchange-rates'),
    
    # Legacy endpoints for compatibility
    path('stock_info/', views.stock_info, name='stock-info'),
    
    # Chart data endpoint
    path('chart_data/', views.get_chart_data, name='chart-data'),
]
