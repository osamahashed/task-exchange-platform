from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
import uuid


class Conversation(models.Model):
    """
    نموذج المحادثة بين مستخدمين أو أكثر
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="conversations",
        verbose_name="المشاركون"
    )
    
    subject = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="الموضوع"
    )
    
    last_message_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="آخر رسالة في"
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
        verbose_name = "محادثة"
        verbose_name_plural = "محادثات"
        ordering = ["-last_message_at"]

    def __str__(self):
        return f"محادثة: {self.subject or self.id}"

    def get_absolute_url(self):
        return reverse("user_messages:conversation_detail", kwargs={"conversation_id": self.pk})

    def get_participants_names(self):
        return ", ".join([p.get_full_name() for p in self.participants.all()])


class Message(models.Model):
    """
    نموذج الرسالة ضمن المحادثة
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="المحادثة"
    )
    
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",
        verbose_name="المرسل"
    )
    
    content = models.TextField(
        verbose_name="المحتوى"
    )
    
    sent_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ الإرسال"
    )
    
    is_read = models.BooleanField(
        default=False,
        verbose_name="مقروء"
    )
    
    read_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="تاريخ القراءة"
    )
    
    parent_message = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="replies",
        verbose_name="الرسالة الأصلية"
    )

    class Meta:
        verbose_name = "رسالة"
        verbose_name_plural = "رسائل"
        ordering = ["sent_at"]

    def __str__(self):
        return f"رسالة من {self.sender.username} في {self.conversation.subject or self.conversation.id}"

    def mark_as_read(self):
        """تمييز الرسالة كمقروءة"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # تحديث تاريخ آخر رسالة في المحادثة
        self.conversation.last_message_at = self.sent_at
        self.conversation.save()


class MessageAttachment(models.Model):
    """
    نموذج مرفقات الرسائل
    """
    def message_attachment_path(instance, filename):
        """تحديد مسار رفع مرفقات الرسائل"""
        return f'message_attachments/{instance.message.conversation.id}/{instance.message.id}/{filename}'

    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="attachments",
        verbose_name="الرسالة"
    )
    
    file = models.FileField(
        upload_to=message_attachment_path,
        verbose_name="الملف"
    )
    
    file_name = models.CharField(
        max_length=255,
        verbose_name="اسم الملف"
    )
    
    file_type = models.CharField(
        max_length=100,
        verbose_name="نوع الملف"
    )
    
    file_size = models.PositiveIntegerField(
        verbose_name="حجم الملف (بايت)"
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاريخ الرفع"
    )

    class Meta:
        verbose_name = "مرفق رسالة"
        verbose_name_plural = "مرفقات الرسائل"
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.file_name} - {self.message}"
