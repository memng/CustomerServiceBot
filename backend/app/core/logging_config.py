from __future__ import annotations

import logging
import os
from logging import handlers

try:
    from typing import TYPE_CHECKING
    if TYPE_CHECKING:  # pragma: no cover
        from .config import Settings
except Exception:  # pragma: no cover
    pass


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def setup_logging(settings: "Settings") -> None:
    """Configure logging with daily rotation to files.

    - Writes logs to `settings.log_dir` (default backend/data/logs)
    - Rotates at midnight, keeping `settings.log_retention_days` backups
    - Logs both application and uvicorn logs
    - Adds console logs when `settings.debug` is True
    """

    log_dir = getattr(settings, "log_dir", "backend/data/logs")
    level_name = getattr(settings, "log_level", "INFO").upper()
    retention = max(0, int(getattr(settings, "log_retention_days", 14)))

    _ensure_dir(log_dir)

    level = getattr(logging, level_name, logging.INFO)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Avoid duplicating handlers on reload
    def _is_same_file_handler(h: logging.Handler, filename: str) -> bool:
        return isinstance(h, handlers.TimedRotatingFileHandler) and getattr(h, "baseFilename", None) == filename

    logfile = os.path.join(log_dir, "app")  # current day logs to this file; rotated files are dated
    file_handler = handlers.TimedRotatingFileHandler(
        filename=logfile,
        when="midnight",
        backupCount=retention,
        encoding="utf-8",
        utc=False,
    )
    # Use a date-based suffix for rotated files, e.g. app.2025-09-25.log
    file_handler.suffix = "%Y-%m-%d.log"

    fmt = logging.Formatter(
        fmt="%(asctime)s\t%(levelname)s\t%(name)s\t%(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(fmt)
    file_handler.setLevel(level)

    # Remove old handler targeting the same file to prevent duplicates
    for h in list(root_logger.handlers):
        try:
            if _is_same_file_handler(h, file_handler.baseFilename):
                root_logger.removeHandler(h)
        except Exception:
            pass

    root_logger.addHandler(file_handler)

    # Console output in debug
    if getattr(settings, "debug", False):
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(fmt)
        stream_handler.setLevel(level)
        root_logger.addHandler(stream_handler)

    # Ensure our own loggers and uvicorn propagate to root
    for name in ("app", "uvicorn", "uvicorn.error", "uvicorn.access"):
        lg = logging.getLogger(name)
        lg.setLevel(level)
        lg.propagate = True

