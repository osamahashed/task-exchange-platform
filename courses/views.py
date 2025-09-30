from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from .models import Course, CourseEnrollment, CourseInvitation, CourseAnnouncement
from users.models import User


@login_required
def course_list(request):
    """قائمة الدورات"""
    search_query = request.GET.get('search', '')
    
    if request.user.is_teacher():
        # المعلم يرى الدورات التي يدرسها
        courses = request.user.taught_courses.all()
    else:
        # الطالب يرى الدورات المتاحة والمسجل فيها
        courses = Course.objects.filter(is_active=True)
    
    if search_query:
        courses = courses.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    courses = courses.annotate(
        students_count=Count('students')
    ).order_by('-created_at')
    
    # التصفح
    paginator = Paginator(courses, 12)  # 12 دورة في كل صفحة
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }
    return render(request, 'courses/course_list.html', context)


@login_required
def course_detail(request, course_id):
    """تفاصيل الدورة"""
    course = get_object_or_404(Course, id=course_id)
    
    # التحقق من الصلاحيات
    is_enrolled = False
    is_teacher = course.teacher == request.user
    can_view = is_teacher
    
    if request.user.is_student():
        is_enrolled = course.is_student_enrolled(request.user)
        can_view = is_enrolled or course.is_public
    
    if not can_view:
        messages.error(request, 'ليس لديك صلاحية لعرض هذه الدورة.')
        return redirect('courses:course_list')
    
    # الحصول على الإعلانات
    announcements = course.announcements.filter(is_published=True)[:5]
    
    # الحصول على المهام
    assignments = course.assignments.filter(is_published=True).order_by('-due_date')[:5]
    
    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'is_teacher': is_teacher,
        'announcements': announcements,
        'assignments': assignments,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
def create_course(request):
    """إنشاء دورة جديدة (للمعلمين فقط)"""
    if not request.user.is_teacher():
        messages.error(request, 'ليس لديك صلاحية لإنشاء دورة.')
        return redirect('courses:course_list')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        description = request.POST.get('description', '')
        is_public = request.POST.get('is_public') == 'on'
        max_students = request.POST.get('max_students')
        
        # التحقق من عدم تكرار رمز الدورة
        if Course.objects.filter(code=code).exists():
            messages.error(request, 'رمز الدورة موجود بالفعل.')
        else:
            course = Course.objects.create(
                name=name,
                code=code,
                description=description,
                teacher=request.user,
                is_public=is_public,
                max_students=int(max_students) if max_students else None
            )
            
            messages.success(request, f'تم إنشاء الدورة "{name}" بنجاح!')
            return redirect('courses:course_detail', course_id=course.id)
    
    return render(request, 'courses/create_course.html')


@login_required
@require_http_methods(["POST"])
def enroll_course(request, course_id):
    """التسجيل في الدورة"""
    course = get_object_or_404(Course, id=course_id)
    
    if not request.user.is_student():
        return JsonResponse({'error': 'المعلمون لا يمكنهم التسجيل في الدورات'}, status=400)
    
    if course.is_student_enrolled(request.user):
        return JsonResponse({'error': 'أنت مسجل بالفعل في هذه الدورة'}, status=400)
    
    if not course.can_enroll():
        return JsonResponse({'error': 'لا يمكن التسجيل في هذه الدورة'}, status=400)
    
    # إنشاء التسجيل
    CourseEnrollment.objects.create(
        course=course,
        student=request.user
    )
    
    return JsonResponse({'success': True, 'message': 'تم التسجيل في الدورة بنجاح'})


@login_required
def my_courses(request):
    """دوراتي"""
    if request.user.is_teacher():
        courses = request.user.taught_courses.all()
        template = 'courses/my_courses_teacher.html'
    else:
        enrollments = CourseEnrollment.objects.filter(
            student=request.user,
            is_active=True
        ).select_related('course')
        courses = [enrollment.course for enrollment in enrollments]
        template = 'courses/my_courses_student.html'
    
    context = {
        'courses': courses,
    }
    return render(request, template, context)
