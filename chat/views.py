"""
Views for chat app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import ChatSession, ChatMessage, ChatTemplate
from .serializers import (
    ChatSessionSerializer, ChatSessionListSerializer, ChatSessionCreateSerializer,
    ChatMessageSerializer, ChatMessageCreateSerializer, ChatTemplateSerializer,
    ChatRequestSerializer
)


class ChatSessionListCreateView(generics.ListCreateAPIView):
    """List and create chat sessions"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ChatSessionCreateSerializer
        return ChatSessionListSerializer
    
    def get_queryset(self):
        return ChatSession.objects.filter(
            user=self.request.user,
            is_active=True
        ).order_by('-updated_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ChatSessionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a chat session"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ChatSessionSerializer
    
    def get_queryset(self):
        return ChatSession.objects.filter(
            user=self.request.user,
            is_active=True
        )
    
    def perform_destroy(self, instance):
        # Soft delete - mark as inactive instead of hard delete
        instance.is_active = False
        instance.save()


class ChatMessageListCreateView(generics.ListCreateAPIView):
    """List and create chat messages for a session"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ChatMessageCreateSerializer
        return ChatMessageSerializer
    
    def get_queryset(self):
        session_id = self.kwargs.get('session_id')
        session = get_object_or_404(
            ChatSession,
            id=session_id,
            user=self.request.user,
            is_active=True
        )
        return ChatMessage.objects.filter(session=session).order_by('created_at')
    
    def perform_create(self, serializer):
        session_id = self.kwargs.get('session_id')
        session = get_object_or_404(
            ChatSession,
            id=session_id,
            user=self.request.user,
            is_active=True
        )
        serializer.save(session=session)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def chat_sessions_list(request):
    """Get all chat sessions for the authenticated user"""
    sessions = ChatSession.objects.filter(
        user=request.user,
        is_active=True
    ).order_by('-updated_at')
    
    serializer = ChatSessionListSerializer(sessions, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_chat_session(request):
    """Create a new chat session"""
    serializer = ChatSessionCreateSerializer(data=request.data)
    if serializer.is_valid():
        session = serializer.save(user=request.user)
        return Response({
            'success': True,
            'data': ChatSessionSerializer(session).data
        }, status=status.HTTP_201_CREATED)
    return Response({
        'success': False,
        'error': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_chat_session(request, session_id):
    """Get a specific chat session with messages"""
    try:
        session = ChatSession.objects.get(
            id=session_id,
            user=request.user,
            is_active=True
        )
        serializer = ChatSessionSerializer(session)
        return Response({
            'success': True,
            'data': serializer.data
        })
    except ChatSession.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Chat session not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_chat_session(request, session_id):
    """Delete a chat session (soft delete)"""
    try:
        session = ChatSession.objects.get(
            id=session_id,
            user=request.user,
            is_active=True
        )
        session.is_active = False
        session.save()
        return Response({
            'success': True,
            'message': 'Chat session deleted successfully'
        })
    except ChatSession.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Chat session not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_message(request):
    """Send a message and get AI response"""
    serializer = ChatRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    message = data['message']
    session_id = data.get('session_id')
    symbol = data.get('symbol', '')
    analysis_type = data.get('analysis_type', 'general')
    
    # Get or create chat session
    if session_id:
        try:
            session = ChatSession.objects.get(
                id=session_id,
                user=request.user,
                is_active=True
            )
        except ChatSession.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Chat session not found'
            }, status=status.HTTP_404_NOT_FOUND)
    else:
        # Create new session
        session = ChatSession.objects.create(
            user=request.user,
            title=message[:50] + '...' if len(message) > 50 else message
        )
    
    # Save user message
    user_message = ChatMessage.objects.create(
        session=session,
        message_type='user',
        content=message
    )
    
    # Generate AI response (placeholder for now)
    ai_response = generate_ai_response(message, symbol, analysis_type)
    
    # Save AI response
    ai_message = ChatMessage.objects.create(
        session=session,
        message_type='assistant',
        content=ai_response['content'],
        analysis_data=ai_response.get('analysis_data'),
        trading_suggestions=ai_response.get('trading_suggestions'),
        price_data=ai_response.get('price_data')
    )
    
    return Response({
        'success': True,
        'data': {
            'session_id': session.id,
            'user_message': ChatMessageSerializer(user_message).data,
            'ai_response': ChatMessageSerializer(ai_message).data
        }
    })


def generate_ai_response(message, symbol='', analysis_type='general'):
    """Generate AI response based on user message"""
    # This is a placeholder implementation
    # In a real application, you would integrate with an AI service like OpenAI, Grok, etc.
    
    message_lower = message.lower()
    
    if 'price' in message_lower and symbol:
        return {
            'content': f"Here's the current price information for {symbol.upper()}: The current price is $50,000 with a 24h change of +2.5%. Would you like me to provide more detailed analysis?",
            'price_data': {
                'symbol': symbol.upper(),
                'price': 50000,
                'change_24h': 2.5,
                'volume': 1000000
            }
        }
    elif 'analysis' in message_lower:
        return {
            'content': "Based on the current market conditions, I recommend a cautious approach. The technical indicators suggest a potential upward trend, but market volatility remains high.",
            'analysis_data': {
                'trend': 'bullish',
                'confidence': 0.75,
                'indicators': ['RSI', 'MACD', 'Moving Average']
            },
            'trading_suggestions': [
                'Consider a small position size',
                'Set stop-loss at 5% below entry',
                'Monitor for breakout above resistance'
            ]
        }
    elif 'buy' in message_lower or 'sell' in message_lower:
        return {
            'content': "I understand you're interested in trading. Please note that I can provide analysis and suggestions, but all trading decisions should be made carefully. Would you like me to analyze a specific cryptocurrency or provide general market insights?",
            'trading_suggestions': [
                'Always do your own research',
                'Start with small position sizes',
                'Use proper risk management',
                'Consider market conditions'
            ]
        }
    else:
        return {
            'content': f"Thank you for your message: '{message}'. I'm here to help with cryptocurrency analysis, trading insights, and market information. How can I assist you today?"
        }


class ChatTemplateListView(generics.ListAPIView):
    """List available chat templates"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ChatTemplateSerializer
    queryset = ChatTemplate.objects.filter(is_active=True)