import logging

from app.core.logging import setup_logging


def test_setup_logging_sets_level_and_single_handler():
    root = logging.getLogger()
    previous_handlers = list(root.handlers)
    previous_level = root.level
    try:
        setup_logging("debug")
        assert root.level == logging.DEBUG
        assert len(root.handlers) == 1
        assert root.handlers[0].formatter is not None
    finally:
        root.handlers[:] = previous_handlers
        root.setLevel(previous_level)
