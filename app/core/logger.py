import logging
import contextvars
from typing import Optional

from app.core.config import settings

# Context variable to hold the current request id per execution context
request_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("request_id", default=None)


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        request_id = request_id_var.get()
        # Attach request_id attribute to all log records for formatting
        record.request_id = request_id or "-"
        return True


class SafeFormatter(logging.Formatter):
    """Formatter that ensures `request_id` exists on the record to avoid
    KeyError when formatting log messages emitted before middleware runs.
    """
    def format(self, record: logging.LogRecord) -> str:
        if not hasattr(record, "request_id"):
            record.request_id = "-"
        return super().format(record)


LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - [req=%(request_id)s] - %(message)s"

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))

# Replace handlers' formatters with SafeFormatter using our LOG_FORMAT
for handler in logging.getLogger().handlers:
    handler.setFormatter(SafeFormatter(LOG_FORMAT))

# Ensure root logger has our filter so all logs include request_id
root_logger = logging.getLogger()
root_logger.addFilter(RequestIdFilter())


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)