from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import User, UserProfile, UserActivity


def register(request):
    """تسجيل مستخدم جديد"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        role = request.POST.get('role', 'student')
        
        # التحقق من صحة البيانات
        if password1 != password2:
            messages.error(request, 'كلمات المرور غير متطابقة.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'اسم المستخدم موجود بالفعل.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'البريد الإلكتروني مستخدم بالفعل.')
        else:
            # إنشاء المستخدم
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name,
                role=role
            )
            
            # إنشاء ملف شخصي للمستخدم
            UserProfile.objects.create(user=user)
            
            # تسجيل النشاط
            UserActivity.objects.create(
                user=user,
                action='profile_update',
                description='تم إنشاء حساب جديد',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            messages.success(request, f'تم إنشاء حساب {username} بنجاح!')
            return redirect('users:login')
    
    return render(request, 'users/register.html')


def user_login(request):
    """تسجيل دخول المستخدم"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            
            # تسجيل النشاط
            UserActivity.objects.create(
                user=user,
                action='login',
                description='تسجيل دخول',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            messages.info(request, f'مرحباً {username}!')
            return redirect('home')
        else:
            messages.error(request, 'اسم المستخدم أو كلمة المرور غير صحيحة.')
    
    return render(request, 'users/login.html')


@login_required
def user_logout(request):
    """تسجيل خروج المستخدم"""
    # تسجيل النشاط
    UserActivity.objects.create(
        user=request.user,
        action='logout',
        description='تسجيل خروج',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    logout(request)
    messages.info(request, 'تم تسجيل الخروج بنجاح.')
    return redirect('home')


@login_required
def profile(request):
    """عرض الملف الشخصي للمستخدم الحالي"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    # الحصول على آخر الأنشطة
    recent_activities = request.user.activities.all()[:10]
    
    context = {
        'user': request.user,
        'profile': profile,
        'recent_activities': recent_activities,
    }
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    """تعديل الملف الشخصي"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        # تحديث بيانات المستخدم
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.bio = request.POST.get('bio', '')
        request.user.phone_number = request.POST.get('phone_number', '')
        
        # تحديث بيانات الملف الشخصي
        profile.student_id = request.POST.get('student_id', '')
        profile.department = request.POST.get('department', '')
        profile.address = request.POST.get('address', '')
        
        request.user.save()
        profile.save()
        
        # تسجيل النشاط
        UserActivity.objects.create(
            user=request.user,
            action='profile_update',
            description='تم تحديث الملف الشخصي',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        messages.success(request, 'تم تحديث الملف الشخصي بنجاح!')
        return redirect('users:profile')
    
    context = {
        'user': request.user,
        'profile': profile,
    }
    return render(request, 'users/edit_profile.html', context)


def view_profile(request, user_id):
    """عرض ملف شخصي لمستخدم آخر"""
    user = get_object_or_404(User, id=user_id)
    
    try:
        profile = user.profile
    except UserProfile.DoesNotExist:
        profile = None
    
    # التحقق من الخصوصية
    can_view_full_profile = (
        request.user.is_authenticated and 
        (request.user == user or request.user.is_admin_user())
    )
    
    context = {
        'profile_user': user,
        'profile': profile,
        'can_view_full_profile': can_view_full_profile,
    }
    return render(request, 'users/view_profile.html', context)


@login_required
def user_list(request):
    """قائمة المستخدمين"""
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    
    users = User.objects.all()
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    if role_filter:
        users = users.filter(role=role_filter)
    
    users = users.order_by('-date_joined')
    
    # التصفح
    paginator = Paginator(users, 20)  # 20 مستخدم في كل صفحة
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'role_filter': role_filter,
        'role_choices': User.ROLE_CHOICES,
    }
    return render(request, 'users/user_list.html', context)


@login_required
def dashboard(request):
    """لوحة تحكم المستخدم"""
    context = {'user': request.user}
    
    if request.user.is_student():
        # إحصائيات الطالب
        context.update({
            'user_type': 'student',
        })
    
    elif request.user.is_teacher():
        # إحصائيات المعلم
        context.update({
            'user_type': 'teacher',
        })
    
    return render(request, 'users/dashboard.html', context)

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

@login_required
def current_user(request):
    """إرجاع بيانات المستخدم الحالي كـ JSON"""
    user = request.user
    return JsonResponse({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": getattr(user, "role", None),  # إذا عندك حقل role
    })
