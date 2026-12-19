from django.conf import settings
from django.db import models


class QuizAttempt(models.Model):
    SECTION_CHOICES = (
        ("git", "Git"),
        ("github", "GitHub"),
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
