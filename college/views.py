from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count, Q
from django.core.paginator import Paginator
from django.http import HttpResponse
import csv
from accounts.models import CustomUser
from tutor.models import TutorApplication
from contests.models import Contest, Submission, ContestRequest
from core.models import Announcement
from .models import CollegeProfile, College
from tutor.views import AnnouncementForm


def college_admin_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_college_admin:
            messages.error(request, 'Access denied. College Admin access required.')
            return redirect('accounts:login')
        return func(request, *args, **kwargs)
    return wrapper


def get_admin_college(request):
    """Helper: returns the College linked to this admin, or None."""
    try:
        if hasattr(request.user, 'college_profile'):
            return request.user.college_profile.college
        elif hasattr(request.user, 'collegeprofile'):
            return request.user.collegeprofile.college
        return None
    except Exception:
        return None


@login_required
@college_admin_required
def dashboard(request):
    college = get_admin_college(request)

    if college:
        total_tutors = CustomUser.objects.filter(role='tutor', is_active=True, tutor_applications__college=college, tutor_applications__status='approved').distinct().count()
        total_students = CustomUser.objects.filter(role='student', student_profile__college=college).count()
        total_contests = Contest.objects.filter(college=college).count()
        open_contests = Contest.objects.filter(college=college, status='open').count()
        pending_apps = TutorApplication.objects.filter(college=college, status='pending').count()
        total_submissions = Submission.objects.filter(contest__college=college).count()
        recent_applications = TutorApplication.objects.filter(college=college, status='pending').order_by('-applied_at')[:5]
        recent_contests = Contest.objects.filter(college=college).order_by('-created_at')[:5]
        
        # Most active contests
        active_contests = Contest.objects.filter(college=college).annotate(sub_count=Count('submissions')).order_by('-sub_count')[:5]
    else:
        total_tutors = CustomUser.objects.filter(role='tutor', is_active=True).count()
        total_students = CustomUser.objects.filter(role='student').count()
        total_contests = Contest.objects.count()
        open_contests = Contest.objects.filter(status='open').count()
        pending_apps = TutorApplication.objects.filter(status='pending').count()
        total_submissions = Submission.objects.count()
        recent_applications = TutorApplication.objects.filter(status='pending').order_by('-applied_at')[:5]
        recent_contests = Contest.objects.order_by('-created_at')[:5]
        
        active_contests = Contest.objects.annotate(sub_count=Count('submissions')).order_by('-sub_count')[:5]

    # Top 5 students by total score
    top_students = Submission.objects.filter(is_graded=True).values(
        'student__id', 'student__first_name', 'student__last_name', 'student__username'
    ).annotate(total=Sum('score')).order_by('-total')[:5]

    # Tutor grading stats
    tutor_stats = Submission.objects.filter(is_graded=True).values(
        'contest__created_by__first_name', 'contest__created_by__last_name', 'contest__created_by__username'
    ).annotate(graded=Count('id')).order_by('-graded')[:5]

    context = {
        'college': college,
        'total_tutors': total_tutors,
        'total_students': total_students,
        'total_contests': total_contests,
        'open_contests': open_contests,
        'pending_apps': pending_apps,
        'total_submissions': total_submissions,
        'recent_applications': recent_applications,
        'recent_contests': recent_contests,
        'top_students': top_students,
        'active_contests': active_contests,
        'tutor_stats': tutor_stats,
    }
    return render(request, 'college/dashboard.html', context)


@login_required
@college_admin_required
def tutor_applications(request):
    college = get_admin_college(request)
    if college:
        qs = TutorApplication.objects.filter(college=college)
    else:
        qs = TutorApplication.objects.all()
    pending = qs.filter(status='pending').order_by('-applied_at')
    approved = qs.filter(status='approved').order_by('-reviewed_at')
    rejected = qs.filter(status='rejected').order_by('-reviewed_at')
    return render(request, 'college/tutors.html', {
        'pending': pending,
        'approved': approved,
        'rejected': rejected,
    })


@login_required
@college_admin_required
def tutor_detail(request, pk):
    application = get_object_or_404(TutorApplication, pk=pk)
    
    # Optional security: ensure college admin owns this application
    college = get_admin_college(request)
    if college and application.college != college:
        messages.error(request, 'You do not have permission to view this application.')
        return redirect('college:tutor_applications')
        
    return render(request, 'college/tutor_detail.html', {'application': application})


@login_required
@college_admin_required
@require_POST
def approve_tutor(request, pk):
    application = get_object_or_404(TutorApplication, pk=pk)
    application.status = 'approved'
    application.reviewed_by = request.user
    application.reviewed_at = timezone.now()
    application.save()
    messages.success(request, f'Tutor application for {application.user.get_full_name()} approved!')
    return redirect('college:tutor_applications')


@login_required
@college_admin_required
@require_POST
def reject_tutor(request, pk):
    application = get_object_or_404(TutorApplication, pk=pk)
    rejection_reason = request.POST.get('rejection_reason', '')
    application.status = 'rejected'
    application.rejection_reason = rejection_reason
    application.reviewed_by = request.user
    application.reviewed_at = timezone.now()
    application.save()
    messages.warning(request, f'Tutor application for {application.user.get_full_name()} rejected.')
    return redirect('college:tutor_applications')


@login_required
@college_admin_required
@require_POST
def remove_tutor(request, pk):
    """Remove an approved tutor from the college by deleting their application."""
    application = get_object_or_404(TutorApplication, pk=pk)
    
    # Optional security: ensure college admin owns this application
    college = get_admin_college(request)
    if college and application.college != college:
        messages.error(request, 'You do not have permission to remove this tutor.')
        return redirect('college:tutor_applications')

    tutor_user = application.user
    application.delete()
    messages.warning(request, f'Tutor {tutor_user.get_full_name()} has been removed from your college.')
    return redirect('college:tutor_applications')


@login_required
@college_admin_required
def all_students(request):
    college = get_admin_college(request)
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all')

    if college:
        qs = CustomUser.objects.filter(role='student', student_profile__college=college)
    else:
        qs = CustomUser.objects.filter(role='student')

    if q:
        qs = qs.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(username__icontains=q) | Q(email__icontains=q)
        )
    if status_filter == 'active':
        qs = qs.filter(is_active=True)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)

    qs = qs.order_by('-date_joined')
    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'college/students.html', {
        'students': page_obj,
        'page_obj': page_obj,
        'q': q,
        'status_filter': status_filter,
        'total_count': qs.count(),
    })


@login_required
@college_admin_required
@require_POST
def toggle_student_status(request, pk):
    """Activate or deactivate a student account."""
    student = get_object_or_404(CustomUser, pk=pk, role='student')
    student.is_active = not student.is_active
    student.save()
    status_label = 'activated' if student.is_active else 'deactivated'
    messages.success(request, f'Student {student.get_full_name()} has been {status_label}.')
    return redirect('college:all_students')


@login_required
@college_admin_required
def student_detail(request, pk):
    """Per-student score breakdown for the college admin."""
    student = get_object_or_404(CustomUser, pk=pk, role='student')
    submissions = Submission.objects.filter(student=student).select_related('contest').order_by('-submitted_at')
    total_score = submissions.filter(is_graded=True).aggregate(t=Sum('score'))['t'] or 0
    graded_count = submissions.filter(is_graded=True).count()
    avg_score = round(total_score / graded_count, 1) if graded_count else 0
    return render(request, 'college/student_detail.html', {
        'student': student,
        'submissions': submissions,
        'total_score': total_score,
        'avg_score': avg_score,
        'graded_count': graded_count,
    })


@login_required
@college_admin_required
def all_contests(request):
    college = get_admin_college(request)
    if college:
        contests = Contest.objects.filter(college=college).order_by('-created_at')
        requests_qs = ContestRequest.objects.filter(college=college, status='pending').order_by('-created_at')
        approved_tutors = CustomUser.objects.filter(
            role='tutor', is_active=True, tutor_applications__status='approved', tutor_profile__college=college
        ).distinct()
    else:
        contests = Contest.objects.all().order_by('-created_at')
        requests_qs = ContestRequest.objects.filter(status='pending').order_by('-created_at')
        approved_tutors = CustomUser.objects.filter(
            role='tutor', is_active=True, tutor_applications__status='approved'
        ).distinct()

    return render(request, 'college/contests.html', {
        'contests': contests,
        'contest_requests': requests_qs,
        'approved_tutors': approved_tutors,
    })


@login_required
@college_admin_required
def contest_detail(request, pk):
    """View details, submissions, and leaderboard for a specific contest."""
    college = get_admin_college(request)
    if college:
        contest = get_object_or_404(Contest, pk=pk, college=college)
    else:
        contest = get_object_or_404(Contest, pk=pk)

    submissions = contest.submissions.select_related('student').order_by('-score', '-submitted_at')
    
    total_submissions = submissions.count()
    graded_submissions = submissions.filter(is_graded=True).count()
    
    return render(request, 'college/contest_detail.html', {
        'contest': contest,
        'submissions': submissions,
        'total_submissions': total_submissions,
        'graded_submissions': graded_submissions,
    })


@login_required
@college_admin_required
def create_contest_admin(request):
    """College admin creates a contest and assigns a tutor to evaluate it."""
    from django import forms as django_forms

    approved_tutors = CustomUser.objects.filter(
        role='tutor', is_active=True, tutor_applications__status='approved'
    ).distinct()

    class AdminContestForm(django_forms.Form):
        title = django_forms.CharField(
            max_length=200,
            widget=django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contest Title'})
        )
        description = django_forms.CharField(
            widget=django_forms.Textarea(attrs={'class': 'form-control', 'rows': 4})
        )
        category = django_forms.ChoiceField(
            choices=Contest.CATEGORY_CHOICES,
            widget=django_forms.Select(attrs={'class': 'form-select'})
        )
        deadline = django_forms.DateTimeField(
            widget=django_forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
        )
        rules = django_forms.CharField(
            required=False,
            widget=django_forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional rules...'})
        )
        max_participants = django_forms.IntegerField(
            min_value=1, initial=50,
            widget=django_forms.NumberInput(attrs={'class': 'form-control'})
        )
        assigned_tutor = django_forms.ModelChoiceField(
            queryset=approved_tutors,
            required=False,
            empty_label="— No tutor assigned yet —",
            widget=django_forms.Select(attrs={'class': 'form-select'}),
            label="Assign Tutor to Evaluate"
        )

    form = AdminContestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        college = get_admin_college(request)
        contest = Contest.objects.create(
            title=form.cleaned_data['title'],
            description=form.cleaned_data['description'],
            category=form.cleaned_data['category'],
            college=college,
            deadline=form.cleaned_data['deadline'],
            rules=form.cleaned_data.get('rules', ''),
            max_participants=form.cleaned_data['max_participants'],
            created_by=request.user,
            assigned_tutor=form.cleaned_data.get('assigned_tutor'),
            status='open',
        )
        messages.success(request, f'Contest "{contest.title}" created successfully!')
        return redirect('college:all_contests')

    return render(request, 'college/create_contest.html', {'form': form, 'approved_tutors': approved_tutors})


@login_required
@college_admin_required
def export_scores_csv(request):
    """Download all student scores as a CSV file."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="speakcampus_scores.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student Name', 'Username', 'Contest', 'Category', 'Score', 'Graded', 'Submitted At'])

    submissions = Submission.objects.select_related('student', 'contest').order_by('contest__title', '-score')
    for sub in submissions:
        writer.writerow([
            sub.student.get_full_name() or sub.student.username,
            sub.student.username,
            sub.contest.title,
            sub.contest.get_category_display(),
            sub.score if sub.is_graded else 'Not graded',
            'Yes' if sub.is_graded else 'No',
            sub.submitted_at.strftime('%Y-%m-%d %H:%M'),
        ])
    return response

@login_required
@college_admin_required
@require_POST
def approve_contest_request(request, pk):
    contest_req = get_object_or_404(ContestRequest, pk=pk)
    college = get_admin_college(request)
    if contest_req.college != college:
        messages.error(request, 'You do not have permission to approve this request.')
        return redirect('college:all_contests')
        
    contest_req.status = 'approved'
    contest_req.save()
    
    Contest.objects.create(
        title=contest_req.title,
        description=contest_req.description,
        category=contest_req.category,
        college=contest_req.college,
        deadline=contest_req.proposed_deadline,
        created_by=request.user,
        assigned_tutor=contest_req.tutor
    )
    messages.success(request, f'Contest request "{contest_req.title}" approved and contest created!')
    return redirect('college:all_contests')

@login_required
@college_admin_required
@require_POST
def reject_contest_request(request, pk):
    contest_req = get_object_or_404(ContestRequest, pk=pk)
    college = get_admin_college(request)
    if contest_req.college != college:
        messages.error(request, 'You do not have permission to reject this request.')
        return redirect('college:all_contests')
        
    contest_req.status = 'rejected'
    contest_req.save()
    messages.warning(request, f'Contest request "{contest_req.title}" rejected.')
    return redirect('college:all_contests')

@login_required
@college_admin_required
def post_announcement(request):
    """College admin posts an announcement visible to all students."""
    form = AnnouncementForm(request.POST or None)
    announcements = Announcement.objects.filter(posted_by=request.user).order_by('-created_at')
    if request.method == 'POST' and form.is_valid():
        Announcement.objects.create(
            posted_by=request.user,
            title=form.cleaned_data['title'],
            body=form.cleaned_data['body'],
        )
        messages.success(request, 'Announcement posted!')
        return redirect('college:announcements')
    return render(request, 'college/announcements.html', {'form': form, 'announcements': announcements})
