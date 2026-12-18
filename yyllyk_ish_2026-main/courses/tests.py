from django.test import TestCase
from django.urls import reverse

from .data import get_courses


class CoursePagesTests(TestCase):
    def test_home_lists_all_courses(self):
        response = self.client.get(reverse("courses:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Git")
        self.assertContains(response, "GitHub")
        self.assertContains(response, "Docker")
        self.assertContains(response, "Django Git/GitHub diplomy")

    def test_course_page_renders_lesson_and_simulator(self):
        response = self.client.get(reverse("courses:learn", args=["git"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Taslama üstünde işlemegiň kynçylyklary")
        self.assertContains(response, 'id="terminal-form"')
        self.assertContains(response, 'id="course-data"')

    def test_lesson_sidebar_contains_every_course_lesson(self):
        response = self.client.get(reverse("courses:learn", args=["git"]))

        self.assertContains(response, 'class="lesson-list"')
        self.assertEqual(
            response.content.count(b'data-lesson='),
            len(get_courses()[0]["steps"]),
        )

    def test_all_lessons_are_loaded(self):
        courses = get_courses()

        self.assertEqual(
            [course["id"] for course in courses],
            ["git", "github", "docker", "django-git-diploma"],
        )
        self.assertEqual(sum(len(course["steps"]) for course in courses), 98)

    def test_docker_course_includes_ready_django_project_example(self):
        docker_course = next(
            course for course in get_courses() if course["id"] == "docker"
        )
        lesson = docker_course["steps"][-1]

        self.assertEqual(
            lesson["slug"],
            "23-django-taslamasyny-docker-compose-bilen-isletmek",
        )
        self.assertIn("docker compose up --build -d", lesson["example"])
        response = self.client.get(
            reverse("courses:lesson", args=["docker", len(docker_course["steps"]) - 1])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Taýýar Django taslamasyny Docker Compose bilen işletmek")

    def test_unknown_course_and_lesson_return_404(self):
        self.assertEqual(self.client.get("/learn/unknown/").status_code, 404)
        self.assertEqual(self.client.get("/learn/git/999/").status_code, 404)

    def test_health_page(self):
        response = self.client.get(reverse("courses:health"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kurs sany: 4")

    def test_every_lesson_route_is_reachable(self):
        for course in get_courses():
            for step_index in range(len(course["steps"])):
                with self.subTest(course=course["id"], step=step_index):
                    response = self.client.get(
                        reverse("courses:lesson", args=[course["id"], step_index])
                    )
                    self.assertEqual(response.status_code, 200)

    def test_diploma_commands_have_explanations(self):
        courses = get_courses()
        diploma = next(course for course in courses if course["id"] == "django-git-diploma")

        for step in diploma["steps"]:
            executable_lines = [
                line
                for line in step["example"].splitlines()
                if line and not line.startswith("#")
            ]
            with self.subTest(step=step["slug"]):
                notes = step.get("command_notes", {})
                self.assertTrue(executable_lines)
                for line in executable_lines:
                    self.assertIn(line, notes)

        response = self.client.get(
            reverse("courses:lesson", args=["django-git-diploma", 0])
        )
        self.assertContains(response, "Git-iň kompýuterinizde")
