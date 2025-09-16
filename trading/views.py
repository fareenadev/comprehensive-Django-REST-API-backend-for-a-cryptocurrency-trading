"""
Views for trading app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db import models, transaction
from .models import (
    Trade, Portfolio, Watchlist, TradingSession, 
    TradingStrategy, Transaction
)
from .serializers import (
    TradeSerializer, PortfolioSerializer, WatchlistSerializer,
    TradingSessionSerializer, TradingStrategySerializer, TransactionSerializer,
    TradeRequestSerializer, PortfolioSummarySerializer
)


class TradeListCreateView(generics.ListCreateAPIView):
    """List and create trades"""
    
    serializer_class = TradeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Trade.objects.filter(user=self.request.user)


class TradeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Trade detail view"""
    
    serializer_class = TradeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Trade.objects.filter(user=self.request.user)


class PortfolioListView(generics.ListAPIView):
    """List user portfolio"""
    
    serializer_class = PortfolioSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Portfolio.objects.filter(user=self.request.user)


class WatchlistListCreateView(generics.ListCreateAPIView):
    """List and create watchlist items"""
    
    serializer_class = WatchlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)


class WatchlistDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Watchlist detail view"""
    
    serializer_class = WatchlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)


class TradingSessionListCreateView(generics.ListCreateAPIView):
    """List and create trading sessions"""
    
    serializer_class = TradingSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return TradingSession.objects.filter(user=self.request.user)


class TradingSessionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Trading session detail view"""
    
    serializer_class = TradingSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return TradingSession.objects.filter(user=self.request.user)


class TradingStrategyListCreateView(generics.ListCreateAPIView):
    """List and create trading strategies"""
    
    serializer_class = TradingStrategySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return TradingStrategy.objects.filter(user=self.request.user)


class TradingStrategyDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Trading strategy detail view"""
    
    serializer_class = TradingStrategySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return TradingStrategy.objects.filter(user=self.request.user)


class TransactionListView(generics.ListAPIView):
    """List user transactions"""
    
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)


class TransactionDetailView(generics.RetrieveAPIView):
    """Transaction detail view"""
    
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def execute_trade(request):
    """Execute a trade"""
    
    serializer = TradeRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        with transaction.atomic():
            user = request.user
            data = serializer.validated_data
            
            # Check if user has sufficient balance for buy orders
            if data['trade_type'] == 'buy':
                total_cost = data['amount'] * data['price']
                if user.trading_balance < total_cost:
                    return Response({
                        'success': False,
                        'error': 'Insufficient balance'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            # Create trade
            trade = Trade.objects.create(
                user=user,
                cryptocurrency_id=data['cryptocurrency_id'],
                trade_type=data['trade_type'],
                amount=data['amount'],
                price=data['price'],
                total_amount=data['amount'] * data['price'],
                notes=data.get('notes', '')
            )
            
            # Update user balance
            if data['trade_type'] == 'buy':
                user.trading_balance -= trade.total_amount
            else:  # sell
                user.trading_balance += trade.total_amount
            
            user.save()
            
            # Update portfolio
            portfolio, created = Portfolio.objects.get_or_create(
                user=user,
                cryptocurrency_id=data['cryptocurrency_id']
            )
            
            if data['trade_type'] == 'buy':
                # Calculate new average buy price
                total_invested = portfolio.total_invested + trade.total_amount
                total_amount = portfolio.amount + data['amount']
                portfolio.average_buy_price = total_invested / total_amount
                portfolio.amount = total_amount
                portfolio.total_invested = total_invested
            else:  # sell
                portfolio.amount -= data['amount']
                portfolio.total_invested -= trade.total_amount
            
            portfolio.save()
            
            return Response({
                'success': True,
                'message': 'Trade executed successfully',
                'data': TradeSerializer(trade).data
            }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error executing trade: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def portfolio_summary(request):
    """Get portfolio summary"""
    
    try:
        user = request.user
        portfolio_items = Portfolio.objects.filter(user=user)
        
        total_value = portfolio_items.aggregate(
            total=models.Sum('current_value')
        )['total'] or 0
        
        total_invested = portfolio_items.aggregate(
            total=models.Sum('total_invested')
        )['total'] or 0
        
        total_profit_loss = total_value - total_invested
        total_profit_loss_percentage = (total_profit_loss / total_invested * 100) if total_invested > 0 else 0
        
        top_holdings = portfolio_items.order_by('-current_value')[:5]
        
        summary_data = {
            'total_value': float(total_value),
            'total_invested': float(total_invested),
            'total_profit_loss': float(total_profit_loss),
            'total_profit_loss_percentage': float(total_profit_loss_percentage),
            'holdings_count': portfolio_items.count(),
            'top_holdings': PortfolioSerializer(top_holdings, many=True).data
        }
        
        return Response({
            'success': True,
            'data': summary_data
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error getting portfolio summary: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def deposit_funds(request):
    """Deposit funds to user account"""
    
    try:
        amount = float(request.data.get('amount', 0))
        if amount <= 0:
            return Response({
                'success': False,
                'error': 'Invalid amount'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        
        # Create transaction record
        transaction_record = Transaction.objects.create(
            user=user,
            transaction_type='deposit',
            amount=amount,
            status='completed',
            description=f'Deposit of ${amount}'
        )
        
        # Update user balance
        user.trading_balance += amount
        user.save()
        
        return Response({
            'success': True,
            'message': 'Funds deposited successfully',
            'data': {
                'new_balance': float(user.trading_balance),
                'transaction': TransactionSerializer(transaction_record).data
            }
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error depositing funds: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def withdraw_funds(request):
    """Withdraw funds from user account"""
    
    try:
        amount = float(request.data.get('amount', 0))
        if amount <= 0:
            return Response({
                'success': False,
                'error': 'Invalid amount'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        
        # Check if user has sufficient balance
        if user.trading_balance < amount:
            return Response({
                'success': False,
                'error': 'Insufficient balance'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create transaction record
        transaction_record = Transaction.objects.create(
            user=user,
            transaction_type='withdrawal',
            amount=amount,
            status='completed',
            description=f'Withdrawal of ${amount}'
        )
        
        # Update user balance
        user.trading_balance -= amount
        user.save()
        
        return Response({
            'success': True,
            'message': 'Funds withdrawn successfully',
            'data': {
                'new_balance': float(user.trading_balance),
                'transaction': TransactionSerializer(transaction_record).data
            }
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error withdrawing funds: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)