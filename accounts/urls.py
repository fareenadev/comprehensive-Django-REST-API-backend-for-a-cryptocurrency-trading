"""
URLs for accounts app
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views, test_views

urlpatterns = [
    # Authentication
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # User profile
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/detail/', views.UserProfileDetailView.as_view(), name='user-profile-detail'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('stats/', views.user_stats, name='user-stats'),
    
    # Payment methods
    path('payment-methods/', views.PaymentMethodListCreateView.as_view(), name='payment-methods'),
    path('payment-methods/<int:pk>/', views.PaymentMethodDetailView.as_view(), name='payment-method-detail'),
    
    # Debug endpoints (remove in production)
    path('debug-login/', test_views.debug_login_test, name='debug-login'),
    path('create-test-user/', test_views.create_test_user, name='create-test-user'),
]
