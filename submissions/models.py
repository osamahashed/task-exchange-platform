from django.db import models
from django.urls import reverse
from django.conf import settings
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid
import os


def submission_file_path(instance, filename):
    """تحديد مسار رفع ملفات التسليمات"""
    return f'submissions/{instance.assignment.course.code}/{instance.assignment.id}/{instance.student.username}/{filename}'


class Submission(models.Model):
    """
    نموذج تسليم المهمة
    """
    STATUS_CHOICES = [
        ('submitted', 'تم التسليم'),
        ('late', 'متأخر'),
        ('resubmitted', 'إعادة تسليم'),
        ('graded', 'تم التقييم'),
        ('returned', 'مُرجع للطالب'),
    ]
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    assignment = models.ForeignKey(
        'assignments.Assignment',
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='المهمة'
    )
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='الطالب'
    )
    
    file = models.FileField(
        upload_to=submission_file_path,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'txt', 'zip', 'jpg', 'png'])],
        verbose_name='ملف التسليم'
    )
    
    comment = models.TextField(
        blank=True,
        verbose_name='تعليق الطالب'
    )
    
    submitted_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاريخ التسليم'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='submitted',
        verbose_name='الحالة'
    )
    
    grade = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
        verbose_name='الدرجة'
    )
    
    feedback = models.TextField(
        blank=True,
        verbose_name='تعليق المعلم'
    )
    
    feedback_file = models.FileField(
        upload_to=submission_file_path,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'txt'])],
        verbose_name='ملف التعليق'
    )
    
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='graded_submissions',
        verbose_name='قيم بواسطة'
    )
    
    graded_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='تاريخ التقييم'
    )
    
    is_late = models.BooleanField(
        default=False,
        verbose_name='متأخر'
    )
    
    late_penalty = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        verbose_name='خصم التأخير'
    )
    
    attempt_number = models.PositiveIntegerField(
        default=1,
        verbose_name='رقم المحاولة'
    )

    class Meta:
        verbose_name = 'تسليم'
        verbose_name_plural = 'التسليمات'
        unique_together = ['assignment', 'student', 'attempt_number']
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.assignment.title}"

    def get_absolute_url(self):
        return reverse('submissions:submission_detail', kwargs={'submission_id': self.pk})

    def save(self, *args, **kwargs):
        """حفظ التسليم مع تحديد حالة التأخير"""
        if not self.pk:  # تسليم جديد
            # تحديد رقم المحاولة
            existing_submissions = Submission.objects.filter(
                assignment=self.assignment,
                student=self.student
            ).count()
            self.attempt_number = existing_submissions + 1
            
            # تحديد حالة التأخير
            if timezone.now() > self.assignment.due_date:
                self.is_late = True
                self.status = 'late'
                
                # حساب خصم التأخير
                if self.assignment.late_penalty_per_day > 0:
                    days_late = (timezone.now() - self.assignment.due_date).days
                    self.late_penalty = min(
                        days_late * self.assignment.late_penalty_per_day,
                        100  # الحد الأقصى للخصم 100%
                    )
        
        super().save(*args, **kwargs)

    def get_final_grade(self):
        """حساب الدرجة النهائية بعد خصم التأخير"""
        if self.grade is None:
            return None
        
        final_grade = self.grade - (self.grade * self.late_penalty / 100)
        return max(final_grade, 0)  # لا تقل عن صفر

    def get_file_size(self):
        """إرجاع حجم الملف بالبايت"""
        try:
            return self.file.size
        except:
            return 0

    def get_file_extension(self):
        """إرجاع امتداد الملف"""
        return os.path.splitext(self.file.name)[1].lower()

    def is_graded(self):
        """التحقق من تقييم التسليم"""
        return self.grade is not None

    def can_resubmit(self):
        """التحقق من إمكانية إعادة التسليم"""
        return (
            self.attempt_number < self.assignment.max_attempts and
            (self.assignment.allow_late_submission or not self.assignment.is_overdue())
        )
