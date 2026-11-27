"""Settings used by the handover / CI test suite."""

import os
import sys
from pathlib import Path

# Ensure apps/ is importable when Django loads this module directly.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "apps") not in sys.path:
    sys.path.insert(0, str(ROOT / "apps"))

os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("SECRET_KEY", "test-suite-secret-key-not-for-production")
os.environ.setdefault("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")
os.environ.setdefault("CSRF_TRUSTED_ORIGINS", "http://testserver")
os.environ.setdefault("JSON_LOGS", "false")

from config.settings import *  # noqa: E402,F403

# Fast hashing in tests only.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# In-memory cache so login lockout state does not leak across workers/files.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "ir-mqms-tests",
    }
}
LOGIN_MAX_ATTEMPTS = 50
LOGIN_LOCKOUT_SECONDS = 60

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
EMAIL_HOST_PASSWORD = ""

# CI / IR review: DB_ENGINE=postgres. Local offline: DB_ENGINE=sqlite.
_engine = os.getenv("DB_ENGINE", "sqlite").strip().lower()
if _engine in {"postgres", "postgresql"}:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("DB_NAME", "ir_mqms"),
            "USER": os.getenv("DB_USER", "ir_mqms"),
            "PASSWORD": os.getenv("DB_PASSWORD", "ir_mqms"),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "5432"),
            "TEST": {
                "NAME": os.getenv("TEST_DB_NAME", "test_ir_mqms"),
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }
