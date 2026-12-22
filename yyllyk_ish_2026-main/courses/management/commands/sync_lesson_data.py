import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from courses.models import Course, Lesson


class Command(BaseCommand):
    help = "Replace SQLite course and lesson data from lesson_data.json"

    @transaction.atomic
    def handle(self, *args, **options):
        data_path = Path(__file__).resolve().parents[2] / "lesson_data.json"
        with data_path.open(encoding="utf-8") as data_file:
            courses_data = json.load(data_file)

        valid_ids = {course["id"] for course in courses_data}
        Course.objects.exclude(id__in=valid_ids).delete()

        for course_position, course_data in enumerate(courses_data):
            course, _ = Course.objects.update_or_create(
                id=course_data["id"],
                defaults={
                    "title": course_data["title"],
                    "intro": course_data["intro"],
                    "position": course_position,
                },
            )
            existing = set(course.lessons.values_list("slug", flat=True))
            incoming = {lesson["slug"] for lesson in course_data["steps"]}
            course.lessons.exclude(slug__in=incoming).delete()

            for lesson_position, lesson_data in enumerate(course_data["steps"]):
                Lesson.objects.update_or_create(
                    course=course,
                    slug=lesson_data["slug"],
                    defaults={
                        "position": lesson_position,
                        "title": lesson_data["title"],
                        "text": lesson_data["text"],
                        "example": lesson_data.get("example", ""),
                        "task": lesson_data.get("task", ""),
                        "hint": lesson_data.get("hint", ""),
                        "check_pattern": lesson_data.get("check", ""),
                        "command_notes": lesson_data.get("command_notes", {}),
                    },
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Synced {len(courses_data)} courses and "
                f"{sum(len(course['steps']) for course in courses_data)} lessons."
            )
        )
