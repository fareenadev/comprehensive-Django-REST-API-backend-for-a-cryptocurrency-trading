"""
Views for crypto app
"""

import asyncio
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db import models
from .models import (
    Cryptocurrency, PriceAlert, CryptoNews, TechnicalIndicator, 
    Exchange, MarketData
)
from .serializers import (
    CryptocurrencySerializer, CryptocurrencyListSerializer, PriceAlertSerializer,
    CryptoNewsSerializer, TechnicalIndicatorSerializer, ExchangeSerializer,
    MarketDataSerializer, CryptoPriceRequestSerializer, CryptoMarketRequestSerializer,
    CryptoAnalysisRequestSerializer, CryptoHistoricalRequestSerializer,
    CryptoNewsRequestSerializer, TopCryptosRequestSerializer
)
from .services import CryptoDataService


class CryptocurrencyListView(generics.ListAPIView):
    """List all cryptocurrencies"""
    
    queryset = Cryptocurrency.objects.filter(is_active=True)
    serializer_class = CryptocurrencyListSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None


class CryptocurrencyDetailView(generics.RetrieveAPIView):
    """Get cryptocurrency details"""
    
    queryset = Cryptocurrency.objects.filter(is_active=True)
    serializer_class = CryptocurrencySerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'symbol'


class PriceAlertListCreateView(generics.ListCreateAPIView):
    """List and create price alerts"""
    
    serializer_class = PriceAlertSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PriceAlert.objects.filter(user=self.request.user)


class PriceAlertDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Price alert detail view"""
    
    serializer_class = PriceAlertSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PriceAlert.objects.filter(user=self.request.user)


class CryptoNewsListView(generics.ListAPIView):
    """List crypto news"""
    
    queryset = CryptoNews.objects.all()
    serializer_class = CryptoNewsSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None


class TechnicalIndicatorListView(generics.ListAPIView):
    """List technical indicators"""
    
    queryset = TechnicalIndicator.objects.all()
    serializer_class = TechnicalIndicatorSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None


class ExchangeListView(generics.ListAPIView):
    """List exchanges"""
    
    queryset = Exchange.objects.filter(is_active=True)
    serializer_class = ExchangeSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None


class MarketDataListView(generics.ListAPIView):
    """List market data"""
    
    queryset = MarketData.objects.all()
    serializer_class = MarketDataSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_crypto_price(request):
    """Get current crypto price"""
    
    serializer = CryptoPriceRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        symbol = serializer.validated_data['symbol']
        exchange = serializer.validated_data.get('exchange', 'binance')
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            price_data = loop.run_until_complete(
                crypto_service.get_crypto_price(symbol, exchange)
            )
        finally:
            loop.close()
        
        if price_data and 'price' in price_data:
            return Response({
                'success': True,
                'data': price_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': 'Unable to fetch crypto price data'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching crypto price: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_crypto_market_data(request):
    """Get comprehensive crypto market data"""
    
    serializer = CryptoMarketRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        symbol = serializer.validated_data['symbol']
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            market_data = loop.run_until_complete(
                crypto_service.get_market_data(symbol)
            )
        finally:
            loop.close()
        
        if market_data:
            return Response({
                'success': True,
                'data': market_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': 'Unable to fetch market data'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching market data: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_crypto_analysis(request):
    """Get comprehensive crypto analysis"""
    
    serializer = CryptoAnalysisRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        symbol = serializer.validated_data['symbol']
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            analysis = loop.run_until_complete(
                crypto_service.get_crypto_analysis(symbol)
            )
        finally:
            loop.close()
        
        if analysis:
            return Response({
                'success': True,
                'data': analysis
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': 'Unable to generate crypto analysis'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while generating analysis: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_crypto_historical_data(request):
    """Get historical crypto data"""
    
    serializer = CryptoHistoricalRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        symbol = serializer.validated_data['symbol']
        timeframe = serializer.validated_data.get('timeframe', '1d')
        limit = serializer.validated_data.get('limit', 100)
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            historical_data = loop.run_until_complete(
                crypto_service.get_historical_data(symbol, timeframe, limit)
            )
        finally:
            loop.close()
        
        if historical_data:
            return Response({
                'success': True,
                'data': historical_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': 'Unable to fetch historical data'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching historical data: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_crypto_news(request):
    """Get crypto news"""
    
    serializer = CryptoNewsRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        symbol = serializer.validated_data.get('symbol')
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            news = loop.run_until_complete(
                crypto_service.get_crypto_news(symbol)
            )
        finally:
            loop.close()
        
        return Response({
            'success': True,
            'data': news
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching news: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_top_cryptos(request):
    """Get top cryptocurrencies"""
    
    serializer = TopCryptosRequestSerializer(data=request.query_params)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        limit = serializer.validated_data.get('limit', 50)
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            top_cryptos = loop.run_until_complete(
                crypto_service.get_top_cryptos(limit)
            )
        finally:
            loop.close()
        
        return Response({
            'success': True,
            'data': top_cryptos
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching top cryptos: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_exchange_rates(request):
    """Get current exchange rates"""
    
    try:
        crypto_service = CryptoDataService()
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            rates = loop.run_until_complete(
                crypto_service.get_exchange_rates()
            )
        finally:
            loop.close()
        
        return Response({
            'success': True,
            'data': rates
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching exchange rates: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def stock_info(request):
    """Get stock/crypto information - legacy endpoint for compatibility"""
    
    # Extract symbol from request data
    symbol = request.data.get('symbol', '').upper()
    if not symbol:
        return Response({
            'success': False,
            'error': 'Symbol is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # Get comprehensive market data for the symbol
            market_data = loop.run_until_complete(
                crypto_service.get_market_data(symbol)
            )
            
            # If market data is not available, try to get basic price data
            if not market_data:
                price_data = loop.run_until_complete(
                    crypto_service.get_crypto_price(symbol, 'binance')
                )
                if price_data:
                    market_data = {
                        'symbol': symbol,
                        'price': price_data.get('price', 0),
                        'change_24h': price_data.get('change_24h', 0),
                        'volume': price_data.get('volume', 0),
                        'market_cap': price_data.get('market_cap', 0),
                        'high_24h': price_data.get('high_24h', 0),
                        'low_24h': price_data.get('low_24h', 0)
                    }
        finally:
            loop.close()
        
        if market_data:
            return Response({
                'success': True,
                'data': market_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': f'Unable to fetch data for symbol: {symbol}'
            }, status=status.HTTP_404_NOT_FOUND)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching stock info: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_chart_data(request):
    """Get chart data for crypto visualization"""
    
    symbol = request.data.get('symbol', '').upper()
    days = request.data.get('days', 30)
    chart_type = request.data.get('chart_type', 'line')  # line, candlestick
    
    if not symbol:
        return Response({
            'success': False,
            'error': 'Symbol is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        crypto_service = CryptoDataService()
        
        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # Get historical data
            historical_data = loop.run_until_complete(
                crypto_service.get_historical_data(symbol, limit=days)
            )
            
            # Get current price data
            price_data = loop.run_until_complete(
                crypto_service.get_crypto_price(symbol)
            )
            
        finally:
            loop.close()
        
        if historical_data and 'error' not in historical_data:
            # Format data for chart visualization
            chart_data = {
                'symbol': symbol,
                'chart_type': chart_type,
                'current_price': price_data.get('price', 0) if price_data else 0,
                'change_24h': price_data.get('change_24h', 0) if price_data else 0,
                'historical_data': historical_data,
                'chart_config': {
                    'responsive': True,
                    'maintainAspectRatio': False,
                    'plugins': {
                        'legend': {
                            'display': True,
                            'position': 'top'
                        },
                        'title': {
                            'display': True,
                            'text': f'{symbol} Price Chart'
                        }
                    },
                    'scales': {
                        'x': {
                            'type': 'time',
                            'time': {
                                'unit': 'day'
                            }
                        },
                        'y': {
                            'beginAtZero': False
                        }
                    }
                }
            }
            
            return Response({
                'success': True,
                'data': chart_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': f'Unable to fetch chart data for {symbol}'
            }, status=status.HTTP_404_NOT_FOUND)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'An error occurred while fetching chart data: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)