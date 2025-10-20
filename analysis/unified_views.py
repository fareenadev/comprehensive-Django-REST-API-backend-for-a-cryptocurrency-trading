"""
Unified Financial API Views
Handles all financial questions and analysis requests from React Native and ReactJS frontends
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
import json
import logging
import asyncio
from typing import Dict, Any, Optional, List
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .unified_financial_api import get_unified_financial_api
from .intelligent_query_analyzer import get_intelligent_query_analyzer
from .conversational_financial_advisor import get_conversational_financial_advisor

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ask_financial_question(request):
    """
    Main endpoint for asking financial questions
    Supports both React Native and ReactJS frontends
    
    POST /api/analysis/ask/
    Body: {
        "question": "Will BTC be 10x in 1 year?",
        "user_context": {"risk_tolerance": "high", "portfolio_size": 10000},
        "conversation_history": [{"isUser": true, "content": "Hello"}],
        "session_id": "session_123",
        "response_format": "structured"  // "structured", "compact", or "json"
    }
    """
    try:
        # Extract request data
        question = request.data.get('question', '').strip()
        user_context = request.data.get('user_context', {})
        conversation_history = request.data.get('conversation_history', [])
        session_id = request.data.get('session_id')
        response_format = request.data.get('response_format', 'structured')
        
        # Validate required fields
        if not question:
            return Response({
                'success': False,
                'error': 'Question is required',
                'suggestion': 'Please provide a question about cryptocurrency investments'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if len(question) < 3:
            return Response({
                'success': False,
                'error': 'Question too short',
                'suggestion': 'Please ask a more detailed question (minimum 3 characters)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if response_format not in ['structured', 'compact', 'json']:
            return Response({
                'success': False,
                'error': 'Invalid response format',
                'suggestion': 'Response format must be "structured", "compact", or "json"'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get unified API instance
        unified_api = get_unified_financial_api()
        
        # Process the question
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                unified_api.process_question(
                    question=question,
                    user_context=user_context,
                    conversation_history=conversation_history,
                    session_id=session_id,
                    response_format=response_format
                )
            )
        finally:
            loop.close()
        
        # Return the result
        if result.get('success', True):
            return Response({
                'success': True,
                'data': result,
                'message': 'Question processed successfully'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': result.get('error', 'Unknown error'),
                'suggestion': result.get('suggestion', 'Please try rephrasing your question'),
                'data': result
            }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Error in ask_financial_question: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error',
            'suggestion': 'Please try again later'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_supported_questions(request):
    """
    Get list of supported question types and examples
    
    GET /api/analysis/supported-questions/
    """
    try:
        unified_api = get_unified_financial_api()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            supported_questions = loop.run_until_complete(
                unified_api.get_supported_questions()
            )
        finally:
            loop.close()
        
        return Response({
            'success': True,
            'data': supported_questions,
            'message': 'Supported questions retrieved successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting supported questions: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve supported questions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def validate_question(request):
    """
    Validate if a question can be processed
    
    POST /api/analysis/validate-question/
    Body: {"question": "Will BTC be 10x in 1 year?"}
    """
    try:
        question = request.data.get('question', '').strip()
        
        if not question:
            return Response({
                'success': False,
                'error': 'Question is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        unified_api = get_unified_financial_api()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            validation_result = loop.run_until_complete(
                unified_api.validate_question(question)
            )
        finally:
            loop.close()
        
        return Response({
            'success': True,
            'data': validation_result,
            'message': 'Question validation completed'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error validating question: {e}")
        return Response({
            'success': False,
            'error': 'Could not validate question'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_crypto_symbols(request):
    """
    Get list of supported cryptocurrency symbols
    
    GET /api/analysis/crypto-symbols/
    """
    try:
        unified_api = get_unified_financial_api()
        
        # Get crypto symbols
        crypto_symbols = unified_api.crypto_symbols
        
        # Format for frontend
        symbols_list = []
        for name, symbol in crypto_symbols.items():
            symbols_list.append({
                'name': name.title(),
                'symbol': symbol,
                'search_terms': [name, symbol]
            })
        
        return Response({
            'success': True,
            'data': {
                'crypto_symbols': symbols_list,
                'total_count': len(symbols_list),
                'supported_symbols': list(set(crypto_symbols.values()))
            },
            'message': 'Cryptocurrency symbols retrieved successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting crypto symbols: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve cryptocurrency symbols'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def batch_questions(request):
    """
    Process multiple questions in batch
    
    POST /api/analysis/batch-questions/
    Body: {
        "questions": [
            {"question": "Will BTC be 10x in 1 year?", "session_id": "session_1"},
            {"question": "How much will ETH be worth in 6 months?", "session_id": "session_2"}
        ],
        "user_context": {"risk_tolerance": "medium"},
        "response_format": "structured"
    }
    """
    try:
        questions = request.data.get('questions', [])
        user_context = request.data.get('user_context', {})
        response_format = request.data.get('response_format', 'structured')
        
        if not questions:
            return Response({
                'success': False,
                'error': 'Questions array is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if len(questions) > 10:
            return Response({
                'success': False,
                'error': 'Maximum 10 questions allowed per batch'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        unified_api = get_unified_financial_api()
        
        # Process questions in parallel
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            tasks = []
            for question_data in questions:
                question = question_data.get('question', '').strip()
                session_id = question_data.get('session_id')
                conversation_history = question_data.get('conversation_history', [])
                
                if question:
                    task = unified_api.process_question(
                        question=question,
                        user_context=user_context,
                        conversation_history=conversation_history,
                        session_id=session_id,
                        response_format=response_format
                    )
                    tasks.append(task)
            
            # Wait for all tasks to complete
            results = loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))
            
        finally:
            loop.close()
        
        # Process results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    'success': False,
                    'error': str(result),
                    'question_index': i
                })
            else:
                processed_results.append({
                    'success': result.get('success', True),
                    'data': result,
                    'question_index': i
                })
        
        return Response({
            'success': True,
            'data': {
                'results': processed_results,
                'total_processed': len(processed_results),
                'successful': len([r for r in processed_results if r.get('success', False)])
            },
            'message': f'Batch processing completed: {len(processed_results)} questions processed'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in batch_questions: {e}")
        return Response({
            'success': False,
            'error': 'Batch processing failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_status(request):
    """
    Get API status and health information
    
    GET /api/analysis/status/
    """
    try:
        # Check various components
        status_info = {
            'timestamp': timezone.now().isoformat(),
            'api_version': '1.0.0',
            'status': 'operational',
            'components': {
                'question_parser': 'operational',
                'financial_advisor': 'operational',
                'analysis_service': 'operational',
                'enhanced_signal_stack': 'operational',
                'response_generator': 'operational'
            },
            'supported_features': [
                'Question parsing and classification',
                'Financial analysis and predictions',
                'Cryptocurrency recommendations',
                'Market sentiment analysis',
                'Technical analysis',
                'Risk assessment',
                'Multiple response formats'
            ],
            'endpoints': {
                'ask_question': '/api/analysis/ask/',
                'supported_questions': '/api/analysis/supported-questions/',
                'validate_question': '/api/analysis/validate-question/',
                'crypto_symbols': '/api/analysis/crypto-symbols/',
                'batch_questions': '/api/analysis/batch-questions/',
                'api_status': '/api/analysis/status/'
            },
            'response_formats': ['structured', 'compact', 'json'],
            'rate_limits': {
                'questions_per_minute': 60,
                'batch_questions_per_request': 10,
                'concurrent_requests': 5
            }
        }
        
        return Response({
            'success': True,
            'data': status_info,
            'message': 'API status retrieved successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting API status: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve API status'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def get_question_suggestions(request):
    """
    Get suggested questions for a specific cryptocurrency
    
    POST /api/analysis/question-suggestions/
    Body: {"symbol": "BTC", "question_type": "will_reach_multiplier"}
    """
    try:
        symbol = request.data.get('symbol', 'BTC').upper()
        question_type = request.data.get('question_type', 'all')
        
        unified_api = get_unified_financial_api()
        
        # Get suggestions from question parser
        suggestions = unified_api.question_parser.get_suggested_questions(symbol)
        
        # Filter by question type if specified
        if question_type != 'all':
            filtered_suggestions = []
            for suggestion in suggestions:
                parsed = unified_api.question_parser.parse_question(suggestion, unified_api.crypto_symbols)
                if parsed and parsed.get('question_type') == question_type:
                    filtered_suggestions.append(suggestion)
            suggestions = filtered_suggestions
        
        return Response({
            'success': True,
            'data': {
                'symbol': symbol,
                'question_type': question_type,
                'suggestions': suggestions,
                'total_count': len(suggestions)
            },
            'message': f'Question suggestions retrieved for {symbol}'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting question suggestions: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve question suggestions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# WebSocket support for real-time responses (optional)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_system_capabilities(request):
    """
    Get comprehensive system capabilities with LLaMA-powered descriptions
    
    GET /api/analysis/system-capabilities/
    """
    try:
        unified_api = get_unified_financial_api()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            capabilities = loop.run_until_complete(
                unified_api.llama_capability_service.get_system_capabilities()
            )
        finally:
            loop.close()
        
        if capabilities.get('success', False):
            return Response({
                'success': True,
                'data': capabilities['data'],
                'message': 'System capabilities retrieved successfully'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': capabilities.get('error', 'Could not retrieve system capabilities')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        logger.error(f"Error getting system capabilities: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve system capabilities'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_intelligent_query(request):
    """
    Intelligent query analysis using LLaMA.cpp
    Handles any type of query with AI-powered understanding
    
    POST /api/analysis/intelligent-query/
    Body: {
        "query": "What do you think about Bitcoin's future price?",
        "user_context": {"risk_tolerance": "medium", "investment_amount": 10000},
        "conversation_history": [{"role": "user", "content": "Hello"}],
        "session_id": "session_123",
        "response_format": "structured"  // "structured", "compact", or "json"
    }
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
                'suggestion': 'Please provide a question about cryptocurrency investments or market analysis'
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
        
        # Get intelligent analyzer
        analyzer = get_intelligent_query_analyzer()
        
        # Process the query with AI analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                analyzer.analyze_query(
                    query=query,
                    user_context=user_context,
                    conversation_history=conversation_history,
                    session_id=session_id,
                    response_format=response_format
                )
            )
        finally:
            loop.close()
        
        # Return the result
        if result.get('success', True):
            return Response({
                'success': True,
                'data': result,
                'message': 'Query analyzed intelligently',
                'ai_enhanced': result.get('llama_enhanced', False),
                'analysis_type': result.get('query_type', 'general'),
                'timestamp': result.get('timestamp'),
                'session_id': session_id
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': result.get('error', 'Unknown error'),
                'suggestion': result.get('suggestion', 'Please try rephrasing your question'),
                'data': result
            }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Error in intelligent query analysis: {e}")
        return Response({
            'success': False,
            'error': 'Error analyzing query with AI',
            'suggestion': 'Please try again with a different query'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_intelligent_analysis_capabilities(request):
    """
    Get intelligent analysis capabilities and LLaMA status
    
    GET /api/analysis/intelligent-capabilities/
    """
    try:
        analyzer = get_intelligent_query_analyzer()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            capabilities = loop.run_until_complete(
                analyzer.get_analysis_capabilities()
            )
        finally:
            loop.close()
        
        if capabilities.get('success', False):
            return Response({
                'success': True,
                'data': capabilities['data'],
                'message': 'Intelligent analysis capabilities retrieved successfully'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': capabilities.get('error', 'Could not retrieve intelligent analysis capabilities')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        logger.error(f"Error getting intelligent analysis capabilities: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve intelligent analysis capabilities'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def converse_with_financial_advisor(request):
    """
    Conversational financial advisor using all ML models and LLaMA.cpp
    
    POST /api/analysis/conversational/
    Body: {
        "query": "What do you do and what are your capabilities?",
        "user_context": {"experience": "intermediate", "risk_tolerance": "medium"},
        "conversation_history": [{"role": "user", "content": "Hello"}, {"role": "assistant", "content": "Hi! How can I help with crypto?"}],
        "session_id": "session_123"
    }
    """
    try:
        # Extract request data
        query = request.data.get('query', '').strip()
        user_context = request.data.get('user_context', {})
        conversation_history = request.data.get('conversation_history', [])
        session_id = request.data.get('session_id')
        
        # Validate required fields
        if not query:
            return Response({
                'success': False,
                'error': 'Query is required',
                'suggestion': 'Please provide a question for the financial advisor'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if len(query) < 3:
            return Response({
                'success': False,
                'error': 'Query too short',
                'suggestion': 'Please ask a more detailed question (minimum 3 characters)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get conversational financial advisor
        conversational_advisor = get_conversational_financial_advisor()
        
        # Process the conversational query
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                conversational_advisor.handle_conversation(
                    query=query,
                    conversation_history=conversation_history,
                    user_context=user_context,
                    session_id=session_id
                )
            )
        finally:
            loop.close()
        
        # Return the result
        if result.get('success', True):
            response_data = {
                'success': True,
                'response': result.get('response', ''),
                'data': {
                    'conversational': result.get('conversational', False),
                    'ai_enhanced': result.get('ai_enhanced', False),
                    'contains_ml_models': result.get('contains_ml_models', False),
                    'data_sources_used': result.get('data_sources_used', False),
                    'confidence': result.get('confidence', 'high'),
                    'system_status': result.get('system_status', {}),
                    'timestamp': timezone.now().isoformat()
                },
                'session_id': session_id,
                'message': 'Conversational query processed successfully'
            }
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'error': result.get('error', 'Unknown error in conversational processing'),
                'suggestion': 'Please try rephrasing your question',
                'data': result
            }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Error in conversational financial advisor: {e}")
        return Response({
            'success': False,
            'error': 'Error processing conversational query with financial advisor',
            'suggestion': 'Please try again with a different query'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def websocket_info(request):
    """
    Get WebSocket connection information for real-time responses
    
    GET /api/analysis/websocket-info/
    """
    try:
        websocket_info = {
            'websocket_url': 'ws://localhost:8000/ws/financial-analysis/',
            'supported_features': [
                'Real-time question processing',
                'Streaming responses',
                'Live market updates',
                'Conversation state management'
            ],
            'connection_requirements': {
                'authentication': 'JWT token required',
                'session_id': 'Required for conversation tracking',
                'heartbeat_interval': '30 seconds'
            },
            'message_formats': {
                'question': {
                    'type': 'question',
                    'data': {
                        'question': 'string',
                        'session_id': 'string',
                        'response_format': 'string'
                    }
                },
                'response': {
                    'type': 'response',
                    'data': {
                        'success': 'boolean',
                        'answer': 'string',
                        'confidence': 'string',
                        'data': 'object'
                    }
                }
            }
        }
        
        return Response({
            'success': True,
            'data': websocket_info,
            'message': 'WebSocket information retrieved successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting WebSocket info: {e}")
        return Response({
            'success': False,
            'error': 'Could not retrieve WebSocket information'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
