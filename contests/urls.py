from django.urls import path
from . import views

app_name = 'contests'

urlpatterns = [
    path('', views.all_contests, name='all_contests'),
    path('<int:pk>/', views.contest_detail, name='detail'),
    path('<int:pk>/leaderboard/', views.leaderboard, name='leaderboard'),
]
