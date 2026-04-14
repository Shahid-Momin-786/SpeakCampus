from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from .models import TutorApplication, TutorProfile
from contests.models import Contest, Submission, ContestRequest
from accounts.models import CustomUser


def tutor_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_tutor:
            messages.error(request, 'Access denied. Tutor access required.')
            return redirect('accounts:login')
        return func(request, *args, **kwargs)
    return wrapper


class ContestRequestForm(forms.ModelForm):
    # Add a college field explicitly
    college = forms.ModelChoiceField(
        queryset=CustomUser.objects.none(), # Will be populated in __init__
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    category = forms.ChoiceField(
        choices=Contest.CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = ContestRequest
        fields = ['college', 'title', 'description', 'category', 'proposed_deadline']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'proposed_deadline': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(ContestRequestForm, self).__init__(*args, **kwargs)
        if user:
            from college.models import College
            # Only show colleges where the tutor is Approved
            approved_colleges = College.objects.filter(
                tutor_applications__user=user, 
                tutor_applications__status='approved'
            ).distinct()
            self.fields['college'].queryset = approved_colleges
            self.fields['college'].empty_label = "Select an Approved College"


class ContestForm(forms.ModelForm):
    class Meta:
        model = Contest
        fields = ['title', 'description', 'category', 'deadline', 'max_participants', 'prize_description', 'rules']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'max_participants': forms.NumberInput(attrs={'class': 'form-control'}),
            'prize_description': forms.TextInput(attrs={'class': 'form-control'}),
            'rules': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ScoreForm(forms.Form):
    clarity = forms.IntegerField(min_value=0, max_value=25,
        widget=forms.NumberInput(attrs={'class': 'form-control'}))
    content_quality = forms.IntegerField(min_value=0, max_value=25,
        widget=forms.NumberInput(attrs={'class': 'form-control'}))
    confidence = forms.IntegerField(min_value=0, max_value=25,
        widget=forms.NumberInput(attrs={'class': 'form-control'}))
    engagement = forms.IntegerField(min_value=0, max_value=25,
        widget=forms.NumberInput(attrs={'class': 'form-control'}))
    feedback = forms.CharField(required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))


class AnnouncementForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Announcement title...'})
    )
    body = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write your announcement...'})
    )


class TutorQualificationForm(forms.Form):
    """Allow tutors to update their expertise/qualification on their application."""
    expertise = forms.ChoiceField(
        choices=(
            ('', 'Select Area of Expertise'),
            ('Spoken English', 'Spoken English'),
            ('Public Speaking', 'Public Speaking'),
            ('Grammar', 'Grammar'),
            ('Vocabulary', 'Vocabulary'),
            ('Business English', 'Business English'),
            ('Interview Preparation', 'Interview Preparation'),
            ('IELTS/TOEFL', 'IELTS/TOEFL'),
        ),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    qualification = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Qualification'})
    )
    experience_years = forms.IntegerField(
        min_value=0, max_value=50,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )


@login_required
@tutor_required
def dashboard(request):
    from django.db.models import Q
    applications = TutorApplication.objects.filter(user=request.user).select_related('college')
    # Contests created by this tutor OR assigned to this tutor
    my_contests = Contest.objects.filter(
        Q(created_by=request.user) | Q(assigned_tutor=request.user)
    ).distinct()
    total_submissions = Submission.objects.filter(contest__in=my_contests).count()
    total_students = Submission.objects.filter(
        contest__in=my_contests
    ).values('student').distinct().count()

    context = {
        'applications': applications,
        'my_contests': my_contests[:5],
        'total_contests': my_contests.count(),
        'total_submissions': total_submissions,
        'total_students': total_students,
    }
    return render(request, 'tutor/dashboard.html', context)


@login_required
@tutor_required
def update_qualifications(request):
    """Allow tutor to update their most recent application's qualifications."""
    application = TutorApplication.objects.filter(user=request.user).order_by('-applied_at').first()
    if not application:
        messages.error(request, 'No tutor application found.')
        return redirect('tutor:dashboard')

    form = TutorQualificationForm(request.POST or None, initial={
        'expertise': application.expertise,
        'qualification': application.qualification,
        'experience_years': application.experience_years,
    })
    if request.method == 'POST' and form.is_valid():
        application.expertise = form.cleaned_data['expertise']
        application.qualification = form.cleaned_data['qualification']
        application.experience_years = form.cleaned_data['experience_years']
        application.save()
        messages.success(request, 'Qualifications updated successfully!')
        return redirect('tutor:dashboard')
    return render(request, 'tutor/update_qualifications.html', {'form': form, 'application': application})


@login_required
@tutor_required
def create_contest(request):
    has_approval = TutorApplication.objects.filter(user=request.user, status='approved').exists()
    if not has_approval:
        messages.warning(request, 'Your tutor application must be approved by at least one college before requesting contests.')
        return redirect('tutor:dashboard')

    form = ContestRequestForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        contest_req = form.save(commit=False)
        contest_req.tutor = request.user
        # college is now handled by the form automatically
        #sends the contest request
        contest_req.save()
        messages.success(request, f'Contest request "{contest_req.title}" submitted successfully!')
        return redirect('tutor:my_contests')
    return render(request, 'tutor/create_contest.html', {'form': form, 'is_request': True})


@login_required
@tutor_required
def my_contests(request):
# Created contests
# Assigned contests
# Pending requests
    from django.db.models import Q
    contests = Contest.objects.filter(
        Q(created_by=request.user) | Q(assigned_tutor=request.user)
    ).distinct().order_by('-created_at')
    
    contest_requests = ContestRequest.objects.filter(
        tutor=request.user, status__in=['pending', 'rejected']
    ).order_by('-created_at')

    return render(request, 'tutor/my_contests.html', {
        'contests': contests,
        'contest_requests': contest_requests
    })


@login_required
@tutor_required
def contest_submissions(request, pk):
    from django.db.models import Q
    contest = get_object_or_404(
        Contest, pk=pk
    )
    # Allow access if tutor created it OR was assigned to it
    if contest.created_by != request.user and contest.assigned_tutor != request.user:
        messages.error(request, 'You do not have permission to view this contest\'s submissions.')
        return redirect('tutor:my_contests')
    submissions = contest.submissions.order_by('-score', 'submitted_at')
    return render(request, 'tutor/submissions.html', {'contest': contest, 'submissions': submissions})


@login_required
@tutor_required
def grade_submission(request, pk):
    from contests.models import Score
    from django.db.models import Q
    submission = get_object_or_404(Submission, pk=pk)
    contest = submission.contest
    if contest.created_by != request.user and contest.assigned_tutor != request.user:
        messages.error(request, 'You are not authorized to grade this submission.')
        return redirect('tutor:my_contests')

    form = ScoreForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        score, created = Score.objects.get_or_create(submission=submission)
        score.clarity = form.cleaned_data['clarity']
        score.content_quality = form.cleaned_data['content_quality']
        score.confidence = form.cleaned_data['confidence']
        score.engagement = form.cleaned_data['engagement']
        score.graded_by = request.user
        score.save()
        submission.feedback = form.cleaned_data.get('feedback', '')
        submission.save()
        messages.success(request, 'Submission graded successfully!')
        return redirect('tutor:contest_submissions', pk=submission.contest.pk)
    return render(request, 'tutor/grade.html', {'submission': submission, 'form': form})


@login_required
@tutor_required
def edit_contest(request, pk):
    from django.db.models import Q
    contest = get_object_or_404(Contest, pk=pk)
    if contest.created_by != request.user and contest.assigned_tutor != request.user:
        messages.error(request, 'You can only edit contests you manage.')
        return redirect('tutor:my_contests')
    form = ContestForm(request.POST or None, instance=contest)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Contest updated!')
        return redirect('tutor:my_contests')
    return render(request, 'tutor/create_contest.html', {'form': form, 'edit': True, 'contest': contest})


@login_required
@tutor_required
def toggle_contest_status(request, pk):
    from django.db.models import Q
    contest = get_object_or_404(Contest, pk=pk)
    if contest.created_by != request.user and contest.assigned_tutor != request.user:
        messages.error(request, 'You do not have permission to modify this contest.')
        return redirect('tutor:my_contests')
    if contest.status == 'open':
        contest.status = 'closed'
        messages.info(request, f'Contest "{contest.title}" is now closed.')
    else:
        contest.status = 'open'
        messages.success(request, f'Contest "{contest.title}" is now open.')
    contest.save()
    return redirect('tutor:my_contests')


@login_required
@tutor_required
def post_announcement(request):
    """Tutor posts an announcement visible to all students."""
    from core.models import Announcement
    form = AnnouncementForm(request.POST or None)
    announcements = Announcement.objects.filter(posted_by=request.user).order_by('-created_at')
    if request.method == 'POST' and form.is_valid():
        Announcement.objects.create(
            posted_by=request.user,
            title=form.cleaned_data['title'],
            body=form.cleaned_data['body'],
        )
        messages.success(request, 'Announcement posted!')
        return redirect('tutor:announcements')
    return render(request, 'tutor/announcements.html', {'form': form, 'announcements': announcements})


from django.views.decorators.http import require_POST
from college.models import College

@login_required
@tutor_required
def college_list(request):
    colleges = College.objects.filter(is_active=True)
    # Get all applications for this tutor mapped by college ID
    user_apps = TutorApplication.objects.filter(user=request.user).exclude(college__isnull=True)
    app_status_map = {app.college_id: app.status for app in user_apps}
    
    # Attach status to each college object for the template
    for college in colleges:
        college.request_status = app_status_map.get(college.id, 'not_applied')
        
    return render(request, 'tutor/colleges.html', {'colleges': colleges})

@login_required
@tutor_required
def apply_to_college(request, college_id):
    college = get_object_or_404(College, id=college_id)
    
    # Check if application already exists
    if TutorApplication.objects.filter(user=request.user, college=college).exists():
        messages.warning(request, f'You have already applied to {college.name}.')
        return redirect('tutor:college_list')
        
    # Get the initial generalized application to copy expertise info initially
    base_app = TutorApplication.objects.filter(user=request.user, college__isnull=True).first()
    
    form = TutorQualificationForm(request.POST or None, initial={
        'expertise': base_app.expertise if base_app else '',
        'qualification': base_app.qualification if base_app else '',
        'experience_years': base_app.experience_years if base_app else 0,
    })
    
    if request.method == 'POST' and form.is_valid():
        TutorApplication.objects.create(
            user=request.user,
            college=college,
            expertise=form.cleaned_data['expertise'],
            qualification=form.cleaned_data['qualification'],
            experience_years=form.cleaned_data['experience_years'],
            status='pending'
        )
        messages.success(request, f'Application sent to {college.name} successfully!')
        return redirect('tutor:college_list')
        
    return render(request, 'tutor/apply_college.html', {'form': form, 'college': college})

