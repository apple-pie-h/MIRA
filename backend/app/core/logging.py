"""
Structured logging module for BhumiSetu.
"""

import sys
import logging
from app.core.config import settings


def setup_logger(name: str = "bhumisetu") -> logging.Logger:
    """
    Configures and returns a logger instance.

    Args:
        name: Logger name identifier.

    Returns:
        logging.Logger: Configured logger.
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(settings.LOG_LEVEL.upper())

        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="[%(asctime)s] [%(levelname)s] [%(name)s:%(filename)s:%(lineno)d] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


logger = setup_logger()
