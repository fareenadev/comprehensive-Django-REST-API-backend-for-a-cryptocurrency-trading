"""
URL configuration for cryptobot_backend project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from crypto import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/crypto/', include('crypto.urls')),
    path('api/trading/', include('trading.urls')),
    path('api/', include('chat.urls')),
    path('api/analysis/', include('analysis.urls')),
    
    # Legacy endpoints for compatibility
    path('api/stock_info/', views.stock_info, name='stock-info'),
]

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)