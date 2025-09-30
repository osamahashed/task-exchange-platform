
# Register your models here.
from django.contrib import admin
from .models import Course, CourseEnrollment, CourseInvitation, CourseAnnouncement

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        'name', 
        'code', 
        'teacher', 
        'is_active', 
        'is_public', 
        'start_date', 
        'end_date', 
        'get_students_count', 
        'get_assignments_count'
    )
    list_display_links = ('name', 'code')
    list_filter = ('is_active', 'is_public', 'teacher')
    search_fields = ('name', 'code', 'description', 'teacher__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'code', 'teacher')
        }),
        ('الإعدادات', {
            'fields': ('is_active', 'is_public', 'max_students', 'start_date', 'end_date')
        }),
        ('التواريخ', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ('course', 'student', 'enrolled_at', 'is_active', 'grade')
    list_filter = ('course', 'is_active', 'enrolled_at')
    search_fields = ('course__name', 'student__username', 'student__email')
    readonly_fields = ('enrolled_at',)


@admin.register(CourseInvitation)
class CourseInvitationAdmin(admin.ModelAdmin):
    list_display = ('course', 'email', 'invited_by', 'is_used', 'used_by', 'expires_at', 'created_at', 'used_at')
    list_filter = ('course', 'is_used', 'created_at', 'expires_at')
    search_fields = ('email', 'course__name', 'invited_by__username')
    readonly_fields = ('created_at', 'used_at', 'token')


@admin.register(CourseAnnouncement)
class CourseAnnouncementAdmin(admin.ModelAdmin):
    list_display = ('course', 'title', 'author', 'is_important', 'is_published', 'created_at', 'updated_at')
    list_filter = ('course', 'is_important', 'is_published', 'created_at')
    search_fields = ('title', 'content', 'course__name', 'author__username')
    readonly_fields = ('created_at', 'updated_at')
