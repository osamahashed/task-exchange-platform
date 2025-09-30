
# Register your models here.
from django.contrib import admin
from .models import Assignment

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    # الحقول اللي تظهر في قائمة الإدخال
    list_display = (
        'title',
        'course',
        'created_by',
        'due_date',
        'is_published',
        'max_grade',
        'allow_late_submission',
    )

    # الحقول القابلة للنقر للانتقال لتفاصيل المهمة
    list_display_links = ('title', 'course')

    # الحقول القابلة للتصفية في القائمة
    list_filter = ('course', 'is_published', 'allow_late_submission', 'created_by')

    # البحث عن المهام حسب هذه الحقول
    search_fields = ('title', 'description', 'course__name', 'created_by__username')

    # الحقول التي يمكن تعديلها مباشرة من القائمة
    list_editable = ('is_published', 'allow_late_submission')

    # ترتيب المهام حسب تاريخ التسليم
    ordering = ('-due_date',)

    # تجميع الحقول في الموديل عند إنشاء أو تعديل مهمة
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'course', 'created_by', 'attachment')
        }),
        ('الجدولة والتسليم', {
            'fields': ('due_date', 'max_grade', 'allow_late_submission', 'late_penalty_per_day', 'max_attempts')
        }),
        ('خيارات إضافية', {
            'fields': ('is_published', 'instructions')
        }),
        ('التواريخ', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    # جعل بعض الحقول للقراءة فقط
    readonly_fields = ('created_at', 'updated_at')

