from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
import uuid


class Notification(models.Model):
    """
    نموذج الإشعار
    """
    TYPE_CHOICES = [
        ("assignment_created", "تم إنشاء مهمة جديدة"),
        ("assignment_updated", "تم تحديث مهمة"),
        ("assignment_due_soon", "موعد تسليم مهمة قريب"),
        ("submission_received", "تم استلام تسليم"),
        ("submission_graded", "تم تقييم تسليمك"),
        ("feedback_added", "تم إضافة ملاحظات على تسليمك"),
        ("course_announcement", "إعلان جديد في الدورة"),
        ("course_invitation", "دعوة للانضمام لدورة"),
        ("message_received", "رسالة جديدة"),
        ("system_alert", "تنبيه نظام"),
    ]
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="المستلم"
    )
    
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_notifications",
        verbose_name="المرسل"
    )
    
    notification_type = models.CharField(
        max_length=50,
        choices=TYPE_CHOICES,
        verbose_name="نوع الإشعار"
    )
    
    message = models.TextField(
        verbose_name="الرسالة"
    )
    
    link = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="الرابط"
    )
    
    is_read = models.BooleanField(
        default=False,
        verbose_name="مقروء"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ الإنشاء"
    )
    
    metadata = models.JSONField(
        default=dict,
        blank=True,
        null=True,
        verbose_name="بيانات إضافية"
    )

    class Meta:
        verbose_name = "إشعار"
        verbose_name_plural = "الإشعارات"
        ordering = ["-created_at"]

    def __str__(self):
        return f"إشعار لـ {self.recipient.username}: {self.message[:50]}..."

    def mark_as_read(self):
        """تمييز الإشعار كمقروء"""
        if not self.is_read:
            self.is_read = True
            self.save()

    def get_absolute_url(self):
        """إرجاع رابط الإشعار"""
        if self.link:
            return self.link
        # يمكن إضافة منطق لإنشاء روابط افتراضية بناءً على نوع الإشعار
        return "#"


class NotificationSetting(models.Model):
    """
    نموذج إعدادات الإشعارات لكل مستخدم
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_settings",
        verbose_name="المستخدم"
    )
    
    email_notifications_enabled = models.BooleanField(
        default=True,
        verbose_name="تفعيل إشعارات البريد الإلكتروني"
    )
    
    web_notifications_enabled = models.BooleanField(
        default=True,
        verbose_name="تفعيل إشعارات الويب"
    )
    
    # يمكن إضافة إعدادات دقيقة لأنواع معينة من الإشعارات
    assignment_created_email = models.BooleanField(default=True)
    assignment_due_soon_email = models.BooleanField(default=True)
    submission_graded_email = models.BooleanField(default=True)
    message_received_email = models.BooleanField(default=True)
    
    assignment_created_web = models.BooleanField(default=True)
    assignment_due_soon_web = models.BooleanField(default=True)
    submission_graded_web = models.BooleanField(default=True)
    message_received_web = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ الإنشاء"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="تاريخ التحديث"
    )

    class Meta:
        verbose_name = "إعداد إشعار"
        verbose_name_plural = "إعدادات الإشعارات"

    def __str__(self):
        return f"إعدادات إشعارات {self.user.username}"


class NotificationPreference(models.Model):
    """
    نموذج تفضيلات الإشعارات الدقيقة لكل نوع إشعار
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
        verbose_name="المستخدم"
    )
    
    notification_type = models.CharField(
        max_length=50,
        choices=Notification.TYPE_CHOICES,
        verbose_name="نوع الإشعار"
    )
    
    send_email = models.BooleanField(
        default=True,
        verbose_name="إرسال عبر البريد الإلكتروني"
    )
    
    send_web = models.BooleanField(
        default=True,
        verbose_name="إرسال عبر الويب"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ الإنشاء"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="تاريخ التحديث"
    )

    class Meta:
        verbose_name = "تفضيل إشعار"
        verbose_name_plural = "تفضيلات الإشعارات"
        unique_together = ["user", "notification_type"]

    def __str__(self):
        return f"{self.user.username} - {self.get_notification_type_display()}"
