"""JSON log formatting for IR platform support (rule A6)."""

import json
import logging
import traceback
from datetime import datetime, timezone


class RequestContextFilter(logging.Filter):
    def filter(self, record):
        from core.request_context import get_request_id

        record.request_id = get_request_id() or "-"
        return True


class JsonStdoutFormatter(logging.Formatter):
    """Emit one JSON object per line with IR-friendly searchable fields."""

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info:
            payload["exception"] = "".join(traceback.format_exception(*record.exc_info)).strip()
        return json.dumps(payload, ensure_ascii=True)
