"""
Result of command execution.

This module provides the CommandResult class that encapsulates the result
of executing a command, including status, output, timing information, and
metadata.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional

from ..types import CommandStatus


@dataclass
class CommandResult:
    """
    Result of command execution.

    This class encapsulates the result of executing a command, including
    status, output, timing information, and metadata.

    Attributes:
        command_id (str): Unique identifier for the command.
        status (CommandStatus): Execution status.
        output (str): Standard output from the command.
        error (str): Error output from the command.
        return_code (int): Return code of the command.
        execution_time (float): Time taken to execute in seconds.
        metadata (Dict[str, Any]): Additional metadata about the execution.
        timestamp (datetime): When the command was executed.
    """

    command_id: str
    status: CommandStatus
    output: str = ""
    error: str = ""
    return_code: int = 0
    execution_time: float = 0.0
    metadata: Optional[Dict[str, Any]] = None
    timestamp: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.metadata is None:
            self.metadata = {}
        if self.timestamp is None:
            self.timestamp = datetime.now()

    @property
    def is_success(self) -> bool:
        """Check if the command executed successfully."""
        return self.status == CommandStatus.SUCCESS

    @property
    def is_failed(self) -> bool:
        """Check if the command failed."""
        return self.status == CommandStatus.FAILED

    @property
    def has_output(self) -> bool:
        """Check if the command produced output."""
        return bool(self.output.strip())

    @property
    def has_error(self) -> bool:
        """Check if the command produced errors."""
        return bool(self.error.strip())
