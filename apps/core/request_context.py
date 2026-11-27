"""Per-request ID for JSON logs and response headers."""

from contextvars import ContextVar
import uuid

_request_id = ContextVar("request_id", default="")


def get_request_id():
    return _request_id.get()


def set_request_id(value=None):
    rid = (value or "").strip() or str(uuid.uuid4())
    _request_id.set(rid)
    return rid


def clear_request_id():
    _request_id.set("")
