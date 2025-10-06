"""
Base executor for Clignite.

This module provides the base class for all executors.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING, Any

# Import CommandType at module level for runtime use
from clignite.core.types import CommandStatus, CommandType

if TYPE_CHECKING:
    from clignite.core import CommandResult, ExecutionContext


class BaseExecutor(ABC):
    """
    Abstract base class for all executors.

    This class defines the interface that all executor types must implement.
    Executors are responsible for the actual execution logic of different
    command types.
    """

    def __init__(self, command_type: "CommandType"):
        """
        Initialize the executor.

        Args:
            command_type (CommandType): Type of commands this executor handles.
        """
        self.command_type = command_type

    @abstractmethod
    def execute(
        self,
        command_id: str,
        display_name: str,
        context: "ExecutionContext",
        **kwargs: Any,
    ) -> "CommandResult":
        """
        Execute a command of this executor's type.

        Args:
            command_id (str): Unique identifier for the command.
            display_name (str): Human-readable name for display purposes.
            context (ExecutionContext): Execution context with configuration.
            **kwargs: Additional command-specific parameters.

        Returns:
            CommandResult: Result of the command execution.
        """
        pass

    @abstractmethod
    def can_undo(self, **kwargs: Any) -> bool:
        """
        Check if a command of this type can be undone.

        Args:
            **kwargs: Command-specific parameters.

        Returns:
            bool: True if the command can be undone, False otherwise.
        """
        pass

    @abstractmethod
    def undo(
        self,
        command_id: str,
        display_name: str,
        context: "ExecutionContext",
        **kwargs: Any,
    ) -> "CommandResult":
        """
        Undo a command of this executor's type.

        Args:
            command_id (str): Unique identifier for the command.
            display_name (str): Human-readable name for display purposes.
            context (ExecutionContext): Execution context with configuration.
            **kwargs: Additional command-specific parameters.

        Returns:
            CommandResult: Result of the undo operation.
        """
        pass

    def validate(self, context: "ExecutionContext", **kwargs: Any) -> bool:
        """
        Validate that a command can be executed in the given context.

        Args:
            context (ExecutionContext): Execution context to validate against.
            **kwargs: Command-specific parameters.

        Returns:
            bool: True if the command is valid, False otherwise.
        """
        return True

    def get_estimated_duration(self, **kwargs: Any) -> float:
        """
        Get estimated execution duration in seconds.

        Args:
            **kwargs: Command-specific parameters.

        Returns:
            float: Estimated duration in seconds, or 0 if unknown.
        """
        return 0.0

    def _create_command_result(
        self,
        command_id: str,
        status: CommandStatus,
        output: str,
        error: str,
        return_code: int,
        execution_time: float,
        metadata: dict[str, Any],
        timestamp: datetime,
    ) -> "CommandResult":
        """
        Create a CommandResult object.

        This is a helper method that can be used by all executor implementations
        to create consistent CommandResult objects.

        Args:
            command_id (str): Unique identifier for the command.
            status (CommandStatus): Status of the command execution.
            output (str): Standard output from the command.
            error (str): Error output from the command.
            return_code (int): Return code from the command.
            execution_time (float): Time taken to execute the command.
            metadata (dict[str, Any]): Additional metadata about the command.
            timestamp (datetime): When the command was executed.

        Returns:
            CommandResult: The created command result object.
        """
        # Import here to avoid circular import
        from clignite.core.results.command_result import CommandResult

        return CommandResult(
            command_id=command_id,
            status=status,
            output=output,
            error=error,
            return_code=return_code,
            execution_time=execution_time,
            metadata=metadata,
            timestamp=timestamp,
        )
