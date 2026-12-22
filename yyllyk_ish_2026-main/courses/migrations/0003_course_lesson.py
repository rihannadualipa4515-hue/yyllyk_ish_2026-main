import json
from pathlib import Path

import django.db.models.deletion
from django.db import migrations, models


def import_lesson_data(apps, schema_editor):
    Course = apps.get_model("courses", "Course")
    Lesson = apps.get_model("courses", "Lesson")
    data_path = Path(__file__).resolve().parents[1] / "lesson_data.json"

    with data_path.open(encoding="utf-8") as data_file:
        courses_data = json.load(data_file)

    for course_position, course_data in enumerate(courses_data):
        course = Course.objects.create(
            id=course_data["id"],
            title=course_data["title"],
            intro=course_data["intro"],
            position=course_position,
        )
        for lesson_position, lesson_data in enumerate(course_data["steps"]):
            Lesson.objects.create(
                course=course,
                position=lesson_position,
                title=lesson_data["title"],
                text=lesson_data["text"],
                example=lesson_data.get("example", ""),
                task=lesson_data.get("task", ""),
                hint=lesson_data.get("hint", ""),
                check_pattern=lesson_data.get("check", ""),
                slug=lesson_data["slug"],
                command_notes=lesson_data.get("command_notes", {}),
            )


class Migration(migrations.Migration):
    dependencies = [
        ("courses", "0002_create_teacher_group"),
    ]

    operations = [
        migrations.CreateModel(
            name="Course",
            fields=[
                ("id", models.CharField(max_length=50, primary_key=True, serialize=False)),
                ("title", models.CharField(max_length=200)),
                ("intro", models.TextField()),
                ("position", models.PositiveIntegerField(default=0)),
            ],
            options={"ordering": ("position", "id")},
        ),
        migrations.CreateModel(
            name="Lesson",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("position", models.PositiveIntegerField(default=0)),
                ("title", models.CharField(max_length=300)),
                ("text", models.TextField()),
                ("example", models.TextField(blank=True)),
                ("task", models.TextField(blank=True)),
                ("hint", models.TextField(blank=True)),
                ("check_pattern", models.TextField(blank=True)),
                ("slug", models.CharField(max_length=300)),
                ("command_notes", models.JSONField(blank=True, default=dict)),
                (
                    "course",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="lessons",
                        to="courses.course",
                    ),
                ),
            ],
            options={
                "ordering": ("position", "id"),
                "unique_together": {("course", "slug")},
            },
        ),
        migrations.RunPython(import_lesson_data, migrations.RunPython.noop),
    ]
