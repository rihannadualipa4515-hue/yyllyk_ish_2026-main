from decimal import Decimal, InvalidOperation

from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Max, Min, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils.dateparse import parse_date

from .data import get_quiz
from .models import QuizAttempt
from .roles import TEACHER_GROUP_NAME, teacher_required


PAGE_SIZE = 25
SECTIONS = {"git": "Git", "github": "GitHub", "docker": "Docker"}


def _students():
    return (
        get_user_model()
        .objects.filter(is_staff=False, is_superuser=False)
        .exclude(groups__name=TEACHER_GROUP_NAME)
        .distinct()
    )


def _completed_attempts():
    return (
        QuizAttempt.objects.filter(
            completed_at__isnull=False,
            user__in=_students(),
        )
        .select_related("user")
    )


def _parse_score(value, label, errors):
    if not value:
        return None
    try:
        score = Decimal(value)
    except (InvalidOperation, ValueError):
        errors.append(f"{label} bal 0 bilen 100 aralygynda san bolmaly.")
        return None
    if not score.is_finite() or score < 0 or score > 100:
        errors.append(f"{label} bal 0 bilen 100 aralygynda bolmaly.")
        return None
    return score


def _filter_results(request, fixed_section=None):
    errors = []
    search = request.GET.get("q", "").strip()[:100]
    students = _students()
    if search:
        students = students.filter(
            Q(username__icontains=search)
            | Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
        )

    section = fixed_section or request.GET.get("section", "")
    if section and section not in SECTIONS:
        errors.append("Test görnüşi üçin Git ýa-da GitHub saýlaň.")
        section = ""

    status = request.GET.get("status", "")
    if status not in ("", "passed", "failed"):
        errors.append("Dogry geçiş/geçmezlik ýagdaýyny saýlaň.")
        status = ""

    min_score = _parse_score(request.GET.get("min_score", ""), "Iň pes", errors)
    max_score = _parse_score(request.GET.get("max_score", ""), "Iň ýokary", errors)
    if min_score is not None and max_score is not None and min_score > max_score:
        errors.append("Iň pes bal iň ýokary baldan ýokary bolup bilmez.")
        min_score = None
        max_score = None
    start_date_text = request.GET.get("start_date", "")
    end_date_text = request.GET.get("end_date", "")
    start_date = parse_date(start_date_text) if start_date_text else None
    end_date = parse_date(end_date_text) if end_date_text else None
    if start_date_text and start_date is None:
        errors.append("Başlangyç senäni YYYY-MM-DD görnüşinde giriziň.")
    if end_date_text and end_date is None:
        errors.append("Ahyrky senäni YYYY-MM-DD görnüşinde giriziň.")
    if start_date and end_date and start_date > end_date:
        errors.append("Başlangyç sene ahyrky seneden soň bolup bilmez.")
        start_date = None
        end_date = None

    sort_options = {
        "date_desc": ("-completed_at",),
        "date_asc": ("completed_at",),
        "score_desc": ("-score", "-completed_at"),
        "score_asc": ("score", "-completed_at"),
        "student_asc": ("user__last_name", "user__first_name", "user__username"),
        "student_desc": ("-user__last_name", "-user__first_name", "user__username"),
    }
    sort = request.GET.get("sort", "date_desc")
    if sort not in sort_options:
        errors.append("Dogry tertiplemek görnüşini saýlaň.")
        sort = "date_desc"

    attempts = _completed_attempts().filter(user__in=students)
    if section:
        attempts = attempts.filter(section=section)
    if status == "passed":
        attempts = attempts.filter(passed=True)
    elif status == "failed":
        attempts = attempts.filter(passed=False)
    if min_score is not None:
        attempts = attempts.filter(score__gte=min_score)
    if max_score is not None:
        attempts = attempts.filter(score__lte=max_score)
    if start_date:
        attempts = attempts.filter(completed_at__date__gte=start_date)
    if end_date:
        attempts = attempts.filter(completed_at__date__lte=end_date)
    attempts = attempts.order_by(*sort_options[sort])

    query = request.GET.copy()
    query.pop("page", None)
    sort_links = {}
    for column, ascending, descending in (
        ("student", "student_asc", "student_desc"),
        ("score", "score_asc", "score_desc"),
        ("date", "date_asc", "date_desc"),
    ):
        next_sort = ascending if sort != ascending else descending
        link_query = query.copy()
        link_query["sort"] = next_sort
        sort_links[column] = f"?{link_query.urlencode()}"

    return {
        "students": students,
        "attempts": attempts,
        "filters": {
            "q": search,
            "section": section,
            "status": status,
            "min_score": request.GET.get("min_score", ""),
            "max_score": request.GET.get("max_score", ""),
            "start_date": start_date_text,
            "end_date": end_date_text,
            "sort": sort,
        },
        "filter_errors": errors,
        "sort_links": sort_links,
        "pagination_query": query.urlencode(),
        "fixed_section": fixed_section,
    }


def _student_name(first_name, last_name, username):
    return f"{first_name} {last_name}".strip() or username


def _dashboard_context(request, fixed_section=None):
    context = _filter_results(request, fixed_section)
    attempts = context["attempts"]
    stats = attempts.aggregate(
        attempt_count=Count("id"),
        average_score=Avg("score"),
        highest_score=Max("score"),
        lowest_score=Min("score"),
    )
    stats["student_count"] = context["students"].count()
    stats["students_with_quiz"] = attempts.order_by().values("user_id").distinct().count()
    stats["git_attempts"] = attempts.filter(section="git").count()
    stats["github_attempts"] = attempts.filter(section="github").count()
    stats["docker_attempts"] = attempts.filter(section="docker").count()
    stats["passed_students"] = (
        attempts.filter(passed=True).order_by().values("user_id").distinct().count()
    )
    stats["failed_students"] = (
        attempts.filter(passed=False).order_by().values("user_id").distinct().count()
    )

    highest_attempts = attempts.order_by("-score", "-completed_at")[:5]
    lowest_attempts = attempts.order_by("score", "completed_at")[:5]
    section_averages = []
    for section, label in SECTIONS.items():
        section_average = attempts.filter(section=section).aggregate(
            value=Avg("score")
        )["value"]
        section_averages.append(
            {"label": label, "score": section_average, "section": section}
        )

    distribution = [
        {
            "label": "0–49%",
            "count": attempts.filter(score__gte=0, score__lt=50).count(),
            "color": "low",
        },
        {
            "label": "50–59%",
            "count": attempts.filter(score__gte=50, score__lt=60).count(),
            "color": "pass",
        },
        {
            "label": "60–79%",
            "count": attempts.filter(score__gte=60, score__lt=80).count(),
            "color": "good",
        },
        {
            "label": "80–100%",
            "count": attempts.filter(score__gte=80, score__lte=100).count(),
            "color": "high",
        },
    ]
    max_distribution_count = max(
        (item["count"] for item in distribution), default=0
    )
    for item in distribution:
        item["percent"] = (
            item["count"] * 100 / max_distribution_count
            if max_distribution_count
            else 0
        )

    grouped_students = (
        attempts.order_by()
        .values(
            "user_id",
            "user__username",
            "user__first_name",
            "user__last_name",
        )
        .annotate(average_score=Avg("score"), result_count=Count("id"))
        .order_by("-average_score", "user__username")
    )
    student_comparison = [
        {
            "user_id": row["user_id"],
            "username": row["user__username"],
            "name": _student_name(
                row["user__first_name"],
                row["user__last_name"],
                row["user__username"],
            ),
            "score": row["average_score"],
            "result_count": row["result_count"],
        }
        for row in grouped_students
    ]
    context.update(
        {
            "stats": stats,
            "highest_attempts": highest_attempts,
            "lowest_attempts": lowest_attempts,
            "section_averages": section_averages,
            "score_distribution": distribution,
            "student_comparison": student_comparison,
        }
    )
    return context


@teacher_required
def teacher_dashboard(request):
    return render(
        request,
        "courses/teacher_dashboard.html",
        _dashboard_context(request),
    )


@teacher_required
def teacher_report(request, section):
    quiz = get_quiz(section)
    if quiz is None:
        raise Http404("Test hasabaty tapylmady.")
    context = _dashboard_context(request, fixed_section=section)
    context["report_title"] = f"{quiz['title']} reports"
    return render(request, "courses/teacher_dashboard.html", context)


@teacher_required
def teacher_results(request):
    context = _dashboard_context(request)
    paginator = Paginator(context["attempts"], PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get("page"))
    context["page_obj"] = page_obj
    return render(request, "courses/teacher_results.html", context)


@teacher_required
def teacher_students(request):
    context = _filter_results(request)
    students = (
        context["attempts"]
        .order_by()
        .values(
            "user_id",
            "user__username",
            "user__first_name",
            "user__last_name",
        )
        .annotate(
            attempt_count=Count("id"),
            average_score=Avg("score"),
            highest_score=Max("score"),
            latest_attempt=Max("completed_at"),
        )
    )
    student_sort = {
        "student_asc": ("user__last_name", "user__first_name", "user__username"),
        "student_desc": ("-user__last_name", "-user__first_name", "user__username"),
        "score_desc": ("-average_score", "user__username"),
        "score_asc": ("average_score", "user__username"),
        "date_asc": ("latest_attempt", "user__username"),
        "date_desc": ("-latest_attempt", "user__username"),
    }
    students = students.order_by(*student_sort[context["filters"]["sort"]])
    paginator = Paginator(students, PAGE_SIZE)
    context["page_obj"] = paginator.get_page(request.GET.get("page"))
    return render(request, "courses/teacher_students.html", context)


@teacher_required
def teacher_student_detail(request, student_id):
    student = get_object_or_404(_students(), pk=student_id)
    attempts = _completed_attempts().filter(user=student).order_by("-completed_at")
    section_summaries = {}
    for section, label in SECTIONS.items():
        section_attempts = attempts.filter(section=section)
        section_summaries[section] = {
            "label": label,
            "latest": section_attempts.first(),
            "average": section_attempts.aggregate(value=Avg("score"))["value"],
            "count": section_attempts.count(),
        }
    stats = attempts.aggregate(
        total=Count("id"),
        average=Avg("score"),
        highest=Max("score"),
        lowest=Min("score"),
    )
    stats["passed"] = attempts.filter(passed=True).count()
    stats["failed"] = attempts.filter(passed=False).count()
    history = list(attempts.order_by("completed_at"))
    return render(
        request,
        "courses/teacher_student_detail.html",
        {
            "student": student,
            "stats": stats,
            "section_summaries": section_summaries,
            "attempts": attempts,
            "history": history,
        },
    )


@teacher_required
def teacher_attempt_detail(request, attempt_id):
    attempt = get_object_or_404(_completed_attempts(), pk=attempt_id)
    questions = []
    for snapshot in attempt.question_snapshot:
        selected_id = attempt.submitted_answers.get(snapshot["id"])
        correct_id = snapshot["correct_answer"]
        selected_option = None
        correct_option = None
        options = []
        for option in snapshot["options"]:
            is_selected = option["id"] == selected_id
            is_correct = option["id"] == correct_id
            if is_selected:
                selected_option = option["text"]
            if is_correct:
                correct_option = option["text"]
            options.append(
                {
                    "text": option["text"],
                    "is_selected": is_selected,
                    "is_correct": is_correct,
                    "is_wrong_selection": is_selected and not is_correct,
                }
            )
        questions.append(
            {
                "text": snapshot["text"],
                "options": options,
                "selected_answer": selected_option,
                "correct_answer": correct_option,
                "is_answered": selected_id is not None,
                "is_correct": selected_id == correct_id,
                "explanation": snapshot["explanation"],
            }
        )
    return render(
        request,
        "courses/teacher_attempt_detail.html",
        {"attempt": attempt, "questions": questions},
    )
