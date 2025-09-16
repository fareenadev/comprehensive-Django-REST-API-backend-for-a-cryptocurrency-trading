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
]
