# mypy: ignore-errors

"""
Integration tests for ResultAggregator class - Integration tests only.
"""

from clignite.core.results.command_result import CommandResult
from clignite.core.results.execution_result import ExecutionResult
from clignite.core.results.result_aggregator import ResultAggregator
from clignite.core.types import CommandStatus, ExecutionStatus


class TestResultAggregatorGetOverallSummary:
    """Test cases for ResultAggregator get_overall_summary integration."""

    def test_get_overall_summary_empty_aggregator(self):
        """
        Scenario: Testing get_overall_summary with empty aggregator

        Expected:
        - Should return summary with zero values
        - Should handle empty state gracefully
        - Should provide consistent structure
        """
        aggregator = ResultAggregator()

        summary = aggregator.get_overall_summary()

        assert summary["total_executions"] == 0
        assert summary["total_commands"] == 0
        assert summary["overall_success_rate"] == 0.0
        assert summary["total_duration"] == 0.0

    def test_get_overall_summary_single_execution(self):
        """
        Scenario: Testing get_overall_summary with single execution

        Expected:
        - Should return summary for single execution
        - Should calculate metrics correctly
        - Should handle execution with commands
        """
        aggregator = ResultAggregator()

        # Create execution with commands
        execution = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.COMPLETED,
            total_duration=120.0,
        )

        execution.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
                CommandResult("cmd3", CommandStatus.FAILED),
            ]
        )

        aggregator.add_execution(execution)

        summary = aggregator.get_overall_summary()

        assert summary["total_executions"] == 1
        assert summary["total_commands"] == 3
        assert summary["total_successful"] == 2
        assert summary["total_failed"] == 1
        assert (
            abs(summary["overall_success_rate"] - 66.66666666666667) < 1e-13
        )  # 2/3 * 100
        assert summary["total_duration"] == 120.0
        assert summary["average_duration"] == 120.0

    def test_get_overall_summary_multiple_executions(self):
        """
        Scenario: Testing get_overall_summary with multiple executions

        Expected:
        - Should aggregate metrics from all executions
        - Should calculate overall success rate
        - Should calculate average duration
        """
        aggregator = ResultAggregator()

        # Create multiple executions
        execution1 = ExecutionResult(
            execution_id="exec1", status=ExecutionStatus.COMPLETED, total_duration=100.0
        )
        execution1.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
            ]
        )

        execution2 = ExecutionResult(
            execution_id="exec2", status=ExecutionStatus.PARTIAL, total_duration=200.0
        )
        execution2.add_results(
            [
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.FAILED),
                CommandResult("cmd5", CommandStatus.FAILED),
            ]
        )

        execution3 = ExecutionResult(
            execution_id="exec3", status=ExecutionStatus.COMPLETED, total_duration=150.0
        )
        execution3.add_results([CommandResult("cmd6", CommandStatus.SUCCESS)])

        aggregator.add_execution(execution1)
        aggregator.add_execution(execution2)
        aggregator.add_execution(execution3)

        summary = aggregator.get_overall_summary()

        assert summary["total_executions"] == 3
        assert summary["total_commands"] == 6  # 2 + 3 + 1
        assert summary["total_successful"] == 4  # 2 + 1 + 1
        assert summary["total_failed"] == 2  # 0 + 2 + 0
        assert (
            abs(summary["overall_success_rate"] - 66.66666666666667) < 1e-13
        )  # 4/6 * 100
        assert summary["total_duration"] == 450.0  # 100 + 200 + 150
        assert summary["average_duration"] == 150.0  # 450 / 3

    def test_get_overall_summary_with_zero_commands(self):
        """
        Scenario: Testing get_overall_summary with executions having zero commands

        Expected:
        - Should handle zero commands gracefully
        - Should calculate success rate as 0.0
        - Should not cause division by zero
        """
        aggregator = ResultAggregator()

        # Create execution with no commands
        execution = ExecutionResult(
            execution_id="empty-execution",
            status=ExecutionStatus.COMPLETED,
            total_duration=50.0,
        )

        aggregator.add_execution(execution)

        summary = aggregator.get_overall_summary()

        assert summary["total_executions"] == 1
        assert summary["total_commands"] == 0
        assert summary["total_successful"] == 0
        assert summary["total_failed"] == 0
        assert summary["overall_success_rate"] == 0.0
        assert summary["total_duration"] == 50.0
        assert summary["average_duration"] == 50.0

    def test_get_overall_summary_with_zero_executions(self):
        """
        Scenario: Testing get_overall_summary with zero executions

        Expected:
        - Should handle zero executions gracefully
        - Should return zero values
        - Should not cause division by zero
        - Should not include average_duration key
        """
        aggregator = ResultAggregator()

        summary = aggregator.get_overall_summary()

        assert summary["total_executions"] == 0
        assert summary["total_commands"] == 0
        assert summary["overall_success_rate"] == 0.0
        assert summary["total_duration"] == 0.0
        # average_duration key should not be present when no executions
        assert "average_duration" not in summary


class TestResultAggregatorComplexScenarios:
    """Test cases for ResultAggregator complex integration scenarios."""

    def test_result_aggregator_workflow_simulation(self):
        """
        Scenario: Simulating a complete workflow with multiple executions

        Expected:
        - Should handle workflow progression correctly
        - Should aggregate metrics from all executions
        - Should maintain consistent state
        """
        aggregator = ResultAggregator()

        # Phase 1: Setup execution
        setup_execution = ExecutionResult(
            execution_id="setup-execution",
            status=ExecutionStatus.COMPLETED,
            total_duration=60.0,
        )
        setup_execution.add_results(
            [
                CommandResult("setup-cmd1", CommandStatus.SUCCESS),
                CommandResult("setup-cmd2", CommandStatus.SUCCESS),
            ]
        )

        # Phase 2: Main execution
        main_execution = ExecutionResult(
            execution_id="main-execution",
            status=ExecutionStatus.COMPLETED,
            total_duration=300.0,
        )
        main_execution.add_results(
            [
                CommandResult("main-cmd1", CommandStatus.SUCCESS),
                CommandResult("main-cmd2", CommandStatus.SUCCESS),
                CommandResult("main-cmd3", CommandStatus.SUCCESS),
                CommandResult("main-cmd4", CommandStatus.FAILED),
            ]
        )

        # Phase 3: Cleanup execution
        cleanup_execution = ExecutionResult(
            execution_id="cleanup-execution",
            status=ExecutionStatus.PARTIAL,
            total_duration=30.0,
        )
        cleanup_execution.add_results(
            [
                CommandResult("cleanup-cmd1", CommandStatus.SUCCESS),
                CommandResult("cleanup-cmd2", CommandStatus.FAILED),
            ]
        )

        # Add all executions
        aggregator.add_execution(setup_execution)
        aggregator.add_execution(main_execution)
        aggregator.add_execution(cleanup_execution)

        # Verify overall summary
        summary = aggregator.get_overall_summary()

        assert summary["total_executions"] == 3
        assert summary["total_commands"] == 8  # 2 + 4 + 2
        assert summary["total_successful"] == 6  # 2 + 3 + 1
        assert summary["total_failed"] == 2  # 0 + 1 + 1
        assert summary["overall_success_rate"] == 75.0  # 6/8 * 100
        assert summary["total_duration"] == 390.0  # 60 + 300 + 30
        assert summary["average_duration"] == 130.0  # 390 / 3

    def test_result_aggregator_with_metadata_integration(self):
        """
        Scenario: Testing ResultAggregator with metadata integration

        Expected:
        - Should handle executions with metadata
        - Should preserve metadata through aggregation
        - Should work with complex metadata structures
        """
        aggregator = ResultAggregator()

        # Create executions with metadata
        execution1 = ExecutionResult(
            execution_id="exec1",
            status=ExecutionStatus.COMPLETED,
            total_duration=100.0,
            metadata={"workflow_id": "wf-123", "user_id": "user-456"},
        )
        execution1.add_results([CommandResult("cmd1", CommandStatus.SUCCESS)])

        execution2 = ExecutionResult(
            execution_id="exec2",
            status=ExecutionStatus.COMPLETED,
            total_duration=200.0,
            metadata={"workflow_id": "wf-456", "user_id": "user-789"},
        )
        execution2.add_results([CommandResult("cmd2", CommandStatus.SUCCESS)])

        aggregator.add_execution(execution1)
        aggregator.add_execution(execution2)

        # Verify executions are preserved with metadata
        assert len(aggregator) == 2
        assert aggregator.executions[0].metadata["workflow_id"] == "wf-123"
        assert aggregator.executions[1].metadata["workflow_id"] == "wf-456"

        # Verify summary calculation
        summary = aggregator.get_overall_summary()
        assert summary["total_executions"] == 2
        assert summary["total_commands"] == 2
        assert summary["total_successful"] == 2
        assert summary["overall_success_rate"] == 100.0

    def test_result_aggregator_clear_and_reuse(self):
        """
        Scenario: Testing ResultAggregator clear and reuse functionality

        Expected:
        - Should clear all executions and metrics
        - Should allow adding new executions after clear
        - Should maintain aggregator functionality
        """
        aggregator = ResultAggregator()

        # Add some executions
        execution1 = ExecutionResult("exec1", ExecutionStatus.COMPLETED)
        execution1.add_results([CommandResult("cmd1", CommandStatus.SUCCESS)])
        aggregator.add_execution(execution1)

        execution2 = ExecutionResult("exec2", ExecutionStatus.FAILED)
        execution2.add_results([CommandResult("cmd2", CommandStatus.FAILED)])
        aggregator.add_execution(execution2)

        # Verify initial state
        assert len(aggregator) == 2
        summary1 = aggregator.get_overall_summary()
        assert summary1["total_executions"] == 2

        # Clear aggregator
        aggregator.clear()

        # Verify cleared state
        assert len(aggregator) == 0
        summary2 = aggregator.get_overall_summary()
        assert summary2["total_executions"] == 0

        # Add new executions
        execution3 = ExecutionResult("exec3", ExecutionStatus.COMPLETED)
        execution3.add_results(
            [
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.SUCCESS),
            ]
        )
        aggregator.add_execution(execution3)

        # Verify new state
        assert len(aggregator) == 1
        summary3 = aggregator.get_overall_summary()
        assert summary3["total_executions"] == 1
        assert summary3["total_commands"] == 2
        assert summary3["total_successful"] == 2
        assert summary3["overall_success_rate"] == 100.0

    def test_result_aggregator_filtering_integration(self):
        """
        Scenario: Testing ResultAggregator filtering with complex scenarios

        Expected:
        - Should filter executions by status correctly
        - Should work with mixed execution statuses
        - Should maintain execution order
        """
        aggregator = ResultAggregator()

        # Create executions with different statuses
        executions = [
            ExecutionResult("exec1", ExecutionStatus.COMPLETED),
            ExecutionResult("exec2", ExecutionStatus.FAILED),
            ExecutionResult("exec3", ExecutionStatus.COMPLETED),
            ExecutionResult("exec4", ExecutionStatus.PARTIAL),
            ExecutionResult("exec5", ExecutionStatus.COMPLETED),
            ExecutionResult("exec6", ExecutionStatus.CANCELLED),
        ]

        for execution in executions:
            aggregator.add_execution(execution)

        # Test filtering by status
        completed_executions = aggregator.get_executions_by_status(
            ExecutionStatus.COMPLETED
        )
        assert len(completed_executions) == 3
        assert completed_executions[0].execution_id == "exec1"
        assert completed_executions[1].execution_id == "exec3"
        assert completed_executions[2].execution_id == "exec5"

        failed_executions = aggregator.get_executions_by_status(ExecutionStatus.FAILED)
        assert len(failed_executions) == 1
        assert failed_executions[0].execution_id == "exec2"

        partial_executions = aggregator.get_executions_by_status(
            ExecutionStatus.PARTIAL
        )
        assert len(partial_executions) == 1
        assert partial_executions[0].execution_id == "exec4"

        cancelled_executions = aggregator.get_executions_by_status(
            ExecutionStatus.CANCELLED
        )
        assert len(cancelled_executions) == 1
        assert cancelled_executions[0].execution_id == "exec6"

        # Verify overall summary includes all executions
        summary = aggregator.get_overall_summary()
        assert summary["total_executions"] == 6
