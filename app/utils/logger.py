"""Logging configuration for OrionAI."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from app.config import settings


def configure_logging() -> None:
    """Configure console and rotating file logging once."""

    root_logger = logging.getLogger()
    if root_logger.handlers:
        return

    settings.ensure_directories()
    root_logger.setLevel(logging.INFO)

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(settings.log_dir / "orionai.log", maxBytes=1_000_000, backupCount=3)
    file_handler.setFormatter(formatter)

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Return a module-scoped logger."""

    configure_logging()
    return logging.getLogger(name)
