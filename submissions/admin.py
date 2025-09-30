from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Submission

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = (
        'assignment',
        'student',
        'status',
        'grade',
        'is_late',
        'attempt_number',
        'submitted_at',
        'graded_by',
        'graded_at'
    )
    list_filter = (
        'status',
        'is_late',
        'submitted_at',
        'graded_at',
        'graded_by',
        'assignment__course',
    )
    search_fields = (
        'student__username',
        'student__first_name',
        'student__last_name',
        'assignment__title',
    )
    readonly_fields = (
        'submitted_at',
        'graded_at',
        'attempt_number',
        'is_late',
        'late_penalty',
    )
    ordering = ('-submitted_at',)
    actions = ['mark_as_graded']

    def mark_as_graded(self, request, queryset):
        """زر لتحديد التسليم كمقيم بدون تغيير الدرجات"""
        updated = queryset.update(status='graded')
        self.message_user(request, f"{updated} تسليم تم تمييزه كمقيم.")
    mark_as_graded.short_description = "تمييز التسليمات المحددة كمقيمة"
    fieldsets = (
        (None, {
            'fields': ('assignment', 'student', 'file', 'comments')
        }),
        ('التقييم', {
            'fields': ('status', 'grade', 'graded_by', 'graded_at', 'attempt_number', 'is_late', 'late_penalty')
        }),
        ('التواريخ', {
            'fields': ('submitted_at',)
        }),
    )
    