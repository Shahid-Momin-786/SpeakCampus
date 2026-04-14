from django.shortcuts import render, get_object_or_404
from .models import Contest, Submission
from django.contrib.auth.decorators import login_required


def contest_detail(request, pk):
#     Agar contest exist karta hai → return karo
#     Agar nahi → 404 error dikhao
    contest = get_object_or_404(Contest, pk=pk)
    #Is contest ke top 10 students (highest score wale)
    submissions = contest.submissions.filter(is_graded=True).order_by('-score')[:10]
    return render(request, 'contests/detail.html', {
        'contest': contest,
        'submissions': submissions,
    })


def leaderboard(request, pk):
    contest = get_object_or_404(Contest, pk=pk)
    submissions = contest.submissions.filter(is_graded=True).order_by('-score', 'submitted_at')
    #Rank assign karna
    for i, sub in enumerate(submissions, 1):
        sub.display_rank = i
    return render(request, 'contests/leaderboard.html', {
        'contest': contest,
        'submissions': submissions,
    })


def all_contests(request):
    contests = Contest.objects.filter(status='open').order_by('-created_at')
    return render(request, 'contests/all.html', {'contests': contests})
