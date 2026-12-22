from django.contrib.auth import views as auth_views
from django.conf import settings
from django.urls import path

from . import views
from . import teacher_views
from .rate_limit import rate_limit
from .views import TurkmenAuthenticationForm


app_name = "courses"

urlpatterns = [
    path("", views.index, name="index"),
    path("health/", views.health, name="health"),
    path(
        "accounts/login/",
        rate_limit(settings.LOGIN_RATE_LIMIT, scope="login")(
            auth_views.LoginView.as_view(
                template_name="courses/login.html",
                authentication_form=TurkmenAuthenticationForm,
            )
        ),
        name="login",
    ),
    path("accounts/register/", views.register, name="register"),
    path("accounts/logout/", views.logout_view, name="logout"),
    path("results/", views.my_results, name="results"),
    path("quiz/<slug:section>/", views.quiz_page, name="quiz"),
    path("quiz/<slug:section>/info/", views.quiz_info, name="quiz-info"),
    path("quiz/<slug:section>/start/", views.start_quiz, name="quiz-start"),
    path("quiz/attempt/<int:attempt_id>/submit/", views.submit_quiz, name="quiz-submit"),
    path("quiz/attempt/<int:attempt_id>/review/", views.quiz_review, name="quiz-review"),
    path("teacher/", teacher_views.teacher_dashboard, name="teacher-dashboard"),
    path("teacher/results/", teacher_views.teacher_results, name="teacher-results"),
    path("teacher/students/", teacher_views.teacher_students, name="teacher-students"),
    path(
        "teacher/students/<int:student_id>/",
        teacher_views.teacher_student_detail,
        name="teacher-student-detail",
    ),
    path(
        "teacher/attempts/<int:attempt_id>/",
        teacher_views.teacher_attempt_detail,
        name="teacher-attempt-detail",
    ),
    path(
        "teacher/reports/<slug:section>/",
        teacher_views.teacher_report,
        name="teacher-report",
    ),
    path("learn/<slug:course_id>/", views.learn, name="learn"),
    path("learn/<slug:course_id>/<int:step_index>/", views.learn, name="lesson"),
]
