from django.contrib import admin
from django.utils import timezone

from .models import Course, Lesson, QuizAttempt, QuizRetakePermission


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "position")
    search_fields = ("id", "title", "intro")
    ordering = ("position", "id")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "position", "slug")
    list_filter = ("course",)
    search_fields = ("title", "slug", "text", "course__title")
    ordering = ("course__position", "position")


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "section",
        "completed_at",
        "score",
        "correct_count",
        "passed",
    )
    list_filter = ("section", "passed", "completed_at")
    search_fields = ("user__username", "user__first_name", "user__last_name")
    readonly_fields = ("started_at", "completed_at")


@admin.register(QuizRetakePermission)
class QuizRetakePermissionAdmin(admin.ModelAdmin):
    list_display = ("user", "section", "allowed", "granted_by", "granted_at")
    list_filter = ("section", "allowed")
    search_fields = ("user__username", "user__first_name", "user__last_name")
    fields = ("user", "section", "allowed")

    def save_model(self, request, obj, form, change):
        if obj.allowed:
            obj.granted_by = request.user
            obj.granted_at = timezone.now()
        else:
            obj.granted_by = None
            obj.granted_at = None
        super().save_model(request, obj, form, change)
