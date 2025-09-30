from django.urls import path
from . import views

app_name = 'messages'

urlpatterns = [
    # Message views
    path('', views.message_list, name='message_list'),
    path('compose/', views.compose_message, name='compose_message'),
    path('thread/<int:user_id>/', views.message_thread, name='message_thread'),
    path('<int:message_id>/', views.message_detail, name='message_detail'),
    
    # Message actions
    path('<int:message_id>/reply/', views.reply_message, name='reply_message'),
    path('<int:message_id>/delete/', views.delete_message, name='delete_message'),
    path('<int:message_id>/mark-read/', views.mark_message_as_read, name='mark_message_as_read'),
    
    # Bulk actions
    path('mark-all-read/', views.mark_all_messages_as_read, name='mark_all_messages_as_read'),
    path('delete-selected/', views.delete_selected_messages, name='delete_selected_messages'),
    
    # Search and filter
    path('search/', views.search_messages, name='search_messages'),
    path('sent/', views.sent_messages, name='sent_messages'),
    path('archived/', views.archived_messages, name='archived_messages'),
    
    # API endpoints
    path('api/send/', views.api_send_message, name='api_send_message'),
    path('api/thread/<int:user_id>/', views.api_message_thread, name='api_message_thread'),
    path('api/unread-count/', views.api_unread_count, name='api_unread_count'),
    path('api/search/', views.api_search_messages, name='api_search_messages'),
]

