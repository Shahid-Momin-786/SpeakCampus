from django.db import models
from django.conf import settings
import string, random


def generate_college_code():
    """Generate a random 8-character alphanumeric college code."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


class College(models.Model):
    """Central college entity. All students, tutors, and contests are scoped to a college."""
    name = models.CharField(max_length=200)
    code = models.CharField(
        max_length=20,
        unique=True,
        default=generate_college_code,
        help_text="Unique code students use to register under this college."
    )
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    contact_number = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class CollegeProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='college_profile')
    college = models.OneToOneField(College, on_delete=models.SET_NULL, null=True, blank=True, related_name='profile')
    institution_name = models.CharField(max_length=200, default='SpeakCampus University')
    designation = models.CharField(max_length=100, default='Administrator')

    def __str__(self):
        return f"Admin: {self.user.get_full_name()}"
