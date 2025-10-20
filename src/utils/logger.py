from typing import Optional
import os
import logging
from rich.logging import RichHandler
from rich.console import Console
from rich.traceback import install
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Install rich traceback for better error visibility
install()

_console: Optional[Console] = None


def get_console() -> Console:
    global _console
    if _console is None:
        _console = Console()
    return _console


def get_logger(name: str) -> logging.Logger:
    """
    Create and configure a logger with RichHandler.

    Respects LOG_LEVEL from environment (default INFO).
    """
    log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_str, logging.INFO)

    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(log_level)
        handler = RichHandler(console=get_console(), show_time=True, rich_tracebacks=True)
        formatter = logging.Formatter("%(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False

    return logger
