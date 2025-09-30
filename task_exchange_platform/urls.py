from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # صفحات رئيسية
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # إشعارات (مع namespace)
    path('notifications/', include('notifications.urls', namespace='notifications')),

    # API
    path('api/notifications/count/', views.api_notifications_count, name='api_notifications_count'),
    path('api/notifications/<int:notification_id>/mark-read/', views.api_mark_notification_read, name='api_mark_notification_read'),
    path('api/user/', include('users.urls')),  

    # باقي التطبيقات
    path('users/', include('users.urls')),
    path('courses/', include('courses.urls')),
    path('assignments/', include('assignments.urls')),
    # path('submissions/', include('submissions.urls')),
    # path('messages/', include('messages.urls')),
]

# Serve static files during development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    # urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
