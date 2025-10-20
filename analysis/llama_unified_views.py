"""
LLaMA-Powered Unified Financial API Views
Single endpoint that uses LLaMA.cpp to understand and route any financial query
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import json
import logging
import asyncio
from typing import Dict, Any, Optional, List
from django.utils import timezone

from .llama_query_router import get_llama_query_router

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def unified_financial_chat(request):
    """
    Single unified endpoint for all financial queries using LLaMA.cpp
    
    POST /api/analysis/chat/
    Body: {
        "query": "What are your capabilities?",
        "user_context": {"risk_tolerance": "high", "portfolio_size": 10000},
        "conversation_history": [{"isUser": true, "content": "Hello"}],
        "session_id": "session_123",
        "response_format": "structured"  // "structured", "compact", or "json"
    }
    
    This endpoint can handle ANY type of financial query:
    - "What are your capabilities?"
    - "Give me 3 volatile crypto coins"
    - "What's the price of BTC?"
    - "Will ETH reach $5000 in 6 months?"
    - "Should I buy Bitcoin now?"
    - "Analyze the crypto market"
    - "Give me investment recommendations"
    - And much more...
    """
    try:
        # Extract request data
        query = request.data.get('query', '').strip()
        user_context = request.data.get('user_context', {})
        conversation_history = request.data.get('conversation_history', [])
        session_id = request.data.get('session_id')
        response_format = request.data.get('response_format', 'structured')
        
        # Validate required fields
        if not query:
            return Response({
                'success': False,
                'error': 'Query is required',
                'suggestion': 'Please provide a question about cryptocurrency investments'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if len(query) < 3:
            return Response({
                'success': False,
                'error': 'Query too short',
                'suggestion': 'Please ask a more detailed question (minimum 3 characters)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if response_format not in ['structured', 'compact', 'json']:
            return Response({
                'success': False,
                'error': 'Invalid response format',
                'suggestion': 'Response format must be "structured", "compact", or "json"'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get LLaMA query router
        query_router = get_llama_query_router()
        
        # Process the query using LLaMA-powered routing
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                query_router.route_query(
                    query=query,
                    user_context=user_context,
                    conversation_history=conversation_history
                )
            )
        finally:
            loop.close()
        
        # Format response based on requested format
        if response_format == 'compact':
            result = _format_compact_response(result)
        elif response_format == 'json':
            result = _format_json_response(result)
        
        # Return the result
        if result.get('success', True):
            return Response({
                'success': True,
                'data': result,
                'message': 'Query processed successfully',
                'session_id': session_id,
                'timestamp': timezone.now().isoformat()
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': result.get('error', 'Unknown error'),
                'suggestion': result.get('suggestion', 'Please try rephrasing your question'),
                'data': result,
                'session_id': session_id
            }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Error in unified_financial_chat: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error',
            'suggestion': 'Please try again later'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_llama_status(request):
    """
    Get LLaMA.cpp server status and capabilities
    
    GET /api/analysis/llama-status/
    """
    try:
        query_router = get_llama_query_router()
        
        # Get LLaMA server status
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            llama_status = loop.run_until_complete(
                query_router.llama_service.get_server_status()
            )
        finally:
            loop.close()
        
        # Get system capabilities
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            capabilities = loop.run_until_complete(
                query_router.capability_service.get_system_capabilities()
            )
        finally:
            loop.close()
        
        status_info = {
            'llama_server': llama_status,
            'system_capabilities': capabilities.get('data', {}) if capabilities.get('success') else {},
            'query_router': {
                'available': True,
                'supported_query_types': [
                    'capabilities',
                    'price',
                    'prediction', 
                    'recommendation',
                    'analysis',
                    'general'
                ],
                'features': [
                    'LLaMA.cpp query understanding',
                    'Intelligent query routing',
                    'Multi-format responses',
                    'Context-aware analysis',
                    'Real-time market data integration'
                ]
            },
            'timestamp': timezone.now().isoformat()
        }
        
        return Response({
            'success': True,
            'data': status_info,
            'message': 'LLaMA status retrieved successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting LLaMA status: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve LLaMA status'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def test_query_understanding(request):
    """
    Test LLaMA query understanding and routing
    
    POST /api/analysis/test-query/
    Body: {"query": "What are your capabilities?"}
    """
    try:
        query = request.data.get('query', '').strip()
        
        if not query:
            return Response({
                'success': False,
                'error': 'Query is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        query_router = get_llama_query_router()
        
        # Test query analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            analysis_result = loop.run_until_complete(
                query_router.analyze_query(query)
            )
        finally:
            loop.close()
        
        return Response({
            'success': True,
            'data': {
                'query': query,
                'analysis': analysis_result,
                'routing_confidence': analysis_result.get('confidence', 0.0),
                'method': analysis_result.get('method', 'unknown')
            },
            'message': 'Query analysis completed'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error testing query understanding: {e}")
        return Response({
            'success': False,
            'error': 'Could not analyze query'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_supported_queries(request):
    """
    Get examples of supported query types
    
    GET /api/analysis/supported-queries/
    """
    try:
        supported_queries = {
            'capabilities': {
                'description': 'Ask about system capabilities and features',
                'examples': [
                    'What are your capabilities?',
                    'What can you do?',
                    'Help me understand your features',
                    'Show me what you can analyze'
                ]
            },
            'price': {
                'description': 'Get current cryptocurrency prices',
                'examples': [
                    'What is the price of BTC?',
                    'How much is ETH worth?',
                    'Show me ADA price',
                    'Current price of Bitcoin'
                ]
            },
            'prediction': {
                'description': 'Get price predictions and forecasts',
                'examples': [
                    'Will BTC be 10x in 1 year?',
                    'How much will ETH be worth in 6 months?',
                    'Predict SOL price in 30 days',
                    'Can ADA reach $2 in 3 months?'
                ]
            },
            'recommendation': {
                'description': 'Get investment recommendations',
                'examples': [
                    'What crypto should I buy?',
                    'Best crypto for 10x returns?',
                    'Which cryptocurrency to invest in?',
                    'Give me 3 volatile crypto coins',
                    'Recommend me some altcoins'
                ]
            },
            'analysis': {
                'description': 'Get market analysis and insights',
                'examples': [
                    'Analyze the crypto market',
                    'How is Bitcoin performing?',
                    'Is ETH overbought?',
                    'Market sentiment for BTC',
                    'Technical analysis of ADA'
                ]
            },
            'general': {
                'description': 'General cryptocurrency questions',
                'examples': [
                    'Is BTC a good investment?',
                    'Should I buy ETH now?',
                    'What is DeFi?',
                    'Explain blockchain technology',
                    'How does cryptocurrency work?'
                ]
            }
        }
        
        return Response({
            'success': True,
            'data': {
                'supported_query_types': supported_queries,
                'total_types': len(supported_queries),
                'llama_enhanced': True,
                'features': [
                    'Natural language understanding',
                    'Intelligent query routing',
                    'Context-aware responses',
                    'Multi-format output',
                    'Real-time data integration'
                ]
            },
            'message': 'Supported queries retrieved successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting supported queries: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve supported queries'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _format_compact_response(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format response in compact format
    """
    if not result.get('success', True):
        return result
    
    # Extract key information for compact format
    answer = result.get('answer', '')
    confidence = result.get('confidence', 'medium')
    question_type = result.get('question_type', 'general')
    
    # Create compact answer
    compact_answer = f"**{question_type.title()}**: {answer[:200]}{'...' if len(answer) > 200 else ''}"
    
    return {
        'success': True,
        'answer': compact_answer,
        'confidence': confidence,
        'question_type': question_type,
        'data': result.get('data', {}),
        'format': 'compact'
    }


def _format_json_response(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format response in JSON format
    """
    if not result.get('success', True):
        return result
    
    # Extract structured data
    json_data = {
        'answer': result.get('answer', ''),
        'confidence': result.get('confidence', 'medium'),
        'question_type': result.get('question_type', 'general'),
        'data': result.get('data', {}),
        'recommendations': result.get('recommendations', []),
        'disclaimer': result.get('disclaimer', ''),
        'format': 'json',
        'timestamp': timezone.now().isoformat()
    }
    
    return {
        'success': True,
        'json_data': json_data
    }

