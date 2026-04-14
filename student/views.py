from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from django.db.models import Sum
from django.core.paginator import Paginator
from .models import StudentProfile
from contests.models import Contest, Submission
from core.models import Announcement
from django.utils import timezone

# 👉 custom decorator banaya hai
def student_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_student:
            messages.error(request, 'Access denied. Student access required.')
            return redirect('accounts:login')
        return func(request, *args, **kwargs)
    return wrapper


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['title', 'content', 'audio_file', 'video_file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your submission title'}),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Write your speech/presentation text here...'
            }),
            'audio_file': forms.FileInput(attrs={'class': 'form-control', 'accept': 'audio/*'}),
            'video_file': forms.FileInput(attrs={'class': 'form-control', 'accept': 'video/*'}),
        }

    def clean(self):
        cleaned = super().clean()
        audio = cleaned.get('audio_file')
        video = cleaned.get('video_file')
        content = cleaned.get('content', '').strip()
        if not audio and not video and not content:
            raise forms.ValidationError(
                'Please provide at least a text response, audio file, or video file.'
            )
        # File size validation (max 50MB each)
        for field_name, f in [('audio_file', audio), ('video_file', video)]:
            if f and hasattr(f, 'size') and f.size > 50 * 1024 * 1024:
                raise forms.ValidationError(f'{field_name.replace("_", " ").title()} must be under 50 MB.')
        return cleaned


@login_required
@student_required
def dashboard(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    student_college = profile.college
    
    my_submissions = Submission.objects.filter(student=request.user).order_by('-submitted_at')
    
    if student_college:
        base_contests = Contest.objects.filter(college=student_college, status='open')
        top_submissions = Submission.objects.filter(is_graded=True, contest__college=student_college).order_by('-score')[:5]
    else:
        base_contests = Contest.objects.none()
        top_submissions = Submission.objects.none()

    open_contests = base_contests.filter(deadline__gt=timezone.now()).count()
    participated_ids = my_submissions.values_list('contest_id', flat=True)
    available_contests = base_contests.filter(
        deadline__gt=timezone.now()
    ).exclude(pk__in=participated_ids)[:4]

    recent_announcements = Announcement.objects.order_by('-created_at')[:3]

    context = {
        'profile': profile,
        'my_submissions': my_submissions[:5],
        'total_submissions': my_submissions.count(),
        'graded_count': my_submissions.filter(is_graded=True).count(),
        'open_contests': open_contests,
        'available_contests': available_contests,
        'top_submissions': top_submissions,
        'recent_announcements': recent_announcements,
    }
    return render(request, 'student/dashboard.html', context)


@login_required
@student_required
def all_announcements(request):
    """Show all announcements to students."""
    announcements = Announcement.objects.order_by('-created_at')
    paginator = Paginator(announcements, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'student/announcements.html', {'page_obj': page_obj})


@login_required
@student_required
def contest_list(request):
    #  Search by title
    q = request.GET.get('q', '').strip()
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    student_college = profile.college
    
    if student_college:
        contests = Contest.objects.filter(college=student_college, status='open').order_by('-created_at')
    else:
        contests = Contest.objects.none()
        
    if q:
        contests = contests.filter(title__icontains=q)
    my_submitted_ids = Submission.objects.filter(
        student=request.user
    ).values_list('contest_id', flat=True)
    paginator = Paginator(contests, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    now = timezone.now()
    return render(request, 'student/contests.html', {
        'page_obj': page_obj,
        'contests': page_obj,
        'my_submitted_ids': list(my_submitted_ids),
        'now': now,
        'q': q,
    })


@login_required
@student_required
def contest_detail(request, pk):
    contest = get_object_or_404(Contest, pk=pk)
    already_submitted = Submission.objects.filter(student=request.user, contest=contest).exists()
    submissions_count = contest.submissions.count()
    deadline_passed = contest.deadline < timezone.now()
    return render(request, 'student/contest_detail.html', {
        'contest': contest,
        'already_submitted': already_submitted,
        'submissions_count': submissions_count,
        'deadline_passed': deadline_passed,
    })


@login_required
@student_required
def submit_entry(request, pk):
    contest = get_object_or_404(Contest, pk=pk, status='open')

    # Deadline enforcement
    if contest.deadline < timezone.now():
        messages.error(request, f'Sorry, the submission deadline for "{contest.title}" has passed.')
        return redirect('student:contest_detail', pk=pk)

    if Submission.objects.filter(student=request.user, contest=contest).exists():
        messages.warning(request, 'You have already submitted to this contest.')
        return redirect('student:contest_detail', pk=pk)

    form = SubmissionForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        submission = form.save(commit=False)
        submission.student = request.user
        submission.contest = contest
        submission.save()
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        profile.contests_participated += 1
        profile.save()
        messages.success(request, 'Your submission has been received!')
        return redirect('student:my_submissions')
    return render(request, 'student/submit.html', {'form': form, 'contest': contest})


@login_required
@student_required
def my_submissions(request):
    submissions = Submission.objects.filter(student=request.user).order_by('-submitted_at')
    paginator = Paginator(submissions, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'student/my_submissions.html', {
        'submissions': page_obj,
        'page_obj': page_obj,
    })


@login_required
@student_required
def leaderboard(request, pk):
    contest = get_object_or_404(Contest, pk=pk)
    submissions = contest.submissions.filter(is_graded=True).order_by('-score', 'submitted_at')
    for i, sub in enumerate(submissions, 1):
        sub.display_rank = i
    my_submission = contest.submissions.filter(student=request.user).first()
    return render(request, 'student/leaderboard.html', {
        'contest': contest,
        'submissions': submissions,
        'my_submission': my_submission,
    })


@login_required
@student_required
def global_leaderboard(request):
    """Aggregate leaderboard — ranks all students by their total score across ALL contests."""
    from accounts.models import CustomUser
    from django.db.models import Count

    student_scores = Submission.objects.filter(is_graded=True).values(
        'student__id',
        'student__first_name',
        'student__last_name',
        'student__username',
    ).annotate(
        total_score=Sum('score'),
        contests_count=Count('contest', distinct=True),
    ).order_by('-total_score')

    # Add rank manually
    ranked = list(student_scores)
    for i, entry in enumerate(ranked, 1):
        entry['rank'] = i

    my_entry = next(
        (e for e in ranked if e['student__id'] == request.user.id), None
    )

    return render(request, 'student/global_leaderboard.html', {
        'ranked': ranked,
        'my_entry': my_entry,
    })
