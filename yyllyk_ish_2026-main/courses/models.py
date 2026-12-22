from django.conf import settings
from django.db import models


class Course(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    title = models.CharField(max_length=200)
    intro = models.TextField()
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("position", "id")

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    position = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=300)
    text = models.TextField()
    example = models.TextField(blank=True)
    task = models.TextField(blank=True)
    hint = models.TextField(blank=True)
    check_pattern = models.TextField(blank=True)
    slug = models.CharField(max_length=300)
    command_notes = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ("position", "id")
        unique_together = ("course", "slug")

    def __str__(self):
        return self.title


class QuizAttempt(models.Model):
    SECTION_CHOICES = (
        ("git", "Git"),
        ("github", "GitHub"),
        ("docker", "Docker"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_attempts",
    )
    section = models.CharField(max_length=10, choices=SECTION_CHOICES)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField()
    total_questions = models.PositiveIntegerField()
    question_snapshot = models.JSONField()
    submitted_answers = models.JSONField(default=dict)
    correct_count = models.PositiveIntegerField(default=0)
    incorrect_count = models.PositiveIntegerField(default=0)
    unanswered_count = models.PositiveIntegerField(default=0)
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    passed = models.BooleanField(default=False)
    grade = models.PositiveSmallIntegerField(default=2)

    class Meta:
        ordering = ("-completed_at", "-started_at")

    def __str__(self):
        return f"{self.user} — {self.section} ({self.score}%)"


class QuizRetakePermission(models.Model):
    SECTION_CHOICES = (
        ("git", "Git"),
        ("github", "GitHub"),
        ("docker", "Docker"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_retake_permissions",
    )
    section = models.CharField(max_length=10, choices=SECTION_CHOICES)
    allowed = models.BooleanField(default=False)
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_quiz_retake_permissions",
    )
    granted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "section")
        ordering = ("user__username", "section")

    def __str__(self):
        status = "rugsat berildi" if self.allowed else "rugsat ýok"
        return f"{self.user} — {self.section} ({status})"
