from django.shortcuts import render, redirect
from contests.models import Contest
from accounts.models import CustomUser


def home(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    total_students = CustomUser.objects.filter(role='student').count()
    total_tutors = CustomUser.objects.filter(role='tutor').count()
    total_contests = Contest.objects.filter(status='open').count()
    recent_contests = Contest.objects.filter(status='open').order_by('-created_at')[:6]
    return render(request, 'core/home.html', {
        'total_students': total_students,
        'total_tutors': total_tutors,
        'total_contests': total_contests,
        'recent_contests': recent_contests,
    })
