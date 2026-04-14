from django.db import models
from django.conf import settings


class StudentProfile(models.Model):
    #1 user → 1 student profile
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    #Multiple students → 1 college
    college = models.ForeignKey(
        'college.College',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='students'
    )
    total_score = models.PositiveIntegerField(default=0)
    rank = models.PositiveIntegerField(default=0)
    contests_participated = models.PositiveIntegerField(default=0)
    contests_won = models.PositiveIntegerField(default=0)
    institution = models.CharField(max_length=200, blank=True)
    year_of_study = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Student: {self.user.get_full_name()}"
