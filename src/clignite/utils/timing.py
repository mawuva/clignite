"""
Timing utilities for the CLI starter kit.

This module provides utilities for measuring and formatting execution times.
"""

import time
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Callable, Generator, Optional


class Timer:
    """
    A simple timer class for measuring execution time.

    This class provides a convenient way to measure execution time
    with start/stop functionality and duration formatting.
    """

    def __init__(self) -> None:
        """Initialize the timer."""
        self._start_time: Optional[float] = None
        self._end_time: Optional[float] = None
        self._duration: Optional[float] = None

    def start(self) -> None:
        """Start the timer."""
        self._start_time = time.time()
        self._end_time = None
        self._duration = None

    def stop(self) -> float:
        """
        Stop the timer and return the duration.

        Returns:
            float: Duration in seconds.
        """
        if self._start_time is None:
            raise RuntimeError("Timer was not started")

        self._end_time = time.time()
        self._duration = self._end_time - self._start_time
        return self._duration

    def reset(self) -> None:
        """Reset the timer."""
        self._start_time = None
        self._end_time = None
        self._duration = None

    @property
    def duration(self) -> Optional[float]:
        """Get the current duration."""
        if self._duration is not None:
            return self._duration

        if self._start_time is not None and self._end_time is None:
            return time.time() - self._start_time

        return None

    @property
    def is_running(self) -> bool:
        """Check if the timer is currently running."""
        return self._start_time is not None and self._end_time is None

    @property
    def is_stopped(self) -> bool:
        """Check if the timer has been stopped."""
        return self._duration is not None

    def __enter__(self) -> "Timer":
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Context manager exit."""
        self.stop()

    def __str__(self) -> str:
        """String representation of the timer."""
        if self._duration is not None:
            return format_duration(self._duration)
        elif self.is_running:
            return f"Running ({format_duration(self.duration or 0)})"
        else:
            return "Not started"


def format_duration(duration: float) -> str:
    """
    Format a duration in seconds to a human-readable string.

    Args:
        duration (float): Duration in seconds.

    Returns:
        str: Formatted duration string.
    """
    if duration < 0:
        return "0ms"

    if duration < 1e-6:  # Less than 1 microsecond
        return f"{duration * 1e9:.0f}ns"
    elif duration < 1e-3:  # Less than 1 millisecond
        return f"{duration * 1e6:.0f}μs"
    elif duration < 1:  # Less than 1 second
        return f"{duration * 1000:.0f}ms"
    elif duration < 60:  # Less than 1 minute
        return f"{duration:.2f}s"
    elif duration < 3600:  # Less than 1 hour
        minutes = int(duration // 60)
        seconds = duration % 60
        return f"{minutes}m {seconds:.1f}s"
    else:  # 1 hour or more
        hours = int(duration // 3600)
        minutes = int((duration % 3600) // 60)
        seconds = duration % 60
        return f"{hours}h {minutes}m {seconds:.1f}s"


def measure_time(func: Callable) -> Callable:
    """
    Decorator to measure the execution time of a function.

    Args:
        func: Function to measure.

    Returns:
        Decorated function that returns (result, duration).
    """

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        with Timer() as timer:
            result = func(*args, **kwargs)
        return result, timer.duration

    return wrapper


@contextmanager
def measure_time_context() -> Generator[Timer, None, None]:
    """
    Context manager to measure execution time.

    Yields:
        Timer: Timer instance for measuring time.
    """
    timer = Timer()
    timer.start()
    try:
        yield timer
    finally:
        timer.stop()


def get_current_timestamp() -> str:
    """
    Get current timestamp as a formatted string.

    Returns:
        str: Current timestamp in ISO format.
    """
    return datetime.now().isoformat()


def parse_duration(duration_str: str) -> float:
    """
    Parse a duration string to seconds.

    Args:
        duration_str (str): Duration string (e.g., "1h30m", "45s", "2.5m").

    Returns:
        float: Duration in seconds.

    Raises:
        ValueError: If the duration string is invalid.
    """
    duration_str = duration_str.strip().lower()

    if not duration_str:
        return 0.0

    # Handle simple number (assume seconds)
    try:
        return float(duration_str)
    except ValueError:
        pass

    # Parse complex duration strings
    total_seconds = 0.0

    # Extract hours
    if "h" in duration_str:
        parts = duration_str.split("h")
        if len(parts) == 2:
            hours = float(parts[0])
            total_seconds += hours * 3600
            duration_str = parts[1]

    # Extract minutes
    if "m" in duration_str:
        parts = duration_str.split("m")
        if len(parts) == 2:
            minutes = float(parts[0])
            total_seconds += minutes * 60
            duration_str = parts[1]

    # Extract seconds
    if "s" in duration_str:
        parts = duration_str.split("s")
        if len(parts) == 2:
            seconds = float(parts[0])
            total_seconds += seconds
            duration_str = parts[1]

    # Handle remaining string
    if duration_str.strip():
        try:
            remaining = float(duration_str.strip())
            total_seconds += remaining
        except ValueError:
            raise ValueError(f"Invalid duration string: {duration_str}")

    return total_seconds


def sleep_with_progress(
    duration: float, progress_callback: Optional[Callable] = None
) -> None:
    """
    Sleep for a duration with optional progress callback.

    Args:
        duration (float): Duration to sleep in seconds.
        progress_callback (callable): Optional callback for progress updates.
    """
    if duration <= 0:
        return

    if progress_callback is None:
        time.sleep(duration)
        return

    # Sleep in small increments and call progress callback
    increment = 0.1  # 100ms increments
    elapsed = 0.0

    while elapsed < duration:
        time.sleep(min(increment, duration - elapsed))
        elapsed += increment
        progress = min(elapsed / duration, 1.0)
        progress_callback(progress)
