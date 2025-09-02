"""
Logging configuration for the law firm chatbot application.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.core.config import settings


class CustomFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels."""
    
    # Color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
    }
    RESET = '\033[0m'
    
    def __init__(self, use_colors: bool = True):
        self.use_colors = use_colors
        super().__init__()
    
    def format(self, record):
        """Format log record with colors if enabled."""
        # Create the basic format
        log_format = (
            "{asctime} | {levelname:8} | {name:20} | "
            "{funcName}:{lineno} | {message}"
        )
        
        # Add colors if enabled
        if self.use_colors and record.levelname in self.COLORS:
            level_color = self.COLORS[record.levelname]
            log_format = f"{level_color}{log_format}{self.RESET}"
        
        formatter = logging.Formatter(
            fmt=log_format,
            datefmt="%Y-%m-%d %H:%M:%S",
            style="{"
        )
        
        return formatter.format(record)


def setup_logging(
    log_level: str = settings.log_level,
    log_file: Optional[Path] = None,
    enable_console: bool = True,
    use_colors: bool = True
) -> None:
    """
    Set up logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file
        enable_console: Whether to enable console logging
        use_colors: Whether to use colors in console output
    """
    # Create logs directory if logging to file
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_handler.setFormatter(CustomFormatter(use_colors=use_colors))
        root_logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
        file_handler.setLevel(getattr(logging, log_level.upper()))
        file_handler.setFormatter(CustomFormatter(use_colors=False))
        root_logger.addHandler(file_handler)
    
    # Configure third-party loggers
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("azure").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized - Level: {log_level}, Environment: {settings.environment}")


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the specified name.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


# Initialize logging when module is imported
def init_logging():
    """Initialize logging with default settings."""
    log_file = None
    if not settings.is_development:
        # Create logs directory in production
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        log_file = logs_dir / f"chatbot_{datetime.now().strftime('%Y%m%d')}.log"
    
    setup_logging(
        log_level=settings.log_level,
        log_file=log_file,
        enable_console=True,
        use_colors=settings.is_development
    )


# Auto-initialize logging
init_logging()
