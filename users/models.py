from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from PIL import Image
import os


class User(AbstractUser):
    """
    نموذج المستخدم المخصص
    """
    ROLE_CHOICES = [
        ('student', 'طالب'),
        ('teacher', 'معلم'),
        ('admin', 'مدير'),
    ]
    
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='student',
        verbose_name='الدور'
    )
    
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        verbose_name='الصورة الشخصية'
    )
    
    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name='نبذة شخصية'
    )
    
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='رقم الهاتف'
    )
    
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name='تاريخ الميلاد'
    )
    
    is_email_verified = models.BooleanField(
        default=False,
        verbose_name='البريد الإلكتروني مؤكد'
    )
    
    last_activity = models.DateTimeField(
        auto_now=True,
        verbose_name='آخر نشاط'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاريخ الإنشاء'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='تاريخ التحديث'
    )

    class Meta:
        verbose_name = 'مستخدم'
        verbose_name_plural = 'المستخدمون'
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"

    def get_absolute_url(self):
        return reverse('users:view_profile', kwargs={'user_id': self.pk})

    def get_full_name(self):
        """إرجاع الاسم الكامل للمستخدم"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    def get_role_display_arabic(self):
        """إرجاع الدور باللغة العربية"""
        role_dict = dict(self.ROLE_CHOICES)
        return role_dict.get(self.role, self.role)

    def is_teacher(self):
        """التحقق من كون المستخدم معلماً"""
        return self.role == 'teacher'

    def is_student(self):
        """التحقق من كون المستخدم طالباً"""
        return self.role == 'student'

    def is_admin_user(self):
        """التحقق من كون المستخدم مديراً"""
        return self.role == 'admin' or self.is_superuser

    def save(self, *args, **kwargs):
        """حفظ النموذج مع تحسين الصورة الشخصية"""
        super().save(*args, **kwargs)
        
        if self.profile_picture:
            try:
                img = Image.open(self.profile_picture.path)
                
                # تحسين حجم الصورة
                if img.height > 300 or img.width > 300:
                    output_size = (300, 300)
                    img.thumbnail(output_size)
                    img.save(self.profile_picture.path)
            except Exception:
                pass  # تجاهل الأخطاء في معالجة الصور


class UserProfile(models.Model):
    """
    نموذج إضافي لمعلومات الملف الشخصي
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='المستخدم'
    )
    
    student_id = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='الرقم الجامعي'
    )
    
    department = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='القسم'
    )
    
    year_of_study = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name='السنة الدراسية'
    )
    
    gpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='المعدل التراكمي'
    )
    
    address = models.TextField(
        blank=True,
        verbose_name='العنوان'
    )
    
    emergency_contact = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='جهة الاتصال في حالات الطوارئ'
    )
    
    emergency_phone = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='هاتف الطوارئ'
    )
    
    preferences = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='التفضيلات'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاريخ الإنشاء'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='تاريخ التحديث'
    )

    class Meta:
        verbose_name = 'الملف الشخصي'
        verbose_name_plural = 'الملفات الشخصية'

    def __str__(self):
        return f"ملف {self.user.get_full_name()}"


class UserActivity(models.Model):
    """
    نموذج لتتبع نشاط المستخدمين
    """
    ACTION_CHOICES = [
        ('login', 'تسجيل دخول'),
        ('logout', 'تسجيل خروج'),
        ('profile_update', 'تحديث الملف الشخصي'),
        ('password_change', 'تغيير كلمة المرور'),
        ('assignment_submit', 'تسليم مهمة'),
        ('assignment_create', 'إنشاء مهمة'),
        ('grade_assignment', 'تقييم مهمة'),
        ('message_send', 'إرسال رسالة'),
        ('course_join', 'الانضمام لدورة'),
        ('course_leave', 'مغادرة دورة'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activities',
        verbose_name='المستخدم'
    )
    
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name='النشاط'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='الوصف'
    )
    
    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True,
        verbose_name='عنوان IP'
    )
    
    user_agent = models.TextField(
        blank=True,
        verbose_name='معلومات المتصفح'
    )
    
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='بيانات إضافية'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاريخ النشاط'
    )

    class Meta:
        verbose_name = 'نشاط المستخدم'
        verbose_name_plural = 'أنشطة المستخدمين'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.get_action_display()}"

    def get_action_display_arabic(self):
        """إرجاع النشاط باللغة العربية"""
        action_dict = dict(self.ACTION_CHOICES)
        return action_dict.get(self.action, self.action)
