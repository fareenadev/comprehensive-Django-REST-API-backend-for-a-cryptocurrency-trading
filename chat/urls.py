"""
URLs for chat app
"""

from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    # Chat Sessions
    path('chat_sessions/', views.chat_sessions_list, name='chat_sessions_list'),
    path('chat_sessions/create/', views.create_chat_session, name='create_chat_session'),
    path('chat_sessions/<int:session_id>/', views.get_chat_session, name='get_chat_session'),
    path('chat_sessions/<int:session_id>/delete/', views.delete_chat_session, name='delete_chat_session'),
    
    # Chat Messages
    path('chat_sessions/<int:session_id>/messages/', views.ChatMessageListCreateView.as_view(), name='chat_messages'),
    
    # Chat API
    path('send_message/', views.send_message, name='send_message'),
    
    # Chat Templates
    path('templates/', views.ChatTemplateListView.as_view(), name='chat_templates'),
    
    # Alternative endpoints for compatibility
    path('sessions/', views.ChatSessionListCreateView.as_view(), name='sessions_list_create'),
    path('sessions/<int:pk>/', views.ChatSessionDetailView.as_view(), name='session_detail'),
]

