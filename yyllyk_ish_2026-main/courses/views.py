import json
from decimal import Decimal
from json import JSONDecodeError

from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db import transaction
from django.db.models import Avg
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .data import get_course, get_courses, get_lesson_course, get_lesson_index, get_quiz
from .models import QuizAttempt, QuizRetakePermission


class TurkmenUserCreationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Ulanyjy adı"
        self.fields["password1"].label = "Parol"
        self.fields["password2"].label = "Paroly gaýtalaň"
        self.fields["username"].help_text = ""
        self.fields["password1"].help_text = ""
        self.fields["password2"].help_text = ""


class TurkmenAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Ulanyjy adı"
        self.fields["password"].label = "Parol"


def index(request):
    return render(request, "courses/index.html", {"courses": get_courses()})


def learn(request, course_id, step_index=0):
    course = get_course(course_id)
    if course is None:
        raise Http404("Kurs tapylmady")
    if step_index < 0 or step_index >= len(course["steps"]):
        raise Http404("Sapak tapylmady")

    step = course["steps"][step_index]
    command_notes = step.get("command_notes", {})
    example_items = []
    for line in step["example"].splitlines():
        if not line:
            example_items.append({"line": "", "is_comment": False, "is_empty": True, "explanation": ""})
        elif line.startswith("#"):
            example_items.append({"line": line, "is_comment": True, "is_empty": False, "explanation": ""})
        else:
            example_items.append({
                "line": line,
                "is_comment": False,
                "is_empty": False,
                "explanation": command_notes.get(line, "Bu buýrugyň awtomatiki düşünjesini görkezýär."),
            })
    return render(
        request,
        "courses/learn.html",
        {
            "courses": get_courses(),
            "course": course,
            "step": step,
            "step_index": step_index,
            "step_count": len(course["steps"]),
            "step_number": step_index + 1,
            "previous_index": step_index - 1,
            "next_index": step_index + 1,
            "has_previous": step_index > 0,
            "has_next": step_index < len(course["steps"]) - 1,
            "example_items": example_items,
            "paragraphs": step["text"].split("\n\n"),
            "check_pattern": step.get("check", ""),
        },
    )


def health(request):
    return render(request, "courses/health.html", {"course_count": len(get_courses())})


def register(request):
    if request.user.is_authenticated:
        return redirect("courses:index")
    form = TurkmenUserCreationForm(
        request.POST if request.method == "POST" else None
    )
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("courses:index")
    return render(request, "courses/register.html", {"form": form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect("courses:index")


@login_required
def quiz_page(request, section):
    quiz = get_quiz(section)
    if quiz is None:
        raise Http404("Test tapylmady")
    return render(
        request,
        "courses/quiz.html",
        {
            "section": section,
            "title": quiz["title"],
        },
    )


def _public_question(question, section):
    return {
        "id": question["id"],
        "text": question["text"],
        "options": question["options"],
        "section": section,
        "lesson_slug": question["lesson_slug"],
        "lesson_course": get_lesson_course(section, question["lesson_slug"]),
        "difficulty": question["difficulty"],
    }


def _attempt_result(attempt):
    details = []
    for question in attempt.question_snapshot:
        selected_id = attempt.submitted_answers.get(question["id"])
        correct_id = question["correct_answer"]
        details.append(
            {
                "id": question["id"],
                "text": question["text"],
                "options": question["options"],
                "selected_answer": selected_id,
                "correct_answer": correct_id,
                "is_correct": selected_id == correct_id,
                "explanation": question["explanation"],
                "lesson_slug": question["lesson_slug"],
                "lesson_course": question["lesson_course"],
                "lesson_index": get_lesson_index(
                    question["lesson_course"], question["lesson_slug"]
                ),
            }
        )
    return {
        "attempt_id": attempt.id,
        "section": attempt.section,
        "title": get_quiz(attempt.section)["title"],
        "total_questions": attempt.total_questions,
        "correct_count": attempt.correct_count,
        "incorrect_count": attempt.incorrect_count,
        "unanswered_count": attempt.unanswered_count,
        "score": float(attempt.score),
        "passed": attempt.passed,
        "grade": attempt.grade,
        "completed_at": attempt.completed_at.isoformat(),
        "questions": details,
    }


@login_required
@require_GET
def quiz_info(request, section):
    quiz = get_quiz(section)
    if quiz is None:
        raise Http404("Test tapylmady")
    count = len(quiz["questions"])
    completed_attempt_exists = QuizAttempt.objects.filter(
        user=request.user,
        section=section,
        completed_at__isnull=False,
    ).exists()
    retake_permission = QuizRetakePermission.objects.filter(
        user=request.user,
        section=section,
        allowed=True,
    ).exists()
    return JsonResponse(
        {
            "section": section,
            "title": quiz["title"],
            "question_count": count,
            "duration_seconds": count * settings.QUIZ_SECONDS_PER_QUESTION,
            "passing_score": settings.QUIZ_PASSING_SCORE,
            "can_start": not completed_attempt_exists or retake_permission,
            "retake_allowed": retake_permission,
        }
    )


@login_required
@require_POST
def start_quiz(request, section):
    quiz = get_quiz(section)
    if quiz is None:
        raise Http404("Test tapylmady")
    try:
        payload = json.loads(request.body)
    except JSONDecodeError:
        return JsonResponse({"error": "Nädogry JSON maglumat."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"error": "Test bölümi görkezilmedi."}, status=400)
    if payload.get("section") != section:
        return JsonResponse({"error": "Test bölümi gabat gelenok."}, status=400)

    with transaction.atomic():
        permission = QuizRetakePermission.objects.select_for_update().filter(
            user=request.user,
            section=section,
        ).first()
        completed_attempt_exists = QuizAttempt.objects.filter(
            user=request.user,
            section=section,
            completed_at__isnull=False,
        ).exists()
        if completed_attempt_exists and not (permission and permission.allowed):
            return JsonResponse(
                {"error": "Bu test eýýäm tabşyryldy. Täzeden tabşyrmak üçin administrator rugsat bermeli."},
                status=403,
            )
        if permission and permission.allowed:
            permission.allowed = False
            permission.granted_by = None
            permission.granted_at = None
            permission.save(update_fields=["allowed", "granted_by", "granted_at"])

    questions = []
    for question in quiz["questions"]:
        snapshot = dict(question)
        snapshot["lesson_course"] = get_lesson_course(section, question["lesson_slug"])
        questions.append(snapshot)
    duration = len(questions) * settings.QUIZ_SECONDS_PER_QUESTION
    attempt = QuizAttempt.objects.create(
        user=request.user,
        section=section,
        duration_seconds=duration,
        total_questions=len(questions),
        question_snapshot=questions,
    )
    return JsonResponse(
        {
            "attempt_id": attempt.id,
            "started_at": attempt.started_at.isoformat(),
            "duration_seconds": duration,
            "questions": [_public_question(question, section) for question in questions],
        },
        status=201,
    )


@login_required
@require_POST
def submit_quiz(request, attempt_id):
    try:
        payload = json.loads(request.body)
    except JSONDecodeError:
        return JsonResponse({"error": "Nädogry JSON maglumat."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"error": "Jogaplar sanawy zerur."}, status=400)
    answers = payload.get("answers")
    if not isinstance(answers, dict):
        return JsonResponse({"error": "Jogaplar sanawy zerur."}, status=400)

    with transaction.atomic():
        attempt = get_object_or_404(
            QuizAttempt.objects.select_for_update(),
            pk=attempt_id,
            user=request.user,
        )
        if attempt.completed_at:
            return JsonResponse(_attempt_result(attempt))

        known_questions = {question["id"]: question for question in attempt.question_snapshot}
        if any(question_id not in known_questions for question_id in answers):
            return JsonResponse({"error": "Näbelli sorag görkezildi."}, status=400)
        normalized = {}
        for question_id, selected_id in answers.items():
            option_ids = {
                option["id"] for option in known_questions[question_id]["options"]
            }
            if selected_id is not None and not isinstance(selected_id, str):
                return JsonResponse({"error": "Jogap görnüşi nädogry."}, status=400)
            if selected_id not in (None, "") and selected_id not in option_ids:
                return JsonResponse({"error": "Näbelli jogap saýlandy."}, status=400)
            normalized[question_id] = selected_id or None

        expired = (
            timezone.now() - attempt.started_at
        ).total_seconds() >= attempt.duration_seconds
        if expired:
            normalized = {}

        correct = sum(
            normalized.get(question["id"]) == question["correct_answer"]
            for question in attempt.question_snapshot
        )
        answered = sum(
            normalized.get(question["id"]) is not None
            for question in attempt.question_snapshot
        )
        unanswered = attempt.total_questions - answered
        incorrect = answered - correct
        raw_score = Decimal(correct * 100) / Decimal(attempt.total_questions)
        score = raw_score.quantize(Decimal("0.01"))
        passing_score = settings.QUIZ_PASSING_SCORE
        attempt.submitted_answers = normalized
        attempt.correct_count = correct
        attempt.incorrect_count = incorrect
        attempt.unanswered_count = unanswered
        attempt.score = score
        attempt.passed = raw_score >= Decimal(passing_score)
        attempt.grade = (
            5
            if raw_score > 80
            else 4
            if raw_score >= 60
            else 3
            if raw_score >= 50
            else 2
        )
        attempt.completed_at = timezone.now()
        attempt.save(
            update_fields=[
                "submitted_answers",
                "correct_count",
                "incorrect_count",
                "unanswered_count",
                "score",
                "passed",
                "grade",
                "completed_at",
            ]
        )
    return JsonResponse(_attempt_result(attempt))


@login_required
def quiz_review(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt,
        pk=attempt_id,
        user=request.user,
        completed_at__isnull=False,
    )
    return render(
        request,
        "courses/quiz_review.html",
        {"result": _attempt_result(attempt)},
    )


@login_required
def my_results(request):
    attempts = QuizAttempt.objects.filter(
        user=request.user,
        completed_at__isnull=False,
    )
    section_summaries = {}
    for section in ("git", "github", "docker"):
        section_attempts = attempts.filter(section=section)
        section_summaries[section] = {
            "latest": section_attempts.first(),
            "average": section_attempts.aggregate(value=Avg("score"))["value"],
            "attempt_count": section_attempts.count(),
            "title": get_quiz(section)["title"],
        }
    return render(
        request,
        "courses/results.html",
        {
            "attempts": attempts,
            "summaries": section_summaries,
        },
    )
