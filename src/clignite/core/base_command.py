"""
Command pattern implementation for Clignite.

This module provides the Command pattern implementation that allows
encapsulating different types of operations (subprocess, internal, custom operations)
into a unified interface.

It also provides a base class for all commands that implements the Command pattern.
"""

from abc import ABC
from datetime import datetime
from typing import Any, Dict, Optional

from clignite.executors import BaseExecutor
from clignite.utils import sanitize_command_id

from .context import ExecutionContext
from .results.command_result import CommandResult
from .types import CommandType


class Command(ABC):
    """
    Command class that encapsulates operations and delegates execution.

    This class follows the Command pattern with Strategy pattern to separate
    command data from execution logic. It uses composition to delegate
    execution to specific executors.

    Attributes:
        command_id (str): Unique identifier for this command.
        display_name (str): Human-readable name for display purposes.
        command_type (CommandType): Type of this command.
        description (str): Description of what this command does.
        executor (BaseExecutor): Executor responsible for executing this command.
    """

    def __init__(
        self,
        command_id: str,
        display_name: str,
        command_type: CommandType,
        executor: BaseExecutor,
        description: str = "",
    ):
        """
        Initialize a command.

        Args:
            command_id (str): Unique identifier for this command.
            display_name (str): Human-readable name for display purposes.
            command_type (CommandType): Type of this command.
            executor (BaseExecutor): Executor responsible for executing this command.
            description (str): Description of what this command does.
        """
        self.command_id = sanitize_command_id(command_id)
        self.display_name = display_name
        self.command_type = command_type
        self.executor = executor
        self.description = description
        self._start_time: Optional[datetime] = None
        self._end_time: Optional[datetime] = None

    def _get_executor_kwargs(self) -> Dict[str, Any]:
        """
        Get configuration from executor attributes.

        Returns:
            Dict[str, Any]: Dictionary of executor configuration parameters.
        """
        executor_kwargs = {}
        for attr_name in dir(self.executor):
            if attr_name.startswith("_") and not attr_name.startswith("__"):
                attr_value = getattr(self.executor, attr_name)
                if attr_value is not None:
                    executor_kwargs[attr_name[1:]] = (
                        attr_value  # Remove leading underscore
                    )
        return executor_kwargs

    def execute(self, context: "ExecutionContext") -> CommandResult:
        """
        Execute the command by delegating to the executor.

        Args:
            context (ExecutionContext): Execution context with configuration.

        Returns:
            CommandResult: Result of the command execution.
        """
        return self.executor.execute(
            command_id=self.command_id,
            display_name=self.display_name,
            context=context,
            **self._get_executor_kwargs(),
        )

    def can_undo(self) -> bool:
        """
        Check if this command can be undone.

        Returns:
            bool: True if the command can be undone, False otherwise.
        """
        return self.executor.can_undo(**self._get_executor_kwargs())

    def undo(self, context: "ExecutionContext") -> CommandResult:
        """
        Undo the command (if supported).

        Args:
            context (ExecutionContext): Execution context with configuration.

        Returns:
            CommandResult: Result of the undo operation.
        """
        return self.executor.undo(
            command_id=self.command_id,
            display_name=self.display_name,
            context=context,
            **self._get_executor_kwargs(),
        )

    def validate(self, context: "ExecutionContext") -> bool:
        """
        Validate that the command can be executed in the given context.

        Args:
            context (ExecutionContext): Execution context to validate against.

        Returns:
            bool: True if the command is valid, False otherwise.
        """
        return self.executor.validate(context, **self._get_executor_kwargs())

    def get_estimated_duration(self) -> float:
        """
        Get estimated execution duration in seconds.

        Returns:
            float: Estimated duration in seconds, or 0 if unknown.
        """
        return self.executor.get_estimated_duration(**self._get_executor_kwargs())

    def __str__(self) -> str:
        """String representation of the command."""
        return f"{self.command_type.value}: {self.display_name} ({self.command_id})"

    def __repr__(self) -> str:
        """Detailed string representation of the command."""
        return f"Command(id='{self.command_id}', name='{self.display_name}', type={self.command_type.value})"
