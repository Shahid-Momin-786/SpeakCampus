from django.urls import path
from . import views

app_name = 'college'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('tutors/', views.tutor_applications, name='tutor_applications'),
    path('tutors/<int:pk>/', views.tutor_detail, name='tutor_detail'),
    path('tutors/<int:pk>/approve/', views.approve_tutor, name='approve_tutor'),
    path('tutors/<int:pk>/reject/', views.reject_tutor, name='reject_tutor'),
    path('tutors/<int:pk>/remove/', views.remove_tutor, name='remove_tutor'),
    path('students/', views.all_students, name='all_students'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('students/<int:pk>/toggle/', views.toggle_student_status, name='toggle_student_status'),
    path('contests/', views.all_contests, name='all_contests'),
    path('contests/<int:pk>/', views.contest_detail, name='contest_detail'),
    path('contests/create/', views.create_contest_admin, name='create_contest'),
    path('contests/<int:pk>/approve/', views.approve_contest_request, name='approve_contest_request'),
    path('contests/<int:pk>/reject/', views.reject_contest_request, name='reject_contest_request'),
    path('announcements/', views.post_announcement, name='announcements'),
    path('export/scores/', views.export_scores_csv, name='export_scores'),
]
