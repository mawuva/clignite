"""
Internal executor implementation.

This module provides the InternalExecutor class for executing internal
functions and operations within the application.
"""

import inspect
from datetime import datetime
from typing import TYPE_CHECKING, Any, Callable

# Import CommandType at module level for runtime use
from clignite.core.types import CommandType

if TYPE_CHECKING:
    from clignite.core import CommandResult, ExecutionContext

from clignite.utils import Timer

from .base_executor import BaseExecutor


class InternalExecutor(BaseExecutor):
    """
    Executor for internal functions and operations.

    This class handles the execution of internal functions like cleanup,
    validation, file operations, etc. with proper error handling and
    result formatting.
    """

    def __init__(self) -> None:
        """Initialize the internal executor."""
        super().__init__(CommandType.INTERNAL)

    def _prepare_arguments(
        self,
        function: Callable[..., Any],
        args: list[Any] | None,
        kwargs: dict[str, Any] | None,
        context: "ExecutionContext",
    ) -> tuple[list[Any], dict[str, Any]]:
        """Prepare arguments for function execution."""
        exec_args = args or []
        exec_kwargs = kwargs or {}

        # Add context to kwargs if function accepts it
        sig = inspect.signature(function)
        if "context" in sig.parameters:
            exec_kwargs["context"] = context

        return exec_args, exec_kwargs

    def _handle_dry_run(
        self, function: Callable[..., Any], operation_type: str = "execute"
    ) -> str:
        """Handle dry run execution."""
        function_name = getattr(function, "__name__", str(function))
        return f"[DRY RUN] Would {operation_type} function: {function_name}"

    def _process_result(
        self, result: Any, operation_type: str = "Operation"
    ) -> tuple[str, str, int]:
        """Process function result and return output, error, return_code."""
        # Import here to avoid circular import
        from clignite.core.results.command_result import CommandResult

        if isinstance(result, CommandResult):
            # Function already returned a CommandResult - this should not happen in this method
            # as it should be handled by the caller
            return "", "", 0
        elif isinstance(result, tuple) and len(result) == 2:
            # Function returned (success, message) tuple
            success, message = result
            output = str(message) if message else ""
            error = "" if success else str(message)
            return_code = 0 if success else 1
        elif isinstance(result, bool):
            # Function returned boolean
            success_msg = (
                f"{operation_type} completed successfully"
                if result
                else f"{operation_type} failed"
            )
            output = success_msg if result else f"{operation_type} failed"
            error = "" if result else f"{operation_type} failed"
            return_code = 0 if result else 1
        else:
            # Function returned other type
            output = str(result) if result is not None else ""
            error = ""
            return_code = 0

        return output, error, return_code

    def _execute_function_with_timer(
        self,
        function: Callable[..., Any],
        exec_args: list[Any],
        exec_kwargs: dict[str, Any],
        context: "ExecutionContext",
        operation_type: str = "execute",
    ) -> tuple[Any, str, str, int, float]:
        """Execute function with timer and handle dry run."""
        with Timer() as timer:
            if context.dry_run:
                result = self._handle_dry_run(function, operation_type)
                return result, "", "", 0, timer.duration or 0.0
            else:
                result = function(*exec_args, **exec_kwargs)
                output, error, return_code = self._process_result(
                    result, operation_type
                )
                return result, output, error, return_code, timer.duration or 0.0

    def execute(
        self,
        command_id: str,
        display_name: str,
        context: "ExecutionContext",
        **kwargs: Any,
    ) -> "CommandResult":
        """
        Execute an internal function.

        Args:
            command_id (str): Unique identifier for this command.
            display_name (str): Human-readable name for display purposes.
            context (ExecutionContext): Execution context with configuration.
            **kwargs: Command-specific parameters including:
                - function (Callable): Function to execute.
                - args (Optional[List[Any]]): Positional arguments for the function.
                - kwargs (Optional[Dict[str, Any]]): Keyword arguments for the function.

        Returns:
            CommandResult: Result of the function execution.
        """
        # Extract parameters from kwargs
        function = kwargs.get("function")
        args = kwargs.get("args")
        exec_kwargs = kwargs.get("kwargs")

        if not function:
            # Import here to avoid circular import
            from clignite.core.types import CommandStatus

            return self._create_command_result(
                command_id=command_id,
                status=CommandStatus.FAILED,
                output="",
                error="No function provided",
                return_code=-1,
                execution_time=0.0,
                metadata={"error_type": "no_function"},
                timestamp=datetime.now(),
            )

        try:
            # Prepare arguments (needed for metadata in both cases)
            exec_args, exec_kwargs = self._prepare_arguments(
                function, args, exec_kwargs, context
            )

            # Handle dry run
            if context.dry_run:
                function_name = getattr(function, "__name__", str(function))
                output = f"[DRY RUN] Would execute function: {function_name}"
                error = ""
                return_code = 0
                execution_time = 0.0
                result = None
            else:
                # Execute function
                result, output, error, return_code, execution_time = (
                    self._execute_function_with_timer(
                        function, exec_args, exec_kwargs, context, "execute"
                    )
                )

            # Import here to avoid circular import
            from clignite.core import CommandResult, CommandStatus

            # Handle CommandResult return type
            if isinstance(result, CommandResult):
                return result

            # Determine status
            if context.dry_run:
                status = CommandStatus.SUCCESS
            elif return_code == 0:
                status = CommandStatus.SUCCESS
            else:
                status = CommandStatus.FAILED

            return self._create_command_result(
                command_id=command_id,
                status=status,
                output=output,
                error=error,
                return_code=return_code,
                execution_time=execution_time,
                metadata={
                    "function_name": getattr(function, "__name__", str(function)),
                    "args": exec_args,
                    "kwargs": exec_kwargs,
                    "result_type": type(result).__name__,
                },
                timestamp=datetime.now(),
            )

        except Exception as e:
            # Import here to avoid circular import
            from clignite.core.types import CommandStatus

            return self._create_command_result(
                command_id=command_id,
                status=CommandStatus.FAILED,
                output="",
                error=str(e),
                return_code=-1,
                execution_time=0.0,
                metadata={
                    "function_name": getattr(function, "__name__", str(function)),
                    "error_type": type(e).__name__,
                },
                timestamp=datetime.now(),
            )

    def can_undo(self, can_undo: bool = False, **kwargs: Any) -> bool:
        """
        Check if an internal command can be undone.

        Args:
            can_undo (bool): Whether the command can be undone.
            **kwargs: Additional parameters (ignored).

        Returns:
            bool: True if the command can be undone, False otherwise.
        """
        return can_undo

    def undo(
        self,
        command_id: str,
        display_name: str,
        context: "ExecutionContext",
        **kwargs: Any,
    ) -> "CommandResult":
        """
        Undo an internal command.

        Args:
            command_id (str): Unique identifier for the command.
            display_name (str): Human-readable name for display purposes.
            context (ExecutionContext): Execution context with configuration.
            **kwargs: Command-specific parameters including:
                - undo_function (Optional[Callable]): Function to undo the operation.
                - undo_args (Optional[List[Any]]): Positional arguments for undo function.
                - undo_kwargs (Optional[Dict[str, Any]]): Keyword arguments for undo function.

        Returns:
            CommandResult: Result of the undo operation.
        """
        # Extract parameters from kwargs
        undo_function = kwargs.get("undo_function")
        undo_args = kwargs.get("undo_args")
        undo_kwargs = kwargs.get("undo_kwargs")

        if not undo_function:
            # Import here to avoid circular import
            from clignite.core.types import CommandStatus

            return self._create_command_result(
                command_id=command_id,
                status=CommandStatus.FAILED,
                output="",
                error="No undo function provided",
                return_code=-1,
                execution_time=0.0,
                metadata={"error_type": "no_undo_function"},
                timestamp=datetime.now(),
            )

        try:
            # Prepare undo arguments (needed for metadata in both cases)
            exec_args, exec_kwargs = self._prepare_arguments(
                undo_function, undo_args, undo_kwargs, context
            )

            # Handle dry run
            if context.dry_run:
                undo_function_name = getattr(
                    undo_function, "__name__", str(undo_function)
                )
                output = f"[DRY RUN] Would undo function: {undo_function_name}"
                error = ""
                return_code = 0
                execution_time = 0.0
                result = None
            else:
                # Execute undo function
                result, output, error, return_code, execution_time = (
                    self._execute_function_with_timer(
                        undo_function, exec_args, exec_kwargs, context, "undo"
                    )
                )

            # Import here to avoid circular import
            from clignite.core import CommandResult, CommandStatus

            # Handle CommandResult return type
            if isinstance(result, CommandResult):
                return result

            # Determine status
            if context.dry_run:
                status = CommandStatus.SUCCESS
            elif return_code == 0:
                status = CommandStatus.SUCCESS
            else:
                status = CommandStatus.FAILED

            return self._create_command_result(
                command_id=command_id,
                status=status,
                output=output,
                error=error,
                return_code=return_code,
                execution_time=execution_time,
                metadata={
                    "undo_function_name": getattr(
                        undo_function, "__name__", str(undo_function)
                    ),
                    "undo_args": exec_args,
                    "undo_kwargs": exec_kwargs,
                    "result_type": type(result).__name__,
                },
                timestamp=datetime.now(),
            )

        except Exception as e:
            # Import here to avoid circular import
            from clignite.core.types import CommandStatus

            return self._create_command_result(
                command_id=command_id,
                status=CommandStatus.FAILED,
                output="",
                error=str(e),
                return_code=-1,
                execution_time=0.0,
                metadata={
                    "undo_function_name": getattr(
                        undo_function, "__name__", str(undo_function)
                    ),
                    "error_type": type(e).__name__,
                },
                timestamp=datetime.now(),
            )

    def validate(self, context: "ExecutionContext", **kwargs: Any) -> bool:
        """
        Validate that an internal function can be executed.

        Args:
            context (ExecutionContext): Execution context to validate against.
            **kwargs: Command-specific parameters including:
                - function (Callable): Function to validate.

        Returns:
            bool: True if the function is valid, False otherwise.
        """
        function = kwargs.get("function")
        return callable(function)

    def get_estimated_duration(self, **kwargs: Any) -> float:
        """
        Get estimated execution duration for an internal function.

        Args:
            **kwargs: Command-specific parameters including:
                - function (Callable): Function to estimate duration for.

        Returns:
            float: Estimated duration in seconds (default: 0.1).
        """
        # Internal functions are typically fast
        return 0.1
