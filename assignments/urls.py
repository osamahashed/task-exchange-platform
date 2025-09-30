from django.urls import path
from . import views

app_name = 'assignments'

urlpatterns = [
    # Assignment list and detail
    path('', views.assignment_list, name='assignment_list'),
    path('my/', views.my_assignments, name='my_assignments'),
    path('<uuid:assignment_id>/', views.assignment_detail, name='assignment_detail'),
    path('course/<uuid:course_id>/create/', views.create_assignment, name='create_assignment'),
]

