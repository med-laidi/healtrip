from rest_framework import serializers
from .models import (
    Conversation,
    Message,
    ResponseMessage,
    PatientAssessment,
    ToolCall,
)


class ResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResponseMessage
        fields = ['id', 'message', 'content', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class MessageSerializer(serializers.ModelSerializer):
    responses = ResponseSerializer(many=True, read_only=True)
    sender = serializers.CharField(source='conversation.sender.username', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'conversation', 'content', 'timestamp', 'sender', 'responses']
        read_only_fields = ['id', 'timestamp', 'sender', 'responses']


class PatientAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientAssessment
        fields = [
            'id',
            'conversation',
            'assessment_data',
            'emergency_required',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ConversationSerializer(serializers.ModelSerializer):
    sender = serializers.CharField(source='sender.username', read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    # assessments = PatientAssessmentSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = [
            'id',
            'sender',
            'created_at',
            'updated_at',
            'messages',
            'assessments',
        ]
        read_only_fields = ['id', 'sender', 'created_at', 'updated_at']


class ConversationCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'une conversation (sender auto)."""

    class Meta:
        model = Conversation
        fields = ['id', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ToolCallSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolCall
        fields = ['id', 'tool_name', 'arguments', 'result', 'satatus', 'timestamp']
        read_only_fields = ['id', 'timestamp']