from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    # Notification views
    path('', views.notification_list, name='notification_list'),
    path('<int:notification_id>/', views.notification_detail, name='notification_detail'),
    
    # Notification actions
    path('<int:notification_id>/mark-read/', views.mark_as_read, name='mark_as_read'),
    path('mark-all-read/', views.mark_all_as_read, name='mark_all_as_read'),
    path('<int:notification_id>/delete/', views.delete_notification, name='delete_notification'),
    path('clear-all/', views.clear_all_notifications, name='clear_all_notifications'),
    
    # Notification settings
    path('settings/', views.notification_settings, name='notification_settings'),
    
    # API endpoints
    path('api/count/', views.api_notification_count, name='api_notification_count'),
    path('api/recent/', views.api_recent_notifications, name='api_recent_notifications'),
    path('api/<int:notification_id>/mark-read/', views.api_mark_as_read, name='api_mark_as_read'),
    path('api/mark-all-read/', views.api_mark_all_as_read, name='api_mark_all_as_read'),
]

