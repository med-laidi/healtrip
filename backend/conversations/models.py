from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Conversation(models.Model):
    sender = models.ForeignKey(User, related_name='conversations', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Conversation {self.id}, user {self.sender.username}"
class Message(models.Model):
    conversation = models.ForeignKey(Conversation, related_name='messages', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message {self.id} in Conversation {self.conversation.id} from {self.sender.username}"
class ResponseMessage(models.Model):
    message = models.ForeignKey(Message, related_name='responses', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Response {self.id} to Message {self.message.id}"
class PatientAssessment(models.Model):
    conversation = models.ForeignKey(Conversation, related_name='assessments', on_delete=models.CASCADE)
    assessment_data = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)
    emergency_required = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    validation=models.BooleanField(default=False)

    def __str__(self):
        return f"Assessment {self.id} for Conversation {self.conversation.id}"
# for saving toolcall data
class ToolCall(models.Model):
    tool_name = models.CharField(max_length=255)
    arguments  = models.JSONField()
    result = models.JSONField()
    satatus = models.CharField(max_length=50, default='success')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ToolCall {self.id} for {self.tool_name}"