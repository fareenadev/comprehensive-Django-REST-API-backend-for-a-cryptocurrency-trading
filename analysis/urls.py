from django.urls import path
from . import views

urlpatterns = [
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
    path('health/', views.health_check, name='health-check'),
]
