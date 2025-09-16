"""
Serializers for chat app
"""

from rest_framework import serializers
from .models import ChatSession, ChatMessage, ChatTemplate


class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer for chat messages"""
    
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'message_type', 'content', 'created_at',
            'analysis_data', 'trading_suggestions', 'price_data'
        ]
        read_only_fields = ['id', 'created_at']


class ChatSessionSerializer(serializers.ModelSerializer):
    """Serializer for chat sessions"""
    
    messages = ChatMessageSerializer(many=True, read_only=True)
    message_count = serializers.ReadOnlyField()
    last_message = ChatMessageSerializer(read_only=True)
    
    class Meta:
        model = ChatSession
        fields = [
            'id', 'title', 'created_at', 'updated_at', 'is_active',
            'message_count', 'last_message', 'messages'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'message_count', 'last_message']


class ChatSessionListSerializer(serializers.ModelSerializer):
    """Simplified serializer for chat session lists"""
    
    message_count = serializers.ReadOnlyField()
    last_message = ChatMessageSerializer(read_only=True)
    
    class Meta:
        model = ChatSession
        fields = [
            'id', 'title', 'created_at', 'updated_at', 'is_active',
            'message_count', 'last_message'
        ]


class ChatMessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating chat messages"""
    
    class Meta:
        model = ChatMessage
        fields = ['message_type', 'content', 'analysis_data', 'trading_suggestions', 'price_data']


class ChatSessionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating chat sessions"""
    
    class Meta:
        model = ChatSession
        fields = ['title']


class ChatTemplateSerializer(serializers.ModelSerializer):
    """Serializer for chat templates"""
    
    class Meta:
        model = ChatTemplate
        fields = ['id', 'name', 'description', 'template_content', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChatRequestSerializer(serializers.Serializer):
    """Serializer for chat requests"""
    
    message = serializers.CharField(max_length=10000)
    session_id = serializers.IntegerField(required=False, allow_null=True)
    symbol = serializers.CharField(max_length=20, required=False, allow_blank=True)
    analysis_type = serializers.CharField(max_length=50, required=False, allow_blank=True)
    
    def validate_message(self, value):
        if not value.strip():
            raise serializers.ValidationError("Message cannot be empty")
        return value.strip()
