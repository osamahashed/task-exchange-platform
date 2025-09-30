

# Register your models here.
from django.contrib import admin
from .models import Conversation, Message, MessageAttachment

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('subject', 'get_participants_names', 'last_message_at', 'created_at', 'updated_at')
    search_fields = ('subject', 'participants__username', 'participants__first_name', 'participants__last_name')
    readonly_fields = ('created_at', 'updated_at', 'last_message_at')
    filter_horizontal = ('participants',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'sender', 'sent_at', 'is_read', 'parent_message')
    search_fields = ('sender__username', 'sender__first_name', 'sender__last_name', 'content', 'conversation__subject')
    list_filter = ('is_read', 'sent_at')
    readonly_fields = ('sent_at', 'read_at')
    ordering = ('-sent_at',)

@admin.register(MessageAttachment)
class MessageAttachmentAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'file_type', 'file_size', 'message', 'uploaded_at')
    search_fields = ('file_name', 'file_type', 'message__content', 'message__sender__username')
    readonly_fields = ('file_size', 'uploaded_at')
    ordering = ('-uploaded_at',)
