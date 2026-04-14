from django.urls import path
from . import views

app_name = 'student'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('contests/', views.contest_list, name='contest_list'),
    path('contests/<int:pk>/', views.contest_detail, name='contest_detail'),
    path('contests/<int:pk>/submit/', views.submit_entry, name='submit_entry'),
    path('leaderboard/<int:pk>/', views.leaderboard, name='leaderboard'),
    path('leaderboard/', views.global_leaderboard, name='global_leaderboard'),
    path('my-submissions/', views.my_submissions, name='my_submissions'),
    path('announcements/', views.all_announcements, name='announcements'),
]
