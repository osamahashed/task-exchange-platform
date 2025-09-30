from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # Course list and detail
    path('', views.course_list, name='course_list'),
    path('my/', views.my_courses, name='my_courses'),
    path('<uuid:course_id>/', views.course_detail, name='course_detail'),
    
    # Course management (for teachers and admins)
    path('create/', views.create_course, name='create_course'),
    
    # Student enrollment
    path('<uuid:course_id>/enroll/', views.enroll_course, name='enroll_course'),
]

