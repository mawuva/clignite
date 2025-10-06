"""
Generic utilities package for CLI starter kit.

This module provides shared utility functions and helpers that can be used
across different components of the CLI starter kit.
"""

from .helpers import create_execution_id, format_command_output, sanitize_command_id
from .timing import (
    Timer,
    format_duration,
    measure_time,
    sleep_with_progress,
)

__all__ = [
    # Helper functions
    "create_execution_id",
    "sanitize_command_id",
    "format_command_output",
    # Timing functions
    "Timer",
    "format_duration",
    "measure_time",
    "sleep_with_progress",
]
