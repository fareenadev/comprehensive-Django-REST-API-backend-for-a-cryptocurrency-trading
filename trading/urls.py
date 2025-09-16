"""
URLs for trading app
"""

from django.urls import path
from . import views

urlpatterns = [
    # Trades
    path('trades/', views.TradeListCreateView.as_view(), name='trades'),
    path('trades/<int:pk>/', views.TradeDetailView.as_view(), name='trade-detail'),
    
    # Portfolio
    path('portfolio/', views.PortfolioListView.as_view(), name='portfolio'),
    path('portfolio/summary/', views.portfolio_summary, name='portfolio-summary'),
    
    # Watchlist
    path('watchlist/', views.WatchlistListCreateView.as_view(), name='watchlist'),
    path('watchlist/<int:pk>/', views.WatchlistDetailView.as_view(), name='watchlist-detail'),
    
    # Trading sessions
    path('sessions/', views.TradingSessionListCreateView.as_view(), name='trading-sessions'),
    path('sessions/<int:pk>/', views.TradingSessionDetailView.as_view(), name='trading-session-detail'),
    
    # Trading strategies
    path('strategies/', views.TradingStrategyListCreateView.as_view(), name='trading-strategies'),
    path('strategies/<int:pk>/', views.TradingStrategyDetailView.as_view(), name='trading-strategy-detail'),
    
    # Transactions
    path('transactions/', views.TransactionListView.as_view(), name='transactions'),
    path('transactions/<int:pk>/', views.TransactionDetailView.as_view(), name='transaction-detail'),
    
    # API endpoints
    path('execute-trade/', views.execute_trade, name='execute-trade'),
    path('deposit/', views.deposit_funds, name='deposit-funds'),
    path('withdraw/', views.withdraw_funds, name='withdraw-funds'),
]
