from django.urls import path
from . import views

app_name = 'tutor'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('qualifications/', views.update_qualifications, name='update_qualifications'),
    path('contests/', views.my_contests, name='my_contests'),
    path('contests/create/', views.create_contest, name='create_contest'),
    path('contests/<int:pk>/edit/', views.edit_contest, name='edit_contest'),
    path('contests/<int:pk>/toggle/', views.toggle_contest_status, name='toggle_status'),
    path('contests/<int:pk>/submissions/', views.contest_submissions, name='contest_submissions'),
    path('submissions/<int:pk>/grade/', views.grade_submission, name='grade_submission'),
    path('announcements/', views.post_announcement, name='announcements'),
    path('colleges/', views.college_list, name='college_list'),
    path('colleges/<int:college_id>/apply/', views.apply_to_college, name='apply_to_college'),
]
