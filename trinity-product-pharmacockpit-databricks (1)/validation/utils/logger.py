from datetime import datetime
from enum import Enum
from typing import Any

from IPython.display import HTML, display


class LogLevel(Enum):
    SUCCESS = "success"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    DEBUG = "debug"


class LogColor(Enum):
    BLUE = "\x1b[34m"  # for progress/status
    GREEN = "\x1b[32m"  # for success
    RED = "\x1b[31m"  # for failures
    CYAN = "\x1b[36m"  # for timing/duration
    MAGENTA = "\x1b[35m"  # for table names
    YELLOW = "\x1b[33m"  # for timestamp
    RESET = "\x1b[0m"


class Logger:
    """
    A logger class that produces colorful, formatted output in Databricks notebooks.
    """

    # Color schemes for different log levels
    STYLES = {
        LogLevel.SUCCESS: {"color": "#00cc00", "background": "#e6ffe6", "icon": "✅"},
        LogLevel.INFO: {"color": "#0066cc", "background": "#e6f2ff", "icon": "ℹ️"},
        LogLevel.WARNING: {"color": "#cc8800", "background": "#fff5e6", "icon": "⚠️"},
        LogLevel.ERROR: {"color": "#cc0000", "background": "#ffe6e6", "icon": "❌"},
        LogLevel.DEBUG: {"color": "#666666", "background": "#f2f2f2", "icon": "🔍"},
    }

    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp in formatted string."""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @classmethod
    def message(cls, message: Any, color=None, st="") -> None:
        """
        Custom logging function for Databricks notebook with color support
        Args:
            message (str): Message to log
            color (LogColor, optional): Color to use for the message
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if color:
            print(f"{st}{timestamp} - {color.value}{message}{LogColor.RESET.value}")
        else:
            print(f"{st}{timestamp} - {message}")

    @classmethod
    def _create_html_log(cls, message: Any, level: LogLevel) -> str:
        """Create HTML formatted log message."""
        style = cls.STYLES[level]
        return f"""
        <div style="
            margin: 4px 0;
            padding: 8px 12px;
            border-radius: 4px;
            background-color: {style['background']};
            border-left: 4px solid {style['color']};
            color: {style['color']};
            font-family: monospace;
        ">
            {style['icon']} [{cls._get_timestamp()}] [{level.value.upper()}] {str(message)}
        </div>
        """

    @classmethod
    def log(cls, message: Any, level: LogLevel = LogLevel.INFO) -> None:
        """Display a formatted log message."""
        html_log = cls._create_html_log(message, level)
        display(HTML(html_log))

    @classmethod
    def success(cls, message: Any) -> None:
        """Log a success message."""
        cls.log(message, LogLevel.SUCCESS)

    @classmethod
    def info(cls, message: Any) -> None:
        """Log an info message."""
        cls.log(message, LogLevel.INFO)

    @classmethod
    def warning(cls, message: Any) -> None:
        """Log a warning message."""
        cls.log(message, LogLevel.WARNING)

    @classmethod
    def error(cls, message: Any) -> None:
        """Log an error message."""
        cls.log(message, LogLevel.ERROR)

    @classmethod
    def debug(cls, message: Any) -> None:
        """Log a debug message."""
        cls.log(message, LogLevel.DEBUG)
