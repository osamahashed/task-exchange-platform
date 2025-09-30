# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notification, NotificationSetting, NotificationPreference
from django.views.decorators.http import require_POST


# ---------------------------
# Views للمستخدم (Web)
# ---------------------------

@login_required
def notification_list(request):
    """عرض جميع الإشعارات للمستخدم الحالي"""
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    return render(request, 'notifications/notification_list.html', {'notifications': notifications})


@login_required
def notification_detail(request, notification_id):
    """عرض تفاصيل إشعار معين"""
    notification = get_object_or_404(Notification, pk=notification_id, recipient=request.user)
    if not notification.is_read:
        notification.mark_as_read()
    return render(request, 'notifications/notification_detail.html', {'notification': notification})


@login_required
def mark_as_read(request, notification_id):
    """تمييز إشعار كمقروء"""
    notification = get_object_or_404(Notification, pk=notification_id, recipient=request.user)
    notification.mark_as_read()
    return redirect('notifications:notification_list')


@login_required
def mark_all_as_read(request):
    """تمييز جميع الإشعارات كمقروء"""
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return redirect('notifications:notification_list')


@login_required
def delete_notification(request, notification_id):
    """حذف إشعار"""
    notification = get_object_or_404(Notification, pk=notification_id, recipient=request.user)
    notification.delete()
    return redirect('notifications:notification_list')


@login_required
def clear_all_notifications(request):
    """حذف كل الإشعارات"""
    Notification.objects.filter(recipient=request.user).delete()
    return redirect('notifications:notification_list')


@login_required
def notification_settings(request):
    """عرض أو تعديل إعدادات الإشعارات للمستخدم"""
    settings_obj, created = NotificationSetting.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        for field in ['email_notifications_enabled', 'web_notifications_enabled',
                      'assignment_created_email', 'assignment_due_soon_email', 'submission_graded_email', 'message_received_email',
                      'assignment_created_web', 'assignment_due_soon_web', 'submission_graded_web', 'message_received_web']:
            setattr(settings_obj, field, bool(request.POST.get(field)))
        settings_obj.save()
        return redirect('notifications:notification_settings')

    return render(request, 'notifications/notification_settings.html', {'settings': settings_obj})


# ---------------------------
# API Endpoints
# ---------------------------

@login_required
def api_notification_count(request):
    """عدد الإشعارات الغير مقروءة"""
    count = Notification.objects.filter(recipient=request.user, is_read=False).count()
    return JsonResponse({'unread_count': count})


@login_required
def api_recent_notifications(request):
    """الإشعارات الأخيرة للمستخدم"""
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')[:10]
    data = [
        {
            'id': str(n.id),
            'message': n.message,
            'is_read': n.is_read,
            'created_at': n.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'link': n.get_absolute_url(),
            'type': n.notification_type
        } for n in notifications
    ]
    return JsonResponse({'notifications': data})


@login_required
@require_POST
def api_mark_as_read(request, notification_id):
    """تمييز إشعار محدد كمقروء عبر API"""
    notification = get_object_or_404(Notification, pk=notification_id, recipient=request.user)
    notification.mark_as_read()
    return JsonResponse({'status': 'success'})


@login_required
@require_POST
def api_mark_all_as_read(request):
    """تمييز جميع الإشعارات كمقروء عبر API"""
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'status': 'success'})



def notification_list(request):
    notifications = Notification.objects.all().order_by('-created_at')
    return render(request, 'notifications/notification_list.html', {'notifications': notifications})

def notification_detail(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    return render(request, 'notifications/notification_detail.html', {'notification': notification})

def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    notification.read = True
    notification.save()
    return redirect('notification_detail', pk=pk)

def delete_notification(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    notification.delete()
    return redirect('notification_list')

def notification_settings(request):
    # هنا ممكن تضيف فورم إعدادات الإشعارات
    return render(request, 'notifications/notification_settings.html', {})
