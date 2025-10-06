"""
Aggregator for managing multiple execution results.

This module provides the ResultAggregator class that manages multiple
execution results and provides summary information about the overall execution.
"""

from typing import Any, Dict, Iterator, List

from ..types import ExecutionStatus
from .execution_result import ExecutionResult


class ResultAggregator:
    """
    Aggregator for managing multiple execution results.

    This class provides functionality to collect, analyze, and report
    on multiple execution results.
    """

    def __init__(self) -> None:
        """Initialize the result aggregator."""
        self.executions: List[ExecutionResult] = []

    def add_execution(self, execution: ExecutionResult) -> None:
        """
        Add an execution result to the aggregator.

        Args:
            execution (ExecutionResult): Execution result to add.
        """
        self.executions.append(execution)

    def get_overall_summary(self) -> Dict[str, Any]:
        """
        Get an overall summary of all executions.

        Returns:
            Dict[str, Any]: Overall summary information.
        """
        if not self.executions:
            return {
                "total_executions": 0,
                "total_commands": 0,
                "overall_success_rate": 0.0,
                "total_duration": 0.0,
            }

        total_executions = len(self.executions)
        total_commands = sum(e.total_count for e in self.executions)
        total_successful = sum(e.success_count for e in self.executions)
        total_duration = sum(e.total_duration for e in self.executions)

        overall_success_rate = (
            (total_successful / total_commands * 100) if total_commands > 0 else 0.0
        )

        return {
            "total_executions": total_executions,
            "total_commands": total_commands,
            "total_successful": total_successful,
            "total_failed": sum(e.failure_count for e in self.executions),
            "overall_success_rate": overall_success_rate,
            "total_duration": total_duration,
            "average_duration": (
                total_duration / total_executions if total_executions > 0 else 0.0
            ),
        }

    def get_executions_by_status(
        self, status: ExecutionStatus
    ) -> List[ExecutionResult]:
        """Get all executions with a specific status."""
        return [e for e in self.executions if e.status == status]

    def clear(self) -> None:
        """Clear all execution results."""
        self.executions.clear()

    def __len__(self) -> int:
        """Get the number of executions."""
        return len(self.executions)

    def __iter__(self) -> Iterator[ExecutionResult]:
        """Iterate over execution results."""
        return iter(self.executions)
