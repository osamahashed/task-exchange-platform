from django.db import models
from django.urls import reverse
from django.conf import settings
from django.core.validators import MinLengthValidator
import uuid


class Course(models.Model):
    """
    نموذج الدورة/المجموعة التعليمية
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    name = models.CharField(
        max_length=200,
        verbose_name='اسم الدورة'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='وصف الدورة'
    )
    
    code = models.CharField(
        max_length=20,
        unique=True,
        validators=[MinLengthValidator(3)],
        verbose_name='رمز الدورة'
    )
    
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='taught_courses',
        verbose_name='المعلم'
    )
    
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='CourseEnrollment',
        related_name='enrolled_courses',
        blank=True,
        verbose_name='الطلاب'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='نشط'
    )
    
    is_public = models.BooleanField(
        default=False,
        verbose_name='عام (يمكن للجميع الانضمام)'
    )
    
    max_students = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name='الحد الأقصى للطلاب'
    )
    
    start_date = models.DateField(
        blank=True,
        null=True,
        verbose_name='تاريخ البداية'
    )
    
    end_date = models.DateField(
        blank=True,
        null=True,
        verbose_name='تاريخ النهاية'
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
        verbose_name = 'دورة'
        verbose_name_plural = 'الدورات'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_absolute_url(self):
        return reverse('courses:course_detail', kwargs={'course_id': self.pk})

    def get_students_count(self):
        """إرجاع عدد الطلاب المسجلين"""
        return self.students.count()

    def get_assignments_count(self):
        """إرجاع عدد المهام في الدورة"""
        return self.assignments.count()

    def can_enroll(self):
        """التحقق من إمكانية التسجيل في الدورة"""
        if not self.is_active:
            return False
        
        if self.max_students and self.get_students_count() >= self.max_students:
            return False
        
        return True

    def is_student_enrolled(self, user):
        """التحقق من تسجيل الطالب في الدورة"""
        return self.students.filter(id=user.id).exists()


class CourseEnrollment(models.Model):
    """
    نموذج تسجيل الطلاب في الدورات
    """
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        verbose_name='الدورة'
    )
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='الطالب'
    )
    
    enrolled_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاريخ التسجيل'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='نشط'
    )
    
    grade = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='الدرجة النهائية'
    )
    
    notes = models.TextField(
        blank=True,
        verbose_name='ملاحظات'
    )

    class Meta:
        verbose_name = 'تسجيل في دورة'
        verbose_name_plural = 'التسجيلات في الدورات'
        unique_together = ['course', 'student']
        ordering = ['-enrolled_at']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.course.name}"


class CourseInvitation(models.Model):
    """
    نموذج دعوات الانضمام للدورات
    """
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='invitations',
        verbose_name='الدورة'
    )
    
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_invitations',
        verbose_name='المرسل'
    )
    
    email = models.EmailField(
        verbose_name='البريد الإلكتروني'
    )
    
    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        verbose_name='رمز الدعوة'
    )
    
    is_used = models.BooleanField(
        default=False,
        verbose_name='مستخدمة'
    )
    
    used_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='used_invitations',
        verbose_name='استخدمها'
    )
    
    expires_at = models.DateTimeField(
        verbose_name='تنتهي في'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاريخ الإنشاء'
    )
    
    used_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='تاريخ الاستخدام'
    )

    class Meta:
        verbose_name = 'دعوة للدورة'
        verbose_name_plural = 'دعوات الدورات'
        ordering = ['-created_at']

    def __str__(self):
        return f"دعوة {self.email} لـ {self.course.name}"

    def is_expired(self):
        """التحقق من انتهاء صلاحية الدعوة"""
        from django.utils import timezone
        return timezone.now() > self.expires_at

    def is_valid(self):
        """التحقق من صحة الدعوة"""
        return not self.is_used and not self.is_expired()


class CourseAnnouncement(models.Model):
    """
    نموذج إعلانات الدورة
    """
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='announcements',
        verbose_name='الدورة'
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name='العنوان'
    )
    
    content = models.TextField(
        verbose_name='المحتوى'
    )
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='الكاتب'
    )
    
    is_important = models.BooleanField(
        default=False,
        verbose_name='مهم'
    )
    
    is_published = models.BooleanField(
        default=True,
        verbose_name='منشور'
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
        verbose_name = 'إعلان الدورة'
        verbose_name_plural = 'إعلانات الدورات'
        ordering = ['-is_important', '-created_at']

    def __str__(self):
        return f"{self.course.name} - {self.title}"
