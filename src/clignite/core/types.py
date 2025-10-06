"""
Type definitions for the new runner system.

This module provides all the enums and type definitions used throughout
the CLI starter kit for better type safety and code organization.
"""

from enum import Enum


class CommandType(Enum):
    """Types of commands supported by the CLI starter kit."""

    SUBPROCESS = "subprocess"  # External commands (black, ruff, etc.)
    INTERNAL = "internal"  # Internal commands (clean, etc.)
    CUSTOM = "custom"  # Custom commands


class CommandStatus(Enum):
    """Status of command execution."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SKIPPED = "skipped"


class ExecutionStatus(Enum):
    """Overall execution status."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PARTIAL = "partial"  # Some commands failed
