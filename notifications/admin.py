from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Notification, NotificationSetting, NotificationPreference

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'sender', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at', 'sender')
    search_fields = ('recipient__username', 'sender__username', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    actions = ['mark_as_read']

    def mark_as_read(self, request, queryset):
        """توفير زر لتحديد إشعارات كمقروء"""
        updated = queryset.update(is_read=True)
        self.message_user(request, f"{updated} إشعار تم تمييزه كمقروء.")
    mark_as_read.short_description = "تمييز الإشعارات المحددة كمقروءة"


@admin.register(NotificationSetting)
class NotificationSettingAdmin(admin.ModelAdmin):
    list_display = ('user', 'email_notifications_enabled', 'web_notifications_enabled', 'created_at', 'updated_at')
    list_filter = ('email_notifications_enabled', 'web_notifications_enabled')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('user',)


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'send_email', 'send_web', 'created_at', 'updated_at')
    list_filter = ('notification_type', 'send_email', 'send_web')
    search_fields = ('user__username', 'user__email', 'notification_type')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('user', 'notification_type')
    fieldsets = (
        (None, {
            'fields': ('user', 'notification_type')
        }),
        ('التفضيلات', {
            'fields': ('send_email', 'send_web')
        }),
        ('التواريخ', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    def get_queryset(self, request):
        """تحسين الاستعلام لجلب المستخدمين المرتبطين"""
        qs = super().get_queryset(request)
        return qs.select_related('user')
    def save_model(self, request, obj, form, change):
        """تسجيل المستخدم الذي قام بالتعديل"""
        if not change:
            obj.user = request.user
        super().save_model(request, obj, form, change)
        