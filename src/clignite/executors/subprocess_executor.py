"""
Subprocess executor implementation.

This module provides the SubprocessExecutor class for executing external
commands like black, ruff, mypy, etc. with proper error handling and
output capture.
"""

import shlex
import subprocess
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

# Import CommandType at module level for runtime use
from clignite.core.types import CommandStatus, CommandType

if TYPE_CHECKING:
    from clignite.core import CommandResult, ExecutionContext

from clignite.utils import Timer, format_duration

from .base_executor import BaseExecutor


class SubprocessExecutor(BaseExecutor):
    """
    Executor for external subprocess commands.

    This class handles the execution of external commands like black, ruff,
    mypy, etc. with proper error handling, output capture, and timeout support.
    """

    def __init__(self) -> None:
        """Initialize the subprocess executor."""
        super().__init__(CommandType.SUBPROCESS)

    def execute(
        self,
        command_id: str,
        display_name: str,
        context: "ExecutionContext",
        **kwargs: Any,
    ) -> "CommandResult":
        """
        Execute a subprocess command.

        Args:
            command_id (str): Unique identifier for this command.
            display_name (str): Human-readable name for display purposes.
            context (ExecutionContext): Execution context with configuration.
            **kwargs: Command-specific parameters including:
                - command (Union[str, List[str]]): Command and arguments to execute.
                - timeout (Optional[float]): Timeout for command execution in seconds.
                - capture_output (bool): Whether to capture stdout and stderr.
                - cwd (Optional[Union[str, Path]]): Working directory for the command.
                - env (Optional[Dict[str, str]]): Environment variables.
                - shell (bool): Whether to use shell for execution.
                - check_return_code (bool): Whether to treat non-zero return codes as errors.

        Returns:
            CommandResult: Result of the command execution.
        """
        # Extract parameters from kwargs
        command = kwargs.get("command")
        timeout = kwargs.get("timeout")
        capture_output = kwargs.get("capture_output", True)
        cwd = kwargs.get("cwd")
        env = kwargs.get("env")
        shell = kwargs.get("shell", False)
        check_return_code = kwargs.get("check_return_code", True)

        with Timer() as timer:
            try:
                # Convert string command to list if needed
                if isinstance(command, str):
                    if shell:
                        cmd: str | list[str] = command
                    else:
                        cmd = shlex.split(command)
                else:
                    cmd = command or []

                # Prepare environment
                exec_env = context.environment.copy()
                if env:
                    exec_env.update(env)

                # Prepare working directory
                exec_cwd: str | Path = cwd or context.working_directory
                if isinstance(exec_cwd, str):
                    exec_cwd = Path(exec_cwd)

                # Use context timeout if not specified
                exec_timeout = timeout or context.timeout

                # Execute command
                if context.dry_run:
                    output = f"[DRY RUN] Would execute: {' '.join(cmd) if isinstance(cmd, list) else cmd}"
                    error = ""
                    return_code = 0
                else:
                    result = subprocess.run(
                        cmd,
                        capture_output=capture_output,
                        text=True,
                        cwd=exec_cwd,
                        env=exec_env,
                        shell=shell,
                        timeout=exec_timeout,
                    )

                    output = str(result.stdout) if capture_output else ""
                    error = str(result.stderr) if capture_output else ""
                    return_code = result.returncode

                    # Determine status
                if context.dry_run:
                    status = CommandStatus.SUCCESS
                elif return_code == 0:
                    status = CommandStatus.SUCCESS
                elif check_return_code:
                    status = CommandStatus.FAILED
                else:
                    status = CommandStatus.SUCCESS  # Non-zero return code is acceptable

                # Calculate execution time
                execution_time = timer.duration or 0.0

                return self._create_command_result(
                    command_id=command_id,
                    status=status,
                    output=output,
                    error=error,
                    return_code=return_code,
                    execution_time=execution_time,
                    metadata={
                        "command": cmd if isinstance(cmd, list) else [cmd],
                        "working_directory": str(exec_cwd),
                        "timeout": exec_timeout,
                        "shell": shell,
                        "capture_output": capture_output,
                        "formatted_duration": format_duration(execution_time),
                    },
                    timestamp=datetime.now(),
                )

            except subprocess.TimeoutExpired as e:
                execution_time = timer.duration or 0.0

                return self._create_command_result(
                    command_id=command_id,
                    status=CommandStatus.FAILED,
                    output=str(e.stdout) if e.stdout else "",
                    error=f"Command timed out after {exec_timeout} seconds",
                    return_code=-1,
                    execution_time=execution_time,
                    metadata={
                        "command": cmd if isinstance(cmd, list) else [cmd],
                        "timeout": exec_timeout,
                        "error_type": "timeout",
                    },
                    timestamp=datetime.now(),
                )

            except Exception as e:
                execution_time = timer.duration or 0.0

                return self._create_command_result(
                    command_id=command_id,
                    status=CommandStatus.FAILED,
                    output="",
                    error=f"Command failed: {str(e)}",
                    return_code=-1,
                    execution_time=execution_time,
                    metadata={
                        "command": cmd if isinstance(cmd, list) else [cmd],
                        "error_type": type(e).__name__,
                    },
                    timestamp=datetime.now(),
                )

    def can_undo(self, **kwargs: Any) -> bool:
        """
        Check if a subprocess command can be undone.

        Args:
            **kwargs: Command-specific parameters (ignored).

        Returns:
            bool: False - subprocess commands generally cannot be undone.
        """
        return False

    def undo(
        self,
        command_id: str,
        display_name: str,
        context: "ExecutionContext",
        **kwargs: Any,
    ) -> "CommandResult":
        """
        Undo a subprocess command (not supported).

        Args:
            command_id (str): Unique identifier for the command.
            display_name (str): Human-readable name for display purposes.
            context (ExecutionContext): Execution context with configuration.
            **kwargs: Additional parameters (ignored).

        Returns:
            CommandResult: Result indicating undo is not supported.
        """
        return self._create_command_result(
            command_id=command_id,
            status=CommandStatus.FAILED,
            output="",
            error="Subprocess commands cannot be undone",
            return_code=-1,
            execution_time=0.0,
            metadata={"error_type": "unsupported_undo"},
            timestamp=datetime.now(),
        )

    def validate(self, context: "ExecutionContext", **kwargs: Any) -> bool:
        """
        Validate that a subprocess command can be executed.

        Args:
            context (ExecutionContext): Execution context to validate against.
            **kwargs: Command-specific parameters including:
                - command (Union[str, List[str]]): Command to validate.

        Returns:
            bool: True if the command is valid, False otherwise.
        """
        command = kwargs.get("command")
        if not command:
            return False

        # Check if command exists (basic validation)
        if isinstance(command, list) and len(command) > 0:
            # For list commands, check if the first element (executable) exists
            # This is a basic check - in practice, you might want to check PATH
            return True
        elif isinstance(command, str) and command.strip():
            return True

        return False

    def get_estimated_duration(self, **kwargs: Any) -> float:
        """
        Get estimated execution duration for a subprocess command.

        Args:
            **kwargs: Command-specific parameters including:
                - command (Union[str, List[str]]): Command to estimate duration for.

        Returns:
            float: Estimated duration in seconds (default: 1.0).
        """
        # Simple heuristic: assume most commands take about 1 second
        # In practice, this could be more sophisticated based on command type
        return 1.0
