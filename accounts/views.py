from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import (
    LoginForm, StudentRegisterForm, TutorRegisterForm,
    ProfileUpdateForm, CollegeAdminRegisterForm
)
from college.models import College, CollegeProfile
from tutor.models import TutorApplication
from student.models import StudentProfile
from .forms import StudentProfileForm, CollegeProfileForm, TutorProfileUpdateForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    form = LoginForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = authenticate(request, username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                if not user.is_active:
                    messages.error(request, 'Your account has been deactivated.')
                    return render(request, 'accounts/login.html', {'form': form})
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect(user.get_dashboard_url())
            else:
                messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


def register_student(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    form = StudentRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        StudentProfile.objects.create(user=user, college=form.cleaned_data.get('college'))
        login(request, user)
        messages.success(request, 'Account created! Welcome to SpeakCampus!')
        return redirect('student:dashboard')
    return render(request, 'accounts/register_student.html', {'form': form})


def register_tutor(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    form = TutorRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        TutorApplication.objects.create(
            user=user,
            expertise=form.cleaned_data['expertise'],
            qualification=form.cleaned_data['qualification'],
        )
        login(request, user)
        messages.success(request, 'Registration successful! Your tutor application is pending approval.')
        return redirect('tutor:dashboard')
    return render(request, 'accounts/register_tutor.html', {'form': form})


def register_college(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())
    form = CollegeAdminRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        college = College.objects.create(
            name=form.cleaned_data['institution_name'],
            address=form.cleaned_data.get('college_address', ''),
        )
        CollegeProfile.objects.create(user=user, college=college,
                                      institution_name=form.cleaned_data['institution_name'])
        login(request, user)
        messages.success(request, f'College "{college.name}" registered! Code: {college.code}')
        return redirect('college:dashboard')
    return render(request, 'accounts/register_college.html', {'form': form})


# ── compact card stats (logical & balanced for avatar card) ────────────────

def _card_stats(user):
    """Return a compact dict with logical data points for the profile avatar card."""
    if user.is_student:
        from contests.models import Submission
        from django.db.models import Avg, Max
        graded = Submission.objects.filter(student=user, is_graded=True)
        agg = graded.aggregate(avg=Avg('score'), best=Max('score'))
        total_subs = Submission.objects.filter(student=user).count()
        recent = Submission.objects.filter(student=user).select_related('contest').order_by('-submitted_at')[:2]
        rank = user.student_profile.rank if hasattr(user, 'student_profile') else None
        
        return {
            'avg_score': round(agg['avg'] or 0, 1),
            'best_score': agg['best'] or 0,
            'total_subs': total_subs,
            'rank': rank or 'N/A',
            'recent_subs': recent,
        }

    elif user.is_tutor:
        from contests.models import Contest, Submission, Score
        from django.db.models import Avg, Q
        
        approved = TutorApplication.objects.filter(user=user, status='approved').count()
        graded_scores = Score.objects.filter(graded_by=user)
        total_graded = graded_scores.count()
        avg_given = round(graded_scores.aggregate(a=Avg('total'))['a'] or 0, 1)
        
        # Students reached (unique students evaluated across all contests)
        my_contests = Contest.objects.filter(Q(created_by=user) | Q(assigned_tutor=user))
        students_reached = Submission.objects.filter(contest__in=my_contests).values('student').distinct().count()
        
        recent_graded = graded_scores.select_related(
            'submission__student', 'submission__contest'
        ).order_by('-graded_at')[:2]
        
        return {
            'approved_colleges': approved,
            'students_reached': students_reached,
            'total_graded': total_graded,
            'avg_given': avg_given,
            'recent_graded': recent_graded,
        }

    elif user.is_college_admin:
        from contests.models import Contest
        college = getattr(getattr(user, 'college_profile', None), 'college', None)
        if college:
            total_students = user.__class__.objects.filter(
                role='student', student_profile__college=college).count()
            active_tutors = user.__class__.objects.filter(
                role='tutor', is_active=True, tutor_applications__status='approved', tutor_applications__college=college
            ).distinct().count()
            total_contests = Contest.objects.filter(college=college).count()
            pending_apps = TutorApplication.objects.filter(college=college, status='pending').count()
        else:
            total_students = active_tutors = total_contests = pending_apps = 0
            
        return {
            'total_students': total_students,
            'active_tutors': active_tutors,
            'total_contests': total_contests,
            'pending_apps': pending_apps,
        }

    return {}


@login_required
def profile_view(request):
    user_form = ProfileUpdateForm(request.POST or None, request.FILES or None, instance=request.user)
    role_form = None

    if request.user.is_student:
        if hasattr(request.user, 'student_profile'):
            role_form = StudentProfileForm(request.POST or None, instance=request.user.student_profile)
    elif request.user.is_college_admin:
        if hasattr(request.user, 'college_profile'):
            role_form = CollegeProfileForm(request.POST or None, instance=request.user.college_profile)
    elif request.user.is_tutor:
        base_app = TutorApplication.objects.filter(user=request.user, college__isnull=True).first()
        initial_data = {}
        if base_app:
            initial_data = {
                'expertise': base_app.expertise,
                'qualification': base_app.qualification,
                'experience_years': base_app.experience_years,
            }
        role_form = TutorProfileUpdateForm(request.POST or None, initial=initial_data)

    if request.method == 'POST':
        if user_form.is_valid() and (not role_form or role_form.is_valid()):
            user_form.save()
            if role_form:
                if request.user.is_tutor:
                    base_app = TutorApplication.objects.filter(user=request.user, college__isnull=True).first()
                    if base_app:
                        base_app.expertise = role_form.cleaned_data['expertise']
                        base_app.qualification = role_form.cleaned_data['qualification']
                        base_app.experience_years = role_form.cleaned_data['experience_years']
                        base_app.save()
                else:
                    role_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')

    card_stats = _card_stats(request.user)

    return render(request, 'accounts/profile.html', {
        'form': user_form,
        'role_form': role_form,
        'card_stats': card_stats,
    })
