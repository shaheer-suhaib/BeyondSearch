"""
Logging utilities for BeyondSearch.
"""

import logging
import sys
from typing import Optional
from loguru import logger
from core.config import settings


def setup_logger(
    level: Optional[str] = None,
    format_string: Optional[str] = None,
    log_file: Optional[str] = None
) -> None:
    """
    Setup logging configuration for the application.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_string: Custom format string for log messages
        log_file: Optional file path for logging to file
    """
    # Remove default handler
    logger.remove()
    
    # Set log level
    log_level = level or settings.log_level
    
    # Default format
    default_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    format_str = format_string or default_format
    
    # Add console handler
    logger.add(
        sys.stdout,
        format=format_str,
        level=log_level,
        colorize=True
    )
    
    # Add file handler if specified
    if log_file:
        logger.add(
            log_file,
            format=format_str,
            level=log_level,
            rotation="10 MB",
            retention="7 days",
            compression="zip"
        )
    
    # Add error file handler
    logger.add(
        "logs/errors.log",
        format=format_str,
        level="ERROR",
        rotation="10 MB",
        retention="30 days",
        compression="zip"
    )


def get_logger(name: str) -> logger:
    """
    Get a logger instance for a specific module.
    
    Args:
        name: Module name (usually __name__)
        
    Returns:
        Logger instance
    """
    return logger.bind(name=name)


# Setup default logging
setup_logger()

# Export logger for easy access
__all__ = ["logger", "setup_logger", "get_logger"]
