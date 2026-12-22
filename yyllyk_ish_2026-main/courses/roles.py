import logging
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


TEACHER_GROUP_NAME = "teacher"
logger = logging.getLogger(__name__)


def is_teacher(user):
    return user.is_authenticated and user.groups.filter(
        name=TEACHER_GROUP_NAME
    ).exists()


def teacher_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not is_teacher(request.user):
            logger.warning("Teacher-only page access denied")
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view
