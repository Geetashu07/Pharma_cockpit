import logging
from typing import Optional


class Logger:
    """Generic logger that can be composed into other classes."""

    DEFAULT_LEVEL = logging.INFO
    DEFAULT_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    def __init__(
        self,
        name: str,
        level: Optional[int] = None,
        format_str: Optional[str] = None,
    ):
        """Initialize logger with owner class name.

        Args:
            name (str): The name of the logger instance. Use class names when composing. For functions, use the module name.
            level (Optional[int], optional): Logging level. Defaults to INFO.
            format_str (Optional[str], optional): Custom format string.
        """
        self._logger = logging.getLogger(name)
        self._logger.setLevel(level or self.DEFAULT_LEVEL)
        self._logger.propagate = False  # Prevent propagation to root logger

        # Add handler if none exists
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter(
                    format_str or self.DEFAULT_FORMAT, datefmt="%Y-%m-%d %H:%M:%S"
                ),
            )
            self._logger.addHandler(handler)

    def debug(self, msg: str, *args, **kwargs) -> None:
        """Log debug message."""
        self._logger.debug(msg, *args, **kwargs)

    def info(self, msg: str, *args, **kwargs) -> None:
        """Log info message."""
        self._logger.info(msg, *args, **kwargs)

    def warning(self, msg: str, *args, **kwargs) -> None:
        """Log warning message."""
        self._logger.warning(msg, *args, **kwargs)

    def error(self, msg: str, *args, **kwargs) -> None:
        """Log error message."""
        self._logger.error(msg, *args, **kwargs)

    def critical(self, msg: str, *args, **kwargs) -> None:
        """Log critical message."""
        self._logger.critical(msg, *args, **kwargs)

    def set_level(self, level: int) -> None:
        """Set logging level.

        Args:
            level (int): The logging level to set.
        """
        self._logger.setLevel(level)
