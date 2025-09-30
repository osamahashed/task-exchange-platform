from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import Assignment
from courses.models import Course


@login_required
def assignment_list(request):
    """قائمة المهام"""
    assignments = Assignment.objects.filter(is_published=True)
    
    if request.user.is_student():
        # الطالب يرى مهام الدورات المسجل فيها فقط
        enrolled_courses = request.user.enrolled_courses.all()
        assignments = assignments.filter(course__in=enrolled_courses)
    elif request.user.is_teacher():
        # المعلم يرى المهام التي أنشأها
        assignments = assignments.filter(created_by=request.user)
    
    assignments = assignments.select_related('course', 'created_by').order_by('-due_date')
    
    # التصفح
    paginator = Paginator(assignments, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'assignments/assignment_list.html', context)


@login_required
def assignment_detail(request, assignment_id):
    """تفاصيل المهمة"""
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    # التحقق من الصلاحيات
    can_view = False
    if request.user.is_teacher() and assignment.created_by == request.user:
        can_view = True
    elif request.user.is_student() and assignment.course.is_student_enrolled(request.user):
        can_view = True
    
    if not can_view:
        messages.error(request, 'ليس لديك صلاحية لعرض هذه المهمة.')
        return redirect('assignments:assignment_list')
    
    # الحصول على تسليم الطالب إن وجد
    user_submission = None
    if request.user.is_student():
        user_submission = assignment.get_user_submission(request.user)
    
    context = {
        'assignment': assignment,
        'user_submission': user_submission,
        'can_submit': assignment.can_submit(request.user) if request.user.is_student() else False,
    }
    return render(request, 'assignments/assignment_detail.html', context)


@login_required
def create_assignment(request, course_id):
    """إنشاء مهمة جديدة"""
    course = get_object_or_404(Course, id=course_id)
    
    if course.teacher != request.user:
        messages.error(request, 'ليس لديك صلاحية لإنشاء مهمة في هذه الدورة.')
        return redirect('courses:course_detail', course_id=course.id)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        due_date = request.POST.get('due_date')
        max_grade = request.POST.get('max_grade', 100)
        
        assignment = Assignment.objects.create(
            title=title,
            description=description,
            course=course,
            created_by=request.user,
            due_date=due_date,
            max_grade=max_grade,
            is_published=True
        )
        
        messages.success(request, 'تم إنشاء المهمة بنجاح!')
        return redirect('assignments:assignment_detail', assignment_id=assignment.id)
    
    context = {
        'course': course,
    }
    return render(request, 'assignments/create_assignment.html', context)


@login_required
def my_assignments(request):
    """مهامي"""
    if request.user.is_teacher():
        assignments = Assignment.objects.filter(created_by=request.user)
        template = 'assignments/my_assignments_teacher.html'
    else:
        enrolled_courses = request.user.enrolled_courses.all()
        assignments = Assignment.objects.filter(
            course__in=enrolled_courses,
            is_published=True
        )
        template = 'assignments/my_assignments_student.html'
    
    assignments = assignments.select_related('course').order_by('-due_date')
    
    context = {
        'assignments': assignments,
    }
    return render(request, template, context)
