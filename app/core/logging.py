"""Logging configuration."""

import logging
import time

_LOG_FORMAT = "%(asctime)sZ %(levelname)s %(name)s: %(message)s"
_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


class _UTCFormatter(logging.Formatter):
    """Formatter that renders timestamps in UTC."""

    converter = time.gmtime


def setup_logging(level: str = "INFO") -> None:
    """Configure root logging once at startup."""
    handler = logging.StreamHandler()
    handler.setFormatter(_UTCFormatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())
