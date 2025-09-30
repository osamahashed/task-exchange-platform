from django.urls import path
from . import views

app_name = 'submissions'

urlpatterns = [
    # Student submission views
    path('', views.my_submissions, name='my_submissions'),
    path('<int:submission_id>/', views.submission_detail, name='submission_detail'),
    
    # Submit assignment
    path('assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    path('<int:submission_id>/resubmit/', views.resubmit_assignment, name='resubmit_assignment'),
    path('<int:submission_id>/withdraw/', views.withdraw_submission, name='withdraw_submission'),
    
    # Teacher grading views
    path('<int:submission_id>/grade/', views.grade_submission, name='grade_submission'),
    path('<int:submission_id>/feedback/', views.add_feedback, name='add_feedback'),
    
    # File downloads
    path('<int:submission_id>/download/', views.download_submission_file, name='download_submission_file'),
    path('<int:submission_id>/download-feedback/', views.download_feedback_file, name='download_feedback_file'),
    
    # Bulk operations (for teachers)
    path('assignment/<int:assignment_id>/bulk-grade/', views.bulk_grade, name='bulk_grade'),
    path('assignment/<int:assignment_id>/bulk-download/', views.bulk_download, name='bulk_download'),
    
    # API endpoints
    path('api/<int:submission_id>/status/', views.api_submission_status, name='api_submission_status'),
    path('api/assignment/<int:assignment_id>/stats/', views.api_assignment_stats, name='api_assignment_stats'),
]

