import json
import sqlite3
import tempfile
from contextlib import closing
from copy import deepcopy
from datetime import timedelta
from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .data import get_courses, get_quizzes
from .models import Course, Lesson, QuizAttempt, QuizRetakePermission


class CoursePagesTests(TestCase):
    def test_course_models_are_available_in_admin(self):
        admin_user = get_user_model().objects.create_superuser(
            username="admin-test",
            password="admin-test-password",
        )
        self.client.force_login(admin_user)

        for model_url in (
            "/admin/courses/course/",
            "/admin/courses/lesson/",
            "/admin/courses/quizattempt/",
        ):
            with self.subTest(model_url=model_url):
                response = self.client.get(model_url)
                self.assertEqual(response.status_code, 200)

    def test_lesson_data_is_stored_in_sqlite(self):
        self.assertEqual(Course.objects.count(), 4)
        self.assertEqual(Lesson.objects.count(), 98)
        self.assertTrue(Course.objects.filter(id="git").exists())
        self.assertTrue(Lesson.objects.filter(course__id="git").exists())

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
        self.assertEqual(response.json(), {"status": "ok", "course_count": 4})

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

    def test_seed_command_does_not_reset_existing_accounts_or_create_shared_passwords(self):
        existing = get_user_model().objects.create_user(
            username="222201",
            password="existing-password-that-must-not-change",
            is_staff=True,
        )
        call_command("seed_student_accounts")
        existing.refresh_from_db()
        new_user = get_user_model().objects.get(username="222202")
        self.assertTrue(existing.check_password("existing-password-that-must-not-change"))
        self.assertTrue(existing.is_staff)
        self.assertFalse(new_user.has_usable_password())

    def test_lesson_sync_is_repeatable_and_keeps_unlisted_courses(self):
        extra_course = Course.objects.create(
            id="locally-added",
            title="Locally added",
            intro="Preserve this course",
        )
        initial_lesson_count = Lesson.objects.count()
        call_command("sync_lesson_data")
        call_command("sync_lesson_data")
        self.assertEqual(Lesson.objects.count(), initial_lesson_count)
        self.assertTrue(Course.objects.filter(pk=extra_course.pk).exists())

class DatabaseBackupTests(TransactionTestCase):
    def test_sqlite_backup_command_creates_integrity_checked_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            call_command("backup_database", directory=Path(directory))
            backups = list(Path(directory).glob("db-backup-*.sqlite3"))
            self.assertEqual(len(backups), 1)
            with closing(sqlite3.connect(backups[0])) as backup:
                self.assertEqual(
                    backup.execute("PRAGMA integrity_check").fetchone()[0],
                    "ok",
                )
                self.assertGreater(
                    backup.execute("SELECT COUNT(*) FROM courses_course").fetchone()[0],
                    0,
                )


class QuizDataTests(TestCase):
    def test_quiz_questions_cover_git_and_github_lessons(self):
        quizzes = get_quizzes()
        courses = {course["id"]: course for course in get_courses()}
        self.assertEqual(set(quizzes), {"git", "github", "docker"})
        for section in ("git", "github", "docker"):
            questions = quizzes[section]["questions"]
            self.assertEqual(len({question["id"] for question in questions}), len(questions))
            self.assertTrue(all(question["section"] == section for question in questions))
            source_course = courses[section]
            lesson_slugs = {
                step["slug"] for step in source_course["steps"] if "slug" in step
            }
            self.assertTrue(
                lesson_slugs.issubset(
                    {question["lesson_slug"] for question in questions}
                )
            )
            for question in questions:
                self.assertIn(question["difficulty"], {"easy", "medium", "hard"})
                source_course = next(
                    (
                        course
                        for course in courses.values()
                        if any(
                            step.get("slug") == question["lesson_slug"]
                            for step in course["steps"]
                        )
                    ),
                    None,
                )
                self.assertIsNotNone(source_course)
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

    def test_completed_attempt_requires_admin_permission_for_retake(self):
        self.client.force_login(self.user)
        started = self.start_attempt()
        attempt_id = started.json()["attempt_id"]
        submitted = self.client.post(
            reverse("courses:quiz-submit", args=[attempt_id]),
            data=json.dumps({"answers": {}}),
            content_type="application/json",
        )
        self.assertEqual(submitted.status_code, 200)

        blocked = self.start_attempt()
        self.assertEqual(blocked.status_code, 403)

        permission = QuizRetakePermission.objects.create(
            user=self.user,
            section="git",
            allowed=True,
        )
        allowed = self.start_attempt()
        self.assertEqual(allowed.status_code, 201)
        permission.refresh_from_db()
        self.assertFalse(permission.allowed)

    def test_starting_again_reuses_unfinished_attempt(self):
        self.client.force_login(self.user)
        first = self.start_attempt()
        second = self.start_attempt()
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(
            second.json()["attempt_id"],
            first.json()["attempt_id"],
        )
        self.assertEqual(QuizAttempt.objects.filter(user=self.user).count(), 1)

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
        self.assertNotContains(quiz_page, "Dogry jogap:")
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

    def test_docker_quiz_is_saved_and_visible_in_student_results(self):
        self.client.force_login(self.user)
        info = self.client.get(reverse("courses:quiz-info", args=["docker"]))
        self.assertEqual(info.status_code, 200)
        self.assertEqual(info.json()["question_count"], 23)

        started = self.client.post(
            reverse("courses:quiz-start", args=["docker"]),
            data=json.dumps({"section": "docker"}),
            content_type="application/json",
        )
        self.assertEqual(started.status_code, 201)
        questions = started.json()["questions"]
        self.assertNotIn("correct_answer", started.content.decode())
        correct_answer = get_quizzes()["docker"]["questions"][0]["correct_answer"]
        submitted = self.client.post(
            reverse("courses:quiz-submit", args=[started.json()["attempt_id"]]),
            data=json.dumps({"answers": {questions[0]["id"]: correct_answer}}),
            content_type="application/json",
        )
        self.assertEqual(submitted.status_code, 200)
        self.assertEqual(submitted.json()["section"], "docker")
        self.assertEqual(submitted.json()["correct_count"], 1)

        attempt = QuizAttempt.objects.get(pk=started.json()["attempt_id"])
        self.assertEqual(attempt.section, "docker")
        self.assertEqual(attempt.user, self.user)
        self.assertEqual(attempt.submitted_answers, {questions[0]["id"]: correct_answer})
        results = self.client.get(reverse("courses:results"))
        self.assertContains(results, "Docker bilimleriňizi barlaň")
        review = self.client.get(reverse("courses:quiz-review", args=[attempt.id]))
        self.assertEqual(review.status_code, 200)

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

    def test_invalid_quiz_answers_are_rejected_and_completed_result_is_immutable(self):
        self.client.force_login(self.user)
        attempt_id = self.start_attempt().json()["attempt_id"]
        submit_url = reverse("courses:quiz-submit", args=[attempt_id])
        invalid = self.client.post(
            submit_url,
            data=json.dumps({"answers": {"not-a-question": "a"}}),
            content_type="application/json",
        )
        self.assertEqual(invalid.status_code, 400)

        valid = self.client.post(
            submit_url,
            data=json.dumps({"answers": {"git-01": "a"}}),
            content_type="application/json",
        )
        self.assertEqual(valid.status_code, 200)
        duplicate = self.client.post(
            submit_url,
            data=json.dumps({"answers": {"git-01": "not-an-option"}}),
            content_type="application/json",
        )
        self.assertEqual(duplicate.status_code, 200)
        self.assertEqual(duplicate.json()["score"], valid.json()["score"])
        self.assertEqual(
            QuizAttempt.objects.get(pk=attempt_id).submitted_answers,
            {"git-01": "a"},
        )

    def test_quiz_start_is_rate_limited(self):
        self.client.force_login(self.user)
        for attempt_number in range(5):
            with self.subTest(attempt_number=attempt_number):
                self.assertIn(self.start_attempt().status_code, (200, 201))
        limited = self.start_attempt()
        self.assertEqual(limited.status_code, 429)
        self.assertEqual(limited.json()["error"], "Haýyşlaryň sany çäklendirildi. Biraz garaşyň.")

    def test_login_requires_csrf_token(self):
        csrf_client = Client(enforce_csrf_checks=True)
        response = csrf_client.post(
            reverse("courses:login"),
            {"username": "student", "password": "test-password-123"},
        )
        self.assertEqual(response.status_code, 403)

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
                if QuizAttempt.objects.filter(
                    user=self.user,
                    section="github",
                    completed_at__isnull=False,
                ).exists():
                    permission, _ = QuizRetakePermission.objects.get_or_create(
                        user=self.user,
                        section="github",
                    )
                    permission.allowed = True
                    permission.save(update_fields=["allowed"])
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
        self.assertContains(response, "Netijelerim")
        self.assertContains(response, "Git bilimleriňizi barlaň")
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


class TeacherDashboardTests(TestCase):
    def setUp(self):
        self.teacher_group, _ = Group.objects.get_or_create(name="teacher")
        self.teacher = get_user_model().objects.create_user(
            username="teacher",
            password="teacher-password-123",
            first_name="T",
            last_name="Eacher",
        )
        self.teacher.groups.add(self.teacher_group)
        self.alice = get_user_model().objects.create_user(
            username="alice",
            password="student-password-123",
            first_name="Alice",
            last_name="Smith",
        )
        self.bob = get_user_model().objects.create_user(
            username="bob",
            password="student-password-456",
            first_name="Bob",
            last_name="Jones",
        )

    def create_attempt(
        self,
        user,
        section,
        questions,
        submitted_answers,
        correct_count,
        incorrect_count,
        unanswered_count,
        score,
        passed,
        grade,
    ):
        return QuizAttempt.objects.create(
            user=user,
            section=section,
            completed_at=timezone.now(),
            duration_seconds=60,
            total_questions=len(questions),
            question_snapshot=questions,
            submitted_answers=submitted_answers,
            correct_count=correct_count,
            incorrect_count=incorrect_count,
            unanswered_count=unanswered_count,
            score=score,
            passed=passed,
            grade=grade,
        )

    def test_only_teacher_group_can_open_teacher_views(self):
        dashboard_url = reverse("courses:teacher-dashboard")
        results_url = reverse("courses:teacher-results")
        self.assertRedirects(
            self.client.get(dashboard_url),
            f"{reverse('courses:login')}?next={dashboard_url}",
        )

        self.client.force_login(self.alice)
        self.assertEqual(self.client.get(dashboard_url).status_code, 403)
        self.assertEqual(self.client.get(results_url).status_code, 403)
        student_home = self.client.get(reverse("courses:index"))
        self.assertNotContains(student_home, "Mugallym paneli")

        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get(dashboard_url).status_code, 200)
        self.assertContains(self.client.get(reverse("courses:index")), "Mugallym paneli")

    def test_dashboard_uses_student_attempts_and_applies_filters(self):
        git_questions = deepcopy(get_quizzes()["git"]["questions"][:2])
        github_questions = deepcopy(get_quizzes()["github"]["questions"][:2])
        self.create_attempt(
            self.alice, "git", git_questions,
            {"git-01": git_questions[0]["correct_answer"]},
            1, 0, 1, 50, True, 3,
        )
        self.create_attempt(
            self.bob, "github", github_questions,
            {"github-01": "b", "github-02": "b"},
            0, 2, 0, 0, False, 2,
        )
        self.create_attempt(
            self.teacher, "git", git_questions,
            {"git-01": git_questions[0]["correct_answer"]},
            1, 0, 1, 50, True, 3,
        )

        self.client.force_login(self.teacher)
        response = self.client.get(reverse("courses:teacher-dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["stats"]["student_count"], 2)
        self.assertEqual(response.context["stats"]["students_with_quiz"], 2)
        self.assertEqual(response.context["stats"]["attempt_count"], 2)
        self.assertEqual(response.context["stats"]["git_attempts"], 1)
        self.assertEqual(response.context["stats"]["github_attempts"], 1)
        self.assertEqual(response.context["stats"]["passed_students"], 1)
        self.assertEqual(response.context["stats"]["failed_students"], 1)
        self.assertContains(response, "Alice Smith")
        self.assertNotContains(response, "teacher-password-123")

        filtered = self.client.get(
            reverse("courses:teacher-results"),
            {"section": "github", "status": "failed", "q": "bob"},
        )
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(filtered.context["page_obj"].paginator.count, 1)
        self.assertContains(filtered, "bob")
        self.assertNotContains(filtered, "alice")

        report = self.client.get(
            reverse("courses:teacher-report", args=["github"])
        )
        self.assertEqual(report.status_code, 200)
        self.assertEqual(report.context["stats"]["attempt_count"], 1)

        students = self.client.get(reverse("courses:teacher-students"))
        self.assertEqual(students.status_code, 200)
        self.assertEqual(students.context["page_obj"].paginator.count, 2)
        student_detail = self.client.get(
            reverse("courses:teacher-student-detail", args=[self.alice.id])
        )
        self.assertEqual(student_detail.status_code, 200)
        self.assertEqual(student_detail.context["stats"]["total"], 1)

    def test_docker_attempt_appears_in_teacher_report_and_filter(self):
        docker_question = deepcopy(get_quizzes()["docker"]["questions"][0])
        self.create_attempt(
            self.alice,
            "docker",
            [docker_question],
            {docker_question["id"]: docker_question["correct_answer"]},
            1,
            0,
            0,
            100,
            True,
            5,
        )
        self.client.force_login(self.teacher)

        report = self.client.get(
            reverse("courses:teacher-report", args=["docker"])
        )
        self.assertEqual(report.status_code, 200)
        self.assertEqual(report.context["stats"]["docker_attempts"], 1)
        self.assertContains(report, "Docker testi hasabaty")

        filtered = self.client.get(
            reverse("courses:teacher-results"),
            {"section": "docker"},
        )
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(filtered.context["page_obj"].paginator.count, 1)
        self.assertContains(filtered, "Docker")

    def test_teacher_attempt_review_uses_saved_question_and_submitted_answer(self):
        historical_question = {
            "id": "historical-q1",
            "text": "Question exactly as shown in the old attempt",
            "options": [
                {"id": "a", "text": "Old correct choice"},
                {"id": "b", "text": "Old selected choice"},
            ],
            "correct_answer": "a",
            "explanation": "Explanation saved with that attempt.",
            "lesson_slug": "giris",
            "lesson_course": "github",
            "difficulty": "easy",
        }
        attempt = self.create_attempt(
            self.alice,
            "github",
            [historical_question],
            {"historical-q1": "b"},
            0,
            1,
            0,
            0,
            False,
            2,
        )
        self.client.force_login(self.teacher)
        response = self.client.get(
            reverse("courses:teacher-attempt-detail", args=[attempt.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Question exactly as shown in the old attempt")
        self.assertContains(response, "Old selected choice")
        self.assertContains(response, "Old correct choice")
        self.assertContains(response, "Talyp jogaby nädogry.")
        self.assertContains(response, "Explanation saved with that attempt.")
        self.assertContains(response, "is-wrong")
        self.assertContains(response, "is-correct")

    def test_student_cannot_open_another_students_teacher_detail_or_results(self):
        questions = deepcopy(get_quizzes()["git"]["questions"][:1])
        alice_attempt = self.create_attempt(
            self.alice, "git", questions,
            {"git-01": questions[0]["correct_answer"]},
            1, 0, 0, 100, True, 5,
        )
        bob_questions = deepcopy(get_quizzes()["github"]["questions"][:1])
        self.create_attempt(
            self.bob, "github", bob_questions,
            {"github-01": "b"},
            0, 1, 0, 0, False, 2,
        )
        self.client.force_login(self.alice)
        self.assertEqual(
            self.client.get(
                reverse("courses:teacher-attempt-detail", args=[alice_attempt.id])
            ).status_code,
            403,
        )
        own_results = self.client.get(reverse("courses:results"))
        self.assertEqual(own_results.context["attempts"].count(), 1)
        self.assertContains(own_results, "Git bilimleriňizi barlaň")
