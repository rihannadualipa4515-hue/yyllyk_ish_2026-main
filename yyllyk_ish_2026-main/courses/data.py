import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def get_courses():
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
