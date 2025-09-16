"""
Chat models for Django
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class ChatSession(models.Model):
    """Model for storing chat sessions"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    title = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Chat Session'
        verbose_name_plural = 'Chat Sessions'
    
    def __str__(self):
        return f"{self.user.username} - {self.title or 'Untitled'} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
    
    @property
    def message_count(self):
        """Get the number of messages in this session"""
        return self.messages.count()
    
    @property
    def last_message(self):
        """Get the last message in this session"""
        return self.messages.order_by('-created_at').first()


class ChatMessage(models.Model):
    """Model for storing individual chat messages"""
    
    MESSAGE_TYPES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default='user')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Optional fields for AI responses
    analysis_data = models.JSONField(null=True, blank=True, help_text="Structured analysis data from AI")
    trading_suggestions = models.JSONField(null=True, blank=True, help_text="Trading suggestions from AI")
    price_data = models.JSONField(null=True, blank=True, help_text="Price data if requested")
    
    class Meta:
        ordering = ['created_at']
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'
    
    def __str__(self):
        return f"{self.message_type}: {self.content[:50]}..."


class ChatTemplate(models.Model):
    """Model for storing chat templates/prompts"""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    template_content = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Chat Template'
        verbose_name_plural = 'Chat Templates'
    
    def __str__(self):
        return self.name