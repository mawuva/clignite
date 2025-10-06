"""
Result of executing a plan or set of commands.

This module provides the ExecutionResult class that aggregates the results
of multiple command executions and provides summary information about the
overall execution.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..types import CommandStatus, ExecutionStatus
from .command_result import CommandResult


@dataclass
class ExecutionResult:
    """
    Result of executing a plan or set of commands.

    This class aggregates the results of multiple command executions
    and provides summary information about the overall execution.

    Attributes:
        execution_id (str): Unique identifier for this execution.
        status (ExecutionStatus): Overall execution status.
        results (List[CommandResult]): Results of individual commands.
        start_time (datetime): When the execution started.
        end_time (Optional[datetime]): When the execution ended.
        total_duration (float): Total execution time in seconds.
        metadata (Dict[str, Any]): Additional metadata about the execution.
    """

    execution_id: str
    status: ExecutionStatus
    results: List[CommandResult] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    total_duration: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Post-initialization processing."""
        if self.end_time:
            self.total_duration = (self.end_time - self.start_time).total_seconds()

    def add_result(self, result: CommandResult) -> None:
        """
        Add a command result to this execution result.

        Args:
            result (CommandResult): Command result to add.
        """
        self.results.append(result)
        self._update_status()

    def add_results(self, results: List[CommandResult]) -> None:
        """
        Add multiple command results to this execution result.

        Args:
            results (List[CommandResult]): Command results to add.
        """
        self.results.extend(results)
        self._update_status()

    def _update_status(self) -> None:
        """Update the overall execution status based on individual results."""
        if not self.results:
            self.status = ExecutionStatus.PENDING
            return

        # Check if all commands are pending
        if all(r.status == CommandStatus.PENDING for r in self.results):
            self.status = ExecutionStatus.PENDING
            return

        # Check if any command is still running
        if any(r.status == CommandStatus.RUNNING for r in self.results):
            self.status = ExecutionStatus.RUNNING
            return

        # Check if all commands completed successfully
        if all(r.status == CommandStatus.SUCCESS for r in self.results):
            self.status = ExecutionStatus.COMPLETED
            return

        # Check if any command failed
        if any(r.status == CommandStatus.FAILED for r in self.results):
            self.status = ExecutionStatus.PARTIAL
            return

        # Check if any command was cancelled
        if any(r.status == CommandStatus.CANCELLED for r in self.results):
            self.status = ExecutionStatus.CANCELLED
            return

    def finish(self) -> None:
        """Mark the execution as finished and update timing."""
        self.end_time = datetime.now()
        if self.start_time:
            self.total_duration = (self.end_time - self.start_time).total_seconds()
        self._update_status()

    @property
    def success_count(self) -> int:
        """Get the number of successful commands."""
        return sum(1 for r in self.results if r.status == CommandStatus.SUCCESS)

    @property
    def failure_count(self) -> int:
        """Get the number of failed commands."""
        return sum(1 for r in self.results if r.status == CommandStatus.FAILED)

    @property
    def pending_count(self) -> int:
        """Get the number of pending commands."""
        return sum(1 for r in self.results if r.status == CommandStatus.PENDING)

    @property
    def running_count(self) -> int:
        """Get the number of running commands."""
        return sum(1 for r in self.results if r.status == CommandStatus.RUNNING)

    @property
    def total_count(self) -> int:
        """Get the total number of commands."""
        return len(self.results)

    @property
    def success_rate(self) -> float:
        """Get the success rate as a percentage."""
        if self.total_count == 0:
            return 0.0
        return (self.success_count / self.total_count) * 100

    @property
    def is_success(self) -> bool:
        """Check if the execution was successful."""
        return self.status == ExecutionStatus.COMPLETED

    @property
    def is_failed(self) -> bool:
        """Check if the execution failed."""
        return self.status == ExecutionStatus.FAILED

    @property
    def is_partial(self) -> bool:
        """Check if the execution was partially successful."""
        return self.status == ExecutionStatus.PARTIAL

    def get_failed_results(self) -> List[CommandResult]:
        """Get all failed command results."""
        return [r for r in self.results if r.status == CommandStatus.FAILED]

    def get_successful_results(self) -> List[CommandResult]:
        """Get all successful command results."""
        return [r for r in self.results if r.status == CommandStatus.SUCCESS]

    def get_results_by_status(self, status: CommandStatus) -> List[CommandResult]:
        """Get all results with a specific status."""
        return [r for r in self.results if r.status == status]

    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the execution results.

        Returns:
            Dict[str, Any]: Summary information.
        """
        return {
            "execution_id": self.execution_id,
            "status": self.status.value,
            "total_commands": self.total_count,
            "successful": self.success_count,
            "failed": self.failure_count,
            "pending": self.pending_count,
            "running": self.running_count,
            "success_rate": self.success_rate,
            "total_duration": self.total_duration,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
        }
