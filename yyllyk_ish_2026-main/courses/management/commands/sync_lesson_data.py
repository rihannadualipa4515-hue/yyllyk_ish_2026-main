import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from courses.models import Course, Lesson


def validate_courses_data(data):
    if not isinstance(data, list) or not data:
        raise CommandError("Lesson data must be a non-empty JSON list.")

    course_ids = set()
    for course in data:
        if not isinstance(course, dict):
            raise CommandError("Each course entry must be an object.")
        if not all(
            isinstance(course.get(field), str) and course[field].strip()
            for field in ("id", "title", "intro")
        ):
            raise CommandError("Each course needs non-empty id, title and intro.")
        if course["id"] in course_ids:
            raise CommandError(f"Duplicate course id: {course['id']}")
        course_ids.add(course["id"])
        if not isinstance(course.get("steps"), list):
            raise CommandError(f"Course {course['id']} needs a steps list.")

        slugs = set()
        for lesson in course["steps"]:
            if not isinstance(lesson, dict) or not all(
                isinstance(lesson.get(field), str) and lesson[field].strip()
                for field in ("slug", "title", "text")
            ):
                raise CommandError(
                    f"Course {course['id']} has a lesson with missing required text."
                )
            if lesson["slug"] in slugs:
                raise CommandError(
                    f"Course {course['id']} has duplicate lesson slug "
                    f"{lesson['slug']}."
                )
            slugs.add(lesson["slug"])
            for field in ("example", "task", "hint", "check"):
                if field in lesson and not isinstance(lesson[field], str):
                    raise CommandError(
                        f"Lesson {lesson['slug']} field {field} must be text."
                    )
            if "command_notes" in lesson and not isinstance(
                lesson["command_notes"], dict
            ):
                raise CommandError(
                    f"Lesson {lesson['slug']} command_notes must be an object."
                )


class Command(BaseCommand):
    help = "Safely synchronize course and lesson data from lesson_data.json"

    @transaction.atomic
    def handle(self, *args, **options):
        data_path = Path(__file__).resolve().parents[2] / "lesson_data.json"
        with data_path.open(encoding="utf-8") as data_file:
            courses_data = json.load(data_file)

        validate_courses_data(courses_data)

        for course_position, course_data in enumerate(courses_data):
            course, _ = Course.objects.update_or_create(
                id=course_data["id"],
                defaults={
                    "title": course_data["title"],
                    "intro": course_data["intro"],
                    "position": course_position,
                },
            )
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
