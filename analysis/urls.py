from django.urls import path
from . import views
from . import unified_views
from . import llama_unified_views

urlpatterns = [
    # ==================== LLaMA-POWERED UNIFIED API ====================
    # Single endpoint for all queries using LLaMA.cpp (NEWEST)
    path('chat/', llama_unified_views.unified_financial_chat, name='unified-financial-chat'),
    path('llama-status/', llama_unified_views.get_llama_status, name='llama-status'),
    path('test-query/', llama_unified_views.test_query_understanding, name='test-query-understanding'),
    path('supported-queries/', llama_unified_views.get_supported_queries, name='supported-queries'),
    
    # ==================== UNIFIED FINANCIAL API ====================
    # Main unified API endpoints (NEW)
    path('ask/', unified_views.ask_financial_question, name='ask-financial-question'),
    path('supported-questions/', unified_views.get_supported_questions, name='supported-questions'),
    path('validate-question/', unified_views.validate_question, name='validate-question'),
    path('crypto-symbols/', unified_views.get_crypto_symbols, name='crypto-symbols'),
    path('batch-questions/', unified_views.batch_questions, name='batch-questions'),
    path('question-suggestions/', unified_views.get_question_suggestions, name='question-suggestions'),
    path('system-capabilities/', unified_views.get_system_capabilities, name='system-capabilities'),
    path('websocket-info/', unified_views.websocket_info, name='websocket-info'),
    path('api-status/', unified_views.api_status, name='api-status'),
    
    # ==================== INTELLIGENT ANALYSIS API ====================
    # LLaMA-powered intelligent query analysis (NEW)
    path('intelligent-query/', unified_views.analyze_intelligent_query, name='intelligent-query-analysis'),
    path('intelligent-capabilities/', unified_views.get_intelligent_analysis_capabilities, name='intelligent-capabilities'),
    
    # ==================== CONVERSATIONAL FINANCIAL ADVISOR ====================
    # LLaMA-powered conversational advisor with all ML models (NEW)
    path('conversational/', unified_views.converse_with_financial_advisor, name='conversational-advisor'),
    
    # ==================== LEGACY ANALYSIS ENDPOINTS ====================
    # Main analysis endpoints
    path('history/', views.history_analysis, name='history-analysis'),
    path('potential/', views.potential_analysis, name='potential-analysis'),
    path('explain/', views.explain_analysis, name='explain-analysis'),
    
    # Financial advisor endpoints
    path('advisor/', views.financial_advisor, name='financial-advisor'),
    path('suggestions/', views.suggested_questions, name='suggested-questions'),
    
    # System and model management
    path('status/', views.analysis_status, name='analysis-status'),
    path('train/', views.train_model, name='train-model'),
    path('performance/', views.model_performance, name='model-performance'),
    
    # Model management endpoints
    path('models/download-all/', views.download_all_models, name='download-all-models'),
    path('models/download-essential/', views.download_essential_models, name='download-essential-models'),
    path('models/download/', views.download_single_model, name='download-single-model'),
    path('models/status/', views.model_status, name='model-status'),
    path('models/cleanup/', views.cleanup_models, name='cleanup-models'),
    
    # Complete prediction pipeline
    path('predict/', views.complete_prediction, name='complete-prediction'),
    path('signals/latest/', views.signals_latest, name='signals-latest'),
    path('analyze-unknown/', views.analyze_unknown_market_data, name='analyze-unknown-market-data'),
    path('health/', views.health_check, name='health-check'),
]
