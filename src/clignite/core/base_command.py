"""
Command pattern implementation for Clignite.

This module provides the Command pattern implementation that allows
encapsulating different types of operations (subprocess, internal, custom operations)
into a unified interface.

It also provides a base class for all commands that implements the Command pattern.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from clignite.utils import sanitize_command_id

from .context import ExecutionContext
from .results.command_result import CommandResult
from .types import CommandType


class Command(ABC):
    """
    Abstract base class for all commands.

    This class defines the interface that all command types must implement.
    It follows the Command pattern to encapsulate operations and make them
    easily composable and executable.

    Attributes:
        command_id (str): Unique identifier for this command.
        display_name (str): Human-readable name for display purposes.
        command_type (CommandType): Type of this command.
        description (str): Description of what this command does.
    """

    def __init__(
        self,
        command_id: str,
        display_name: str,
        command_type: CommandType,
        description: str = "",
    ):
        """
        Initialize a command.

        Args:
            command_id (str): Unique identifier for this command.
            display_name (str): Human-readable name for display purposes.
            command_type (CommandType): Type of this command.
            description (str): Description of what this command does.
        """
        self.command_id = sanitize_command_id(command_id)
        self.display_name = display_name
        self.command_type = command_type
        self.description = description
        self._start_time: Optional[datetime] = None
        self._end_time: Optional[datetime] = None

    @abstractmethod
    def execute(self, context: "ExecutionContext") -> CommandResult:
        """
        Execute the command.

        Args:
            context (ExecutionContext): Execution context with configuration.

        Returns:
            CommandResult: Result of the command execution.
        """
        pass

    @abstractmethod
    def can_undo(self) -> bool:
        """
        Check if this command can be undone.

        Returns:
            bool: True if the command can be undone, False otherwise.
        """
        pass

    @abstractmethod
    def undo(self, context: "ExecutionContext") -> CommandResult:
        """
        Undo the command (if supported).

        Args:
            context (ExecutionContext): Execution context with configuration.

        Returns:
            CommandResult: Result of the undo operation.
        """
        pass

    def validate(self, context: "ExecutionContext") -> bool:
        """
        Validate that the command can be executed in the given context.

        Args:
            context (ExecutionContext): Execution context to validate against.

        Returns:
            bool: True if the command is valid, False otherwise.
        """
        return True

    def get_dependencies(self) -> List[str]:
        """
        Get list of command IDs that this command depends on.

        Returns:
            List[str]: List of command IDs that must be executed before this one.
        """
        return []

    def get_estimated_duration(self) -> float:
        """
        Get estimated execution duration in seconds.

        Returns:
            float: Estimated duration in seconds, or 0 if unknown.
        """
        return 0.0

    def start_execution(self) -> None:
        """Mark the start of command execution."""
        self._start_time = datetime.now()

    def end_execution(self) -> None:
        """Mark the end of command execution."""
        self._end_time = datetime.now()

    @property
    def execution_time(self) -> float:
        """Get the execution time in seconds."""
        if self._start_time and self._end_time:
            return (self._end_time - self._start_time).total_seconds()
        return 0.0

    def __str__(self) -> str:
        """String representation of the command."""
        return f"{self.command_type.value}: {self.display_name} ({self.command_id})"

    def __repr__(self) -> str:
        """Detailed string representation of the command."""
        return f"Command(id='{self.command_id}', name='{self.display_name}', type={self.command_type.value})"
