from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


app_name = "courses"

urlpatterns = [
    path("", views.index, name="index"),
    path("health/", views.health, name="health"),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="courses/login.html"), name="login"),
    path("accounts/register/", views.register, name="register"),
    path("accounts/logout/", views.logout_view, name="logout"),
    path("results/", views.my_results, name="results"),
    path("quiz/<slug:section>/", views.quiz_page, name="quiz"),
    path("quiz/<slug:section>/info/", views.quiz_info, name="quiz-info"),
    path("quiz/<slug:section>/start/", views.start_quiz, name="quiz-start"),
    path("quiz/attempt/<int:attempt_id>/submit/", views.submit_quiz, name="quiz-submit"),
    path("quiz/attempt/<int:attempt_id>/review/", views.quiz_review, name="quiz-review"),
    path("learn/<slug:course_id>/", views.learn, name="learn"),
    path("learn/<slug:course_id>/<int:step_index>/", views.learn, name="lesson"),
]
