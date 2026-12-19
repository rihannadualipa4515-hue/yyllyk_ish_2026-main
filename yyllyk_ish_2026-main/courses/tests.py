import json
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .data import get_courses, get_quizzes
from .models import QuizAttempt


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


class QuizDataTests(TestCase):
    def test_quiz_questions_cover_git_and_github_lessons(self):
        quizzes = get_quizzes()
        courses = {course["id"]: course for course in get_courses()}
        self.assertEqual(set(quizzes), {"git", "github"})
        for section in ("git", "github"):
            questions = quizzes[section]["questions"]
            self.assertEqual(len({question["id"] for question in questions}), len(questions))
            self.assertTrue(all(question["section"] == section for question in questions))
            lesson_slugs = {
                step["slug"] for step in courses[section]["steps"] if "slug" in step
            }
            self.assertTrue(
                lesson_slugs.issubset(
                    {question["lesson_slug"] for question in questions}
                )
            )
            for question in questions:
                self.assertIn(question["difficulty"], {"easy", "medium", "hard"})
                source_course = (
                    courses[section]
                    if any(
                        step.get("slug") == question["lesson_slug"]
                        for step in courses[section]["steps"]
                    )
                    else courses["django-git-diploma"]
                )
                self.assertIn(
                    question["lesson_slug"],
                    {step.get("slug") for step in source_course["steps"]},
                )
                option_ids = {option["id"] for option in question["options"]}
                self.assertIn(question["correct_answer"], option_ids)
                self.assertGreaterEqual(len(option_ids), 2)


class QuizViewsTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model

        self.user = get_user_model().objects.create_user(
            username="student",
            password="test-password-123",
        )
        self.section = "git"

    def start_attempt(self):
        return self.client.post(
            reverse("courses:quiz-start", args=[self.section]),
            data=json.dumps({"section": self.section}),
            content_type="application/json",
        )

    def test_quiz_and_results_require_authentication(self):
        quiz_response = self.client.get(reverse("courses:quiz", args=["git"]))
        results_response = self.client.get(reverse("courses:results"))
        self.assertRedirects(
            quiz_response,
            f"{reverse('courses:login')}?next={reverse('courses:quiz', args=['git'])}",
        )
        self.assertRedirects(
            results_response,
            f"{reverse('courses:login')}?next={reverse('courses:results')}",
        )

    def test_start_payload_does_not_expose_correct_answers(self):
        self.client.force_login(self.user)
        quiz_page = self.client.get(reverse("courses:quiz", args=["git"]))
        self.assertEqual(quiz_page.status_code, 200)
        self.assertNotContains(quiz_page, "correct_answer")
        self.assertNotContains(quiz_page, "The correct answer is")
        info = self.client.get(reverse("courses:quiz-info", args=["git"]))
        self.assertEqual(info.status_code, 200)
        self.assertEqual(info.json()["question_count"], 24)
        self.assertEqual(info.json()["duration_seconds"], 24 * 30)
        started = self.start_attempt()
        self.assertEqual(started.status_code, 201)
        response_text = started.content.decode()
        self.assertNotIn("correct_answer", response_text)
        self.assertNotIn("explanation", response_text)
        self.assertEqual(len(started.json()["questions"]), 24)

    def test_submit_scores_correct_incorrect_and_unanswered_server_side(self):
        self.client.force_login(self.user)
        started = self.start_attempt()
        attempt_id = started.json()["attempt_id"]
        questions = started.json()["questions"]
        quiz_questions = get_quizzes()["git"]["questions"]
        answers = {
            questions[0]["id"]: quiz_questions[0]["correct_answer"],
            questions[1]["id"]: next(
                option["id"]
                for option in questions[1]["options"]
                if option["id"] != quiz_questions[1]["correct_answer"]
            ),
        }

        response = self.client.post(
            reverse("courses:quiz-submit", args=[attempt_id]),
            data=json.dumps({"answers": answers}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["correct_count"], 1)
        self.assertEqual(result["incorrect_count"], 1)
        self.assertEqual(result["unanswered_count"], 22)
        self.assertEqual(result["score"], 4.17)
        self.assertFalse(result["passed"])
        self.assertIn("correct_answer", result["questions"][0])
        attempt = QuizAttempt.objects.get(pk=attempt_id)
        self.assertEqual(attempt.user, self.user)
        self.assertEqual(attempt.submitted_answers, answers)

    def test_attempt_cannot_be_submitted_or_reviewed_by_another_user(self):
        self.client.force_login(self.user)
        attempt_id = self.start_attempt().json()["attempt_id"]
        from django.contrib.auth import get_user_model

        other_user = get_user_model().objects.create_user(
            username="other",
            password="other-password-123",
        )
        self.client.force_login(other_user)
        response = self.client.post(
            reverse("courses:quiz-submit", args=[attempt_id]),
            data=json.dumps({"answers": {}}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            self.client.get(reverse("courses:quiz-review", args=[attempt_id])).status_code,
            404,
        )

    def test_expired_attempt_is_submitted_as_unanswered(self):
        self.client.force_login(self.user)
        attempt_id = self.start_attempt().json()["attempt_id"]
        attempt = QuizAttempt.objects.get(pk=attempt_id)
        attempt.started_at = timezone.now() - timedelta(seconds=attempt.duration_seconds + 1)
        attempt.save(update_fields=["started_at"])
        response = self.client.post(
            reverse("courses:quiz-submit", args=[attempt_id]),
            data=json.dumps({"answers": {"git-01": "a"}}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["correct_count"], 0)
        self.assertEqual(response.json()["unanswered_count"], 24)

    def test_passing_score_and_grade_thresholds(self):
        self.client.force_login(self.user)
        self.section = "github"
        for correct_total, expected_grade, expected_pass in (
            (27, 2, False),
            (28, 3, True),
            (34, 4, True),
            (44, 4, True),
            (45, 5, True),
        ):
            with self.subTest(correct_total=correct_total):
                started = self.start_attempt().json()
                quiz_questions = get_quizzes()["github"]["questions"]
                answers = {}
                for index, question in enumerate(started["questions"]):
                    source = quiz_questions[index]
                    answers[question["id"]] = (
                        source["correct_answer"]
                        if index < correct_total
                        else next(
                            option["id"]
                            for option in question["options"]
                            if option["id"] != source["correct_answer"]
                        )
                    )
                response = self.client.post(
                    reverse("courses:quiz-submit", args=[started["attempt_id"]]),
                    data=json.dumps({"answers": answers}),
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["grade"], expected_grade)
                self.assertEqual(response.json()["passed"], expected_pass)

    def test_results_page_only_lists_the_logged_in_users_attempts(self):
        self.client.force_login(self.user)
        attempt = self.start_attempt().json()
        self.client.post(
            reverse("courses:quiz-submit", args=[attempt["attempt_id"]]),
            data=json.dumps({"answers": {}}),
            content_type="application/json",
        )
        response = self.client.get(reverse("courses:results"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Results")
        self.assertContains(response, "Test Your Git Knowledge")
        self.assertEqual(response.context["attempts"].count(), 1)

    def test_login_and_registration_pages_render(self):
        self.assertEqual(
            self.client.get(reverse("courses:login")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("courses:register")).status_code,
            200,
        )
