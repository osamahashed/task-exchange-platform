from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


def home(request):
    """
    عرض الصفحة الرئيسية للمنصة
    """
    context = {
        'page_title': 'الرئيسية',
    }
    
    if request.user.is_authenticated:
        # إضافة بيانات إضافية للمستخدمين المسجلين
        context.update({
            'user_role': getattr(request.user, 'role', 'student'),
            'recent_activities': [],  # سيتم تطويرها لاحقاً
        })
    
    return render(request, 'home.html', context)


@login_required
def dashboard(request):
    """
    لوحة التحكم الرئيسية للمستخدم
    """
    context = {
        'page_title': 'لوحة التحكم',
    }
    
    return render(request, 'dashboard.html', context)


def about(request):
    """
    صفحة حول المنصة
    """
    context = {
        'page_title': 'حول المنصة',
    }
    
    return render(request, 'about.html', context)


def contact(request):
    """
    صفحة التواصل
    """
    context = {
        'page_title': 'تواصل معنا',
    }
    
    return render(request, 'contact.html', context)


# API Views for AJAX requests
@login_required
def api_notifications_count(request):
    """
    API لجلب عدد الإشعارات غير المقروءة
    """
    # سيتم تطوير هذا عند إنشاء تطبيق الإشعارات
    count = 0
    
    return JsonResponse({'count': count})


@login_required
def api_mark_notification_read(request, notification_id):
    """
    API لتمييز الإشعار كمقروء
    """
    if request.method == 'POST':
        # سيتم تطوير هذا عند إنشاء تطبيق الإشعارات
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False, 'error': 'Method not allowed'})

