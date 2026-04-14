from django.db import models
from django.conf import settings


class TutorApplication(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tutor_applications'
    )
    college = models.ForeignKey(
        'college.College',
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='tutor_applications'
    )
    expertise = models.CharField(max_length=200)
    qualification = models.CharField(max_length=200)
    experience_years = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reviewed_applications'
    )
    rejection_reason = models.TextField(blank=True)

    class Meta:
        unique_together = ('user', 'college')

    def __str__(self):
        college_name = self.college.name if self.college else 'General'
        return f"{self.user.get_full_name()} → {college_name} ({self.status})"


class TutorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tutor_profile')
    college = models.ForeignKey(
        'college.College',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='tutors'
    )
    total_contests = models.PositiveIntegerField(default=0)
    total_students = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Tutor: {self.user.get_full_name()}"
