from django.db import models
from django.urls import reverse
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.utils import timezone
import uuid
import os


def assignment_file_path(instance, filename):
    """تحديد مسار رفع ملفات المهام"""
    return f'assignments/{instance.course.code}/{filename}'


class Assignment(models.Model):
    """
    نموذج المهمة/الواجب
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name='عنوان المهمة'
    )
    
    description = models.TextField(
        verbose_name='وصف المهمة'
    )
    
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='assignments',
        verbose_name='الدورة'
    )
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_assignments',
        verbose_name='منشئ المهمة'
    )
    
    attachment = models.FileField(
        upload_to=assignment_file_path,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'txt', 'zip'])],
        verbose_name='مرفق المهمة'
    )
    
    due_date = models.DateTimeField(
        verbose_name='تاريخ التسليم'
    )
    
    max_grade = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100.00,
        verbose_name='الدرجة القصوى'
    )
    
    allow_late_submission = models.BooleanField(
        default=False,
        verbose_name='السماح بالتسليم المتأخر'
    )
    
    late_penalty_per_day = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        verbose_name='خصم التأخير يومياً (%)'
    )
    
    max_attempts = models.PositiveIntegerField(
        default=1,
        verbose_name='عدد المحاولات المسموحة'
    )
    
    is_published = models.BooleanField(
        default=False,
        verbose_name='منشورة'
    )
    
    instructions = models.TextField(
        blank=True,
        verbose_name='تعليمات إضافية'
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
        verbose_name = 'مهمة'
        verbose_name_plural = 'المهام'
        ordering = ['-due_date']

    def __str__(self):
        return f"{self.course.name} - {self.title}"

    def get_absolute_url(self):
        return reverse('assignments:assignment_detail', kwargs={'assignment_id': self.pk})

    def is_overdue(self):
        """التحقق من انتهاء موعد التسليم"""
        return timezone.now() > self.due_date

    def days_until_due(self):
        """حساب عدد الأيام المتبقية للتسليم"""
        if self.is_overdue():
            return 0
        delta = self.due_date - timezone.now()
        return delta.days

    def get_submission_count(self):
        """إرجاع عدد التسليمات"""
        return self.submissions.count()

    def get_graded_count(self):
        """إرجاع عدد التسليمات المقيمة"""
        return self.submissions.filter(grade__isnull=False).count()

    def get_average_grade(self):
        """حساب متوسط الدرجات"""
        graded_submissions = self.submissions.filter(grade__isnull=False)
        if graded_submissions.exists():
            return graded_submissions.aggregate(avg_grade=models.Avg('grade'))['avg_grade']
        return None

    def can_submit(self, user):
        """التحقق من إمكانية التسليم"""
        if not self.is_published:
            return False
        
        if not self.allow_late_submission and self.is_overdue():
            return False
        
        user_submissions = self.submissions.filter(student=user).count()
        if user_submissions >= self.max_attempts:
            return False
        
        return True

    def get_user_submission(self, user):
        """الحصول على تسليم المستخدم للمهمة"""
        try:
            return self.submissions.filter(student=user).latest('submitted_at')
        except:
            return None
