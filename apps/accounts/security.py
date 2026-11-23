"""Login hardening helpers for production and security reviews."""

from django.conf import settings
from django.core.cache import cache

from audit.utils import client_ip


def _fail_key(request, username):
    ip = client_ip(request) or "unknown"
    name = (username or "").strip().lower() or "-"
    return f"login_fail:{ip}:{name}"


def login_is_locked(request, username):
    key = _fail_key(request, username)
    data = cache.get(key) or {}
    return int(data.get("count") or 0) >= int(getattr(settings, "LOGIN_MAX_ATTEMPTS", 5))


def register_login_failure(request, username):
    key = _fail_key(request, username)
    window = int(getattr(settings, "LOGIN_LOCKOUT_SECONDS", 900))
    data = cache.get(key) or {"count": 0}
    data["count"] = int(data.get("count") or 0) + 1
    cache.set(key, data, timeout=window)
    return data["count"]


def clear_login_failures(request, username):
    cache.delete(_fail_key(request, username))


def remaining_lock_hint():
    minutes = max(1, int(getattr(settings, "LOGIN_LOCKOUT_SECONDS", 900)) // 60)
    return f"Too many failed sign-in attempts. Try again in about {minutes} minutes."
