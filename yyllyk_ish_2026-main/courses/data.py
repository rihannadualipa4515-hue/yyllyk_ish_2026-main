import json
from functools import lru_cache
from pathlib import Path

from django.db import OperationalError, ProgrammingError


@lru_cache(maxsize=1)
def get_courses():
    try:
        from .models import Course

        if Course.objects.exists():
            courses = []
            for course in Course.objects.prefetch_related("lessons").all():
                lessons = []
                for lesson in course.lessons.all():
                    lessons.append(
                        {
                            "title": lesson.title,
                            "text": lesson.text,
                            "example": lesson.example,
                            "task": lesson.task,
                            "hint": lesson.hint,
                            "check": lesson.check_pattern,
                            "slug": lesson.slug,
                            "command_notes": lesson.command_notes,
                        }
                    )
                courses.append(
                    {
                        "id": course.id,
                        "title": course.title,
                        "intro": course.intro,
                        "steps": lessons,
                    }
                )
            return courses
    except (OperationalError, ProgrammingError):
        pass

    data_path = Path(__file__).with_name("lesson_data.json")
    with data_path.open(encoding="utf-8") as data_file:
        return json.load(data_file)


@lru_cache(maxsize=1)
def get_quizzes():
    data_path = Path(__file__).with_name("quiz_data.json")
    with data_path.open(encoding="utf-8") as data_file:
        return json.load(data_file)


def get_course(course_id):
    return next((course for course in get_courses() if course["id"] == course_id), None)


def get_quiz(section):
    return get_quizzes().get(section)


def get_lesson_course(section, lesson_slug):
    preferred_course = section
    for course in get_courses():
        if course["id"] == preferred_course and any(
            step.get("slug") == lesson_slug for step in course["steps"]
        ):
            return course["id"]
    for course in get_courses():
        if any(step.get("slug") == lesson_slug for step in course["steps"]):
            return course["id"]
    return preferred_course


def get_lesson_index(course_id, lesson_slug):
    course = get_course(course_id)
    if course is None:
        return None
    return next(
        (
            index
            for index, step in enumerate(course["steps"])
            if step.get("slug") == lesson_slug
        ),
        None,
    )
