import logging
from monitoring.logger import setup_logger


def test_setup_logger_returns_logger():
    logger = setup_logger()

    assert isinstance(logger, logging.Logger)
    assert logger.name == "cloud_monitor"


def test_logger_level_is_info():
    logger = setup_logger()

    assert logger.level == logging.INFO


def test_logger_has_file_handler():
    logger = setup_logger()

    file_handlers = [
        handler for handler in logger.handlers
        if isinstance(handler, logging.FileHandler)
    ]

    assert len(file_handlers) >= 1


def test_logger_prevents_duplicate_handlers():
    logger = setup_logger()

    initial_handler_count = len(logger.handlers)

    setup_logger()

    assert len(logger.handlers) == initial_handler_count