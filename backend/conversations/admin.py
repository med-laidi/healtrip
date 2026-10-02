from django.contrib import admin
from .models import (
    Conversation,
    Message,
    ResponseMessage,
    PatientAssessment,
    ToolCall,
)


# ---------- Inlines ----------

class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    fields = ('content', 'timestamp')
    readonly_fields = ('timestamp',)
    show_change_link = True


class ResponseInline(admin.TabularInline):
    model = ResponseMessage
    extra = 0
    fields = ('content', 'timestamp')
    readonly_fields = ('timestamp',)


class PatientAssessmentInline(admin.TabularInline):
    model = PatientAssessment
    extra = 0
    fields = ('assessment_data', 'emergency_required', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    show_change_link = True


# ---------- Admins ----------

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'messages_count', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at', 'sender')
    search_fields = ('id', 'sender__username', 'sender__email')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('sender',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    inlines = [MessageInline, PatientAssessmentInline]

    @admin.display(description='Messages')
    def messages_count(self, obj):
        return obj.messages.count()


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'short_content', 'timestamp', 'responses_count')
    list_filter = ('timestamp',)
    search_fields = ('content', 'conversation__id', 'conversation__sender__username')
    readonly_fields = ('timestamp',)
    autocomplete_fields = ('conversation',)
    date_hierarchy = 'timestamp'
    ordering = ('-timestamp',)
    list_select_related = ('conversation', 'conversation__sender')
    inlines = [ResponseInline]

    @admin.display(description='Contenu')
    def short_content(self, obj):
        return obj.content[:80] + ('…' if len(obj.content) > 80 else '')

    @admin.display(description='Réponses')
    def responses_count(self, obj):
        return obj.responses.count()


@admin.register(ResponseMessage)
class ResponseMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'message', 'short_content', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('content', 'message__id')
    readonly_fields = ('timestamp',)
    autocomplete_fields = ('message',)
    date_hierarchy = 'timestamp'
    ordering = ('-timestamp',)
    list_select_related = ('message',)

    @admin.display(description='Contenu')
    def short_content(self, obj):
        return obj.content[:80] + ('…' if len(obj.content) > 80 else '')


@admin.register(PatientAssessment)
class PatientAssessmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'emergency_required', 'created_at', 'updated_at')
    list_filter = ('emergency_required', 'created_at', 'updated_at')
    search_fields = ('conversation__id', 'conversation__sender__username')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('conversation',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)


@admin.register(ToolCall)
class ToolCallAdmin(admin.ModelAdmin):
    list_display = ('id', 'tool_name', 'satatus', 'timestamp')
    list_filter = ('satatus', 'tool_name', 'timestamp')
    search_fields = ('tool_name', 'satatus')
    readonly_fields = ('timestamp', 'arguments', 'result')
    date_hierarchy = 'timestamp'
    ordering = ('-timestamp',)

    fieldsets = (
        (None, {
            'fields': ('tool_name', 'satatus', 'timestamp')
        }),
        ('Données', {
            'fields': ('arguments', 'result'),
            'classes': ('collapse',),
        }),
    )