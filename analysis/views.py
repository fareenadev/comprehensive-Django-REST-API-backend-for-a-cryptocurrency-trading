"""
API Views for Trading Analysis
Implements /history, /potential, and /explain endpoints
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, permissions
import logging
import asyncio
from typing import Dict, Any

from .analysis_service import TradingAnalysisService
from .models import OHLCVData, TechnicalIndicators, MarketMetrics, PredictionResult, MarketSentiment, MarketExplanation
from .simple_model_cache import get_model_cache

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def history_analysis(request):
    """
    /history BTC 90d → OHLCV, returns, volatility, drawdowns, top stats
    """
    try:
        # Get parameters
        symbol = request.GET.get('symbol', '').upper()
        days = int(request.GET.get('days', 90))
        
        if not symbol:
            return Response({
                'success': False,
                'error': 'Symbol parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if days < 1 or days > 365:
            return Response({
                'success': False,
                'error': 'Days must be between 1 and 365'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Initialize analysis service
        analysis_service = TradingAnalysisService()
        
        # Run async analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                analysis_service.get_history_analysis(symbol, days)
            )
        finally:
            loop.close()
        
        if 'error' in result:
            return Response({
                'success': False,
                'error': result['error']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': True,
            'data': result
        }, status=status.HTTP_200_OK)
        
    except ValueError as e:
        return Response({
            'success': False,
            'error': f'Invalid parameter: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Error in history analysis: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def potential_analysis(request):
    """
    /potential BTC 30d → "Expected return + confidence bands," probability of ≥+10%, ≥+50%, and tail-risk (≤-20%)
    """
    try:
        # Get parameters
        symbol = request.GET.get('symbol', '').upper()
        days = int(request.GET.get('days', 30))
        
        if not symbol:
            return Response({
                'success': False,
                'error': 'Symbol parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if days < 1 or days > 90:
            return Response({
                'success': False,
                'error': 'Days must be between 1 and 90 for predictions'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Initialize analysis service
        analysis_service = TradingAnalysisService()
        
        # Run async analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                analysis_service.get_potential_analysis(symbol, days)
            )
        finally:
            loop.close()
        
        if 'error' in result:
            return Response({
                'success': False,
                'error': result['error']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': True,
            'data': result
        }, status=status.HTTP_200_OK)
        
    except ValueError as e:
        return Response({
            'success': False,
            'error': f'Invalid parameter: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Error in potential analysis: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def explain_analysis(request):
    """
    /explain BTC 30d → Short, plain-English drivers: trend, momentum, funding, sentiment, on-chain (if available)
    """
    try:
        # Get parameters
        symbol = request.GET.get('symbol', '').upper()
        days = int(request.GET.get('days', 30))
        
        if not symbol:
            return Response({
                'success': False,
                'error': 'Symbol parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if days < 1 or days > 90:
            return Response({
                'success': False,
                'error': 'Days must be between 1 and 90'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Initialize analysis service
        analysis_service = TradingAnalysisService()
        
        # Run async analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                analysis_service.get_explanation_analysis(symbol, days)
            )
        finally:
            loop.close()
        
        if 'error' in result:
            return Response({
                'success': False,
                'error': result['error']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': True,
            'data': result
        }, status=status.HTTP_200_OK)
        
    except ValueError as e:
        return Response({
            'success': False,
            'error': f'Invalid parameter: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Error in explain analysis: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analysis_status(request):
    """
    Get status of analysis system and available models
    """
    try:
        from .ml_models import XGBOOST_AVAILABLE, LIGHTGBM_AVAILABLE, SKLEARN_AVAILABLE
        from .sentiment_analysis import TRANSFORMERS_AVAILABLE, FEEDPARSER_AVAILABLE
        
        status_info = {
            'system_status': 'operational',
            'ml_models': {
                'xgboost': XGBOOST_AVAILABLE,
                'lightgbm': LIGHTGBM_AVAILABLE,
                'sklearn': SKLEARN_AVAILABLE,
            },
            'sentiment_analysis': {
                'transformers': TRANSFORMERS_AVAILABLE,
                'feedparser': FEEDPARSER_AVAILABLE,
            },
            'endpoints': {
                'history': '/api/analysis/history/',
                'potential': '/api/analysis/potential/',
                'explain': '/api/analysis/explain/',
            },
            'supported_symbols': [
                'BTC', 'ETH', 'ADA', 'DOT', 'LINK', 'LTC', 'XRP', 'BCH', 
                'BNB', 'SOL', 'MATIC', 'AVAX', 'ATOM', 'ALGO', 'VET', 
                'FIL', 'TRX', 'XLM', 'EOS', 'DOGE', 'SHIB'
            ],
            'timestamp': '2024-01-15T00:00:00Z'
        }
        
        return Response({
            'success': True,
            'data': status_info
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting analysis status: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def train_model(request):
    """
    Train a new prediction model for a specific symbol
    """
    try:
        symbol = request.data.get('symbol', '').upper()
        model_type = request.data.get('model_type', 'xgboost')
        target_horizon = int(request.data.get('target_horizon', 30))
        
        if not symbol:
            return Response({
                'success': False,
                'error': 'Symbol parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if model_type not in ['xgboost', 'lightgbm', 'catboost']:
            return Response({
                'success': False,
                'error': 'Model type must be xgboost, lightgbm, or catboost'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Initialize analysis service
        analysis_service = TradingAnalysisService()
        
        # Get historical data for training
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            historical_data = loop.run_until_complete(
                analysis_service._get_historical_data(symbol, 365)  # Use 1 year of data
            )
        finally:
            loop.close()
        
        if not historical_data or 'error' in historical_data:
            return Response({
                'success': False,
                'error': f'Could not fetch historical data for {symbol}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Convert to DataFrame and train
        import pandas as pd
        df = pd.DataFrame(historical_data['data'])
        
        if len(df) < 100:
            return Response({
                'success': False,
                'error': 'Insufficient historical data for training'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Train model
        from .ml_models import TradingPredictor
        predictor = TradingPredictor(model_type=model_type)
        
        features_df, targets = predictor.prepare_features(df, target_horizon)
        performance = predictor.train_model(features_df, targets)
        
        if 'error' in performance:
            return Response({
                'success': False,
                'error': f'Training failed: {performance["error"]}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Save model
        model_name = f"{symbol}_{model_type}_{target_horizon}d"
        saved = predictor.save_model(model_name)
        
        return Response({
            'success': True,
            'data': {
                'model_name': model_name,
                'performance': performance,
                'saved': saved,
                'symbol': symbol,
                'model_type': model_type,
                'target_horizon': target_horizon,
                'training_samples': len(features_df),
                'features_count': len(features_df.columns)
            }
        }, status=status.HTTP_200_OK)
        
    except ValueError as e:
        return Response({
            'success': False,
            'error': f'Invalid parameter: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Error training model: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def model_performance(request):
    """
    Get performance metrics for trained models
    """
    try:
        symbol = request.GET.get('symbol', '').upper()
        
        # This would query the database for model performance
        # For now, return mock data
        
        performance_data = {
            'models': [
                {
                    'symbol': symbol or 'BTC',
                    'model_type': 'xgboost',
                    'target_horizon': 30,
                    'mae': 0.05,
                    'rmse': 0.08,
                    'r2_score': 0.65,
                    'calibration_score': 0.78,
                    'sharpe_ratio': 1.2,
                    'last_updated': '2024-01-15T00:00:00Z'
                }
            ],
            'overall_performance': {
                'best_model': 'xgboost',
                'avg_mae': 0.05,
                'avg_r2': 0.65,
                'models_trained': 1
            }
        }
        
        return Response({
            'success': True,
            'data': performance_data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting model performance: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def financial_advisor(request):
    """
    Financial advisor endpoint for natural language questions
    """
    try:
        question = request.data.get('question', '').strip()
        user_context = request.data.get('user_context', {})
        conversation_history = request.data.get('conversation_history', [])
        session_id = request.data.get('session_id')
        
        if not question:
            return Response({
                'success': False,
                'error': 'Question is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if len(question) < 3:
            return Response({
                'success': False,
                'error': 'Question too short. Please ask a more detailed question.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Import and initialize financial advisor
        from .financial_advisor import FinancialAdvisor
        advisor = FinancialAdvisor()
        
        # Answer the question with conversation history
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(advisor.answer_question(question, user_context, conversation_history))
        finally:
            loop.close()
        
        if not result.get('success', True):
            return Response({
                'success': False,
                'error': result.get('error', 'Could not process question'),
                'suggestion': result.get('suggestion', 'Please try rephrasing your question.')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'data': result,
            'session_id': session_id
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in financial advisor: {e}")
        return Response({
            'success': False,
            'error': 'An error occurred while processing your question.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def suggested_questions(request):
    """
    Get suggested questions for a cryptocurrency
    """
    try:
        symbol = request.GET.get('symbol', 'BTC').upper()
        
        from .question_parser import QuestionParser
        parser = QuestionParser()
        
        suggestions = parser.get_suggested_questions(symbol)
        
        return Response({
            'success': True,
            'data': {
                'symbol': symbol,
                'suggested_questions': suggestions
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting suggested questions: {e}")
        return Response({
            'success': False,
            'error': 'Could not get suggested questions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ==================== MODEL MANAGEMENT ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def download_all_models(request):
    """
    Download all ML models to local cache
    POST /api/analysis/models/download-all/
    """
    try:
        force_redownload = request.data.get('force_redownload', False)
        
        logger.info(f"Starting model download process (force_redownload: {force_redownload})")
        
        model_cache = get_model_cache()
        
        # Download all models
        results = model_cache.download_all_models()
        
        logger.info(f"Model download completed: {results}")
        
        return Response({
            'success': True,
            'data': {
                'download_results': results,
                'cache_info': model_cache.get_status(),
            },
            'message': f"Downloaded {results['downloaded']} models, {results['already_existed']} already existed, {results['errors']} errors"
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in download_all_models: {e}")
        return Response({
            'success': False,
            'error': str(e),
            'message': 'Failed to download models'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def download_essential_models(request):
    """
    Download only essential models for financial analysis
    POST /api/analysis/models/download-essential/
    """
    try:
        force_redownload = request.data.get('force_redownload', False)
        
        model_cache = get_model_cache()
        
        logger.info("Downloading essential models")
        
        # Download essential models
        results = model_cache.download_essential_models()
        
        return Response({
            'success': True,
            'data': {
                'download_results': results,
                'cache_info': model_cache.get_status(),
            },
            'message': f"Downloaded {results['downloaded']} essential models"
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in download_essential_models: {e}")
        return Response({
            'success': False,
            'error': str(e),
            'message': 'Failed to download essential models'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def model_status(request):
    """
    Get status of all models
    GET /api/analysis/models/status/
    """
    try:
        model_cache = get_model_cache()
        status_data = model_cache.get_status()
        
        return Response({
            'success': True,
            'data': {
                'status': status_data,
            },
            'message': f"{status_data['downloaded']} of {status_data['total_models']} models downloaded"
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in model_status: {e}")
        return Response({
            'success': False,
            'error': str(e),
            'message': 'Failed to get model status'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def download_single_model(request):
    """
    Download a specific model
    POST /api/analysis/models/download/
    """
    try:
        model_key = request.data.get('model_key')
        force_redownload = request.data.get('force_redownload', False)
        
        if not model_key:
            return Response({
                'success': False,
                'error': 'model_key is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        model_manager = get_model_manager()
        result = model_manager.download_model(model_key, force_redownload)
        
        if result['status'] == 'error':
            return Response({
                'success': False,
                'error': result['error'],
                'message': result['message']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': True,
            'data': result,
            'message': result['message']
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in download_single_model: {e}")
        return Response({
            'success': False,
            'error': str(e),
            'message': 'Failed to download model'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def cleanup_models(request):
    """
    Clean up model cache
    DELETE /api/analysis/models/cleanup/
    """
    try:
        model_manager = get_model_manager()
        
        # Get models to clean (optional parameter)
        models_to_clean = request.data.get('models', [])
        
        results = {
            'cleaned': 0,
            'errors': 0,
            'details': []
        }
        
        if models_to_clean:
            # Clean specific models
            for model_key in models_to_clean:
                try:
                    success = model_manager.cleanup_model(model_key)
                    if success:
                        results['cleaned'] += 1
                        results['details'].append({
                            'model': model_key,
                            'status': 'cleaned'
                        })
                    else:
                        results['errors'] += 1
                        results['details'].append({
                            'model': model_key,
                            'status': 'error'
                        })
                except Exception as e:
                    results['errors'] += 1
                    results['details'].append({
                        'model': model_key,
                        'status': 'error',
                        'error': str(e)
                    })
        else:
            # Clean all models
            import shutil
            if model_manager.cache_dir.exists():
                shutil.rmtree(model_manager.cache_dir)
                model_manager.cache_dir.mkdir(parents=True, exist_ok=True)
                model_manager.model_status = {}
                model_manager.save_model_status()
                results['cleaned'] = len(model_manager.model_registry)
        
        return Response({
            'success': True,
            'data': results,
            'message': f"Cleaned {results['cleaned']} models"
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in cleanup_models: {e}")
        return Response({
            'success': False,
            'error': str(e),
            'message': 'Failed to cleanup models'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
