import hashlib
import hmac
import itertools
import logging
import re
from datetime import datetime
from functools import wraps

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from .models import RateLimitBucket


logger = logging.getLogger(__name__)
_requests_since_cleanup = itertools.count(1)
_RATE_PATTERN = re.compile(r"^([1-9][0-9]*)/(s|m|h|d)$")
_WINDOW_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def _parse_rate(rate):
    match = _RATE_PATTERN.fullmatch(rate)
    if not match:
        raise ValueError(f"Invalid rate-limit setting: {rate!r}")
    limit = int(match.group(1))
    window_seconds = _WINDOW_SECONDS[match.group(2)]
    return limit, window_seconds


def _identity(request, identity_type):
    if identity_type == "user" and request.user.is_authenticated:
        return f"user:{request.user.pk}"
    if (
        getattr(settings, "TRUST_PROXY_HEADERS", False)
        and request.META.get("HTTP_X_REAL_IP")
    ):
        return f"ip:{request.META['HTTP_X_REAL_IP']}"
    return f"ip:{request.META.get('REMOTE_ADDR', 'unknown')}"


def _limited(request, scope):
    logger.warning("Rate limit exceeded for %s", scope)
    if request.path.startswith("/quiz/"):
        return JsonResponse(
            {"error": "Haýyşlaryň sany çäklendirildi. Biraz garaşyň."},
            status=429,
        )
    return render(
        request,
        "courses/error.html",
        {"status_code": 429},
        status=429,
    )


def rate_limit(rate, scope, identity="ip", methods=("POST",)):
    limit, window_seconds = _parse_rate(rate)

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if request.method not in methods:
                return view_func(request, *args, **kwargs)

            now = timezone.now()
            window_index = int(now.timestamp()) // window_seconds
            expires_at = datetime.fromtimestamp(
                (window_index + 1) * window_seconds,
                tz=timezone.get_current_timezone(),
            )
            value = f"{scope}:{_identity(request, identity)}:{window_index}"
            bucket_key = hmac.new(
                settings.SECRET_KEY.encode("utf-8"),
                value.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()

            with transaction.atomic():
                _, created = RateLimitBucket.objects.get_or_create(
                    key=bucket_key,
                    defaults={"count": 1, "expires_at": expires_at},
                )
                if not created:
                    updated = RateLimitBucket.objects.filter(
                        key=bucket_key,
                        count__lt=limit,
                    ).update(count=F("count") + 1)
                    if not updated:
                        return _limited(request, scope)

            if next(_requests_since_cleanup) % 100 == 0:
                RateLimitBucket.objects.filter(expires_at__lt=now).delete()
            return view_func(request, *args, **kwargs)

        return wrapped_view

    return decorator
