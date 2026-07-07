from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django import forms
from .models import CustomUser
from college.models import College, CollegeProfile
from student.models import StudentProfile


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'role')


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'phone', 'bio', 'profile_picture')


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class StudentRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    college = forms.ModelChoiceField(
        queryset=College.objects.filter(is_active=True),
        required=True,
        empty_label="Select your college...",
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text="Choose the college you belong to."
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not field.widget.attrs.get('class'):
                field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'student'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class TutorRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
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
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Qualification (e.g. M.A. English)'})
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not field.widget.attrs.get('class'):
                field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'tutor'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class CollegeAdminRegisterForm(UserCreationForm):
    """
    Registers a new college admin and creates their College entity simultaneously.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Admin Email'})
    )
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    institution_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'College / Institution Name'})
    )
    college_address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Street Address (optional)'})
    )
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    state = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State / Province'})
    )
    contact_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 98765 43210'})
    )
    website = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.yourcollege.edu (optional)'})
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not field.widget.attrs.get('class'):
                field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'college_admin'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

    def save_college(self):
        """Creates and returns the College object from cleaned form data."""
        return College.objects.create(
            name=self.cleaned_data['institution_name'],
            address=self.cleaned_data.get('college_address', ''),
            city=self.cleaned_data.get('city', ''),
            state=self.cleaned_data.get('state', ''),
            contact_number=self.cleaned_data.get('contact_number', ''),
            website=self.cleaned_data.get('website', ''),
        )


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'phone', 'bio', 'profile_picture')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class TutorProfileUpdateForm(forms.Form):
    """Allows tutors to update their expertise/qualification after registration."""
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


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ('institution', 'year_of_study')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class CollegeProfileForm(forms.ModelForm):
    class Meta:
        model = CollegeProfile
        fields = ('institution_name', 'designation')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
