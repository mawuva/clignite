"""
Results for the CLI starter kit.

This module provides the ExecutionResult and CommandResult classes that
encapsulate the results of command executions and provide summary information
about the overall execution.

The ResultAggregator class is used to aggregate the results of multiple
command executions and provide summary information about the overall execution.
"""

from .command_result import CommandResult
from .execution_result import ExecutionResult
from .result_aggregator import ResultAggregator

__all__ = [
    "ExecutionResult",
    "CommandResult",
    "ResultAggregator",
]
