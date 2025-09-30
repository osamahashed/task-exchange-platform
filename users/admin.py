

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, UserActivity

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'get_full_name', 'email', 'role', 'is_active', 'is_staff', 'last_activity')
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone_number')
    readonly_fields = ('last_activity', 'date_joined', 'created_at', 'updated_at')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('معلومات شخصية', {'fields': ('first_name', 'last_name', 'email', 'phone_number', 'date_of_birth', 'profile_picture', 'bio')}),
        ('الصلاحيات', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('تاريخ النشاط', {'fields': ('last_activity', 'date_joined', 'created_at', 'updated_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role', 'is_active', 'is_staff')}
        ),
    )
    ordering = ('username',)
    filter_horizontal = ('groups', 'user_permissions',)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_id', 'department', 'year_of_study', 'gpa')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'student_id', 'department')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('user__username',)

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_action_display', 'ip_address', 'user_agent', 'created_at')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'description', 'ip_address')
    list_filter = ('action', 'created_at')
    readonly_fields = ('user', 'action', 'description', 'ip_address', 'user_agent', 'metadata', 'created_at')
    ordering = ('-created_at',)
