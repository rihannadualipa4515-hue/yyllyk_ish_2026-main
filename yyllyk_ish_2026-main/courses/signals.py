import logging

from django.contrib.auth.signals import user_login_failed


logger = logging.getLogger("courses.auth")


def log_failed_login(sender, credentials, request, **kwargs):
    logger.warning("Authentication failed")


user_login_failed.connect(
    log_failed_login,
    dispatch_uid="courses.log_failed_login",
)
