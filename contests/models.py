from django.db import models
from django.conf import settings


class Contest(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('completed', 'Completed'),
    )
    CATEGORY_CHOICES = (
        ('speech', 'Public Speech'),
        ('extempore', 'Extempore'),
        ('storytelling', 'Storytelling'),
        ('presentation', 'Presentation'),
        ('poetry', 'Poetry Recitation'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='speech')
    college = models.ForeignKey(
        'college.College',
        on_delete=models.CASCADE,
        related_name='contests',
        null=True, blank=True
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_contests'
    )
    assigned_tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_contests',
        help_text="Tutor assigned by college admin to evaluate this contest."
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    deadline = models.DateTimeField()
    max_participants = models.PositiveIntegerField(default=50)
    prize_description = models.CharField(max_length=500, blank=True)
    rules = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        #latest contest first
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def submission_count(self):
        return self.submissions.count()

    @property
    def is_open(self):
        return self.status == 'open'


class Submission(models.Model):
    #Student -> contest me entry deta hai

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submissions'
    )#Kisne submit kiya
    contest = models.ForeignKey(
        Contest,
        on_delete=models.CASCADE,
        related_name='submissions'
    )#kis contest me 
    title = models.CharField(max_length=200)
    content = models.TextField(help_text="Your speech/presentation text content")
    audio_file = models.FileField(upload_to='submissions/audio/', null=True, blank=True)
    video_file = models.FileField(upload_to='submissions/video/', null=True, blank=True)
    score = models.PositiveIntegerField(default=0)
    feedback = models.TextField(blank=True)
    rank = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_graded = models.BooleanField(default=False)

    class Meta:
        # 1 student -> 1 contest -> 1 submission allowed
        unique_together = ('student', 'contest')
        #higest score first
        ordering = ['-score', 'submitted_at']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.contest.title}"


class Score(models.Model):
    submission = models.OneToOneField(Submission, on_delete=models.CASCADE, related_name='score_detail')
    clarity = models.PositiveIntegerField(default=0)  # 0-25
    content_quality = models.PositiveIntegerField(default=0)  # 0-25
    confidence = models.PositiveIntegerField(default=0)  # 0-25
    engagement = models.PositiveIntegerField(default=0)  # 0-25
    total = models.PositiveIntegerField(default=0)  # auto-calculated
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='graded_scores'
    )
    graded_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        #calculate the score and save it
        self.total = self.clarity + self.content_quality + self.confidence + self.engagement
        super().save(*args, **kwargs)
        # Update submission score
        self.submission.score = self.total
        self.submission.is_graded = True
        self.submission.save()

    def __str__(self):
        return f"Score for {self.submission}"


class ContestRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    college = models.ForeignKey('college.College', on_delete=models.CASCADE)
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30)
    proposed_deadline = models.DateTimeField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} by {self.tutor.get_full_name()} ({self.get_status_display()})"
