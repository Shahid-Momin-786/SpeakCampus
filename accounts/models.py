from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('college_admin', 'College Admin'),
        ('tutor', 'Tutor'),
        ('student', 'Student'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_college_admin(self):
        return self.role == 'college_admin'

    @property
    def is_tutor(self):
        return self.role == 'tutor'

    @property
    def is_student(self):
        return self.role == 'student'

    def get_dashboard_url(self):
        if self.role == 'college_admin':
            return '/college/dashboard/'
        elif self.role == 'tutor':
            return '/tutor/dashboard/'
        else:
            return '/student/dashboard/'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
