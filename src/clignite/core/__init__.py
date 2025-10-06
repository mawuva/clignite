"""
Core components for Clignite.

This module provides the foundational components for a flexible and extensible
command execution system with support for different types of commands and
customizable display options.
"""

from .base_command import Command
from .context import ExecutionContext
from .results import CommandResult, ExecutionResult, ResultAggregator
from .types import CommandStatus, CommandType, ExecutionStatus

__all__ = [
    # Types
    "CommandType",
    "CommandStatus",
    "ExecutionStatus",
    # Results
    "CommandResult",
    "ExecutionResult",
    "ResultAggregator",
    # Core classes
    "ExecutionContext",
    "Command",
]
