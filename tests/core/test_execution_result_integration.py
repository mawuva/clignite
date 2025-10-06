# mypy: ignore-errors

"""
Integration tests for ExecutionResult class - Integration tests only.
"""

from datetime import datetime
from unittest.mock import patch

from clignite.core.results.command_result import CommandResult
from clignite.core.results.execution_result import ExecutionResult
from clignite.core.types import CommandStatus, ExecutionStatus


class TestExecutionResultStatusUpdate:
    """Test cases for ExecutionResult status update integration."""

    def test_status_update_with_pending_results(self):
        """
        Scenario: Testing status update with all pending results

        Expected:
        - Should set status to PENDING when all results are pending
        - Should update status automatically when adding results
        - Should maintain consistency between results and status
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Add pending results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.PENDING),
                CommandResult("cmd2", CommandStatus.PENDING),
                CommandResult("cmd3", CommandStatus.PENDING),
            ]
        )

        assert result.status == ExecutionStatus.PENDING
        assert result.pending_count == 3
        assert result.total_count == 3

    def test_status_update_with_running_results(self):
        """
        Scenario: Testing status update with running results

        Expected:
        - Should set status to RUNNING when any result is running
        - Should prioritize running status over other statuses
        - Should update status automatically
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Add mixed results with running
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.RUNNING),
                CommandResult("cmd3", CommandStatus.PENDING),
            ]
        )

        assert result.status == ExecutionStatus.RUNNING
        assert result.running_count == 1
        assert result.success_count == 1
        assert result.pending_count == 1

    def test_status_update_with_all_successful(self):
        """
        Scenario: Testing status update with all successful results

        Expected:
        - Should set status to COMPLETED when all results are successful
        - Should update status automatically
        - Should maintain success metrics
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Add all successful results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
                CommandResult("cmd3", CommandStatus.SUCCESS),
            ]
        )

        assert result.status == ExecutionStatus.COMPLETED
        assert result.success_count == 3
        assert result.failure_count == 0
        assert result.success_rate == 100.0

    def test_status_update_with_mixed_results(self):
        """
        Scenario: Testing status update with mixed results

        Expected:
        - Should set status to PARTIAL when some results failed
        - Should calculate correct success rate
        - Should maintain all metrics
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Add mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.FAILED),
            ]
        )

        assert result.status == ExecutionStatus.PARTIAL
        assert result.success_count == 2
        assert result.failure_count == 2
        assert result.success_rate == 50.0

    def test_status_update_with_cancelled_results(self):
        """
        Scenario: Testing status update with cancelled results

        Expected:
        - Should set status to PARTIAL when there are both cancelled and failed results
        - Should prioritize failed status over cancelled status (current behavior)
        - Should maintain all metrics
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Add results with cancelled
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.CANCELLED),
                CommandResult("cmd3", CommandStatus.FAILED),
            ]
        )

        assert result.status == ExecutionStatus.PARTIAL
        assert result.success_count == 1
        assert result.failure_count == 1
        assert (
            result.get_results_by_status(CommandStatus.CANCELLED)[0].command_id
            == "cmd2"
        )


class TestExecutionResultFinishMethod:
    """Test cases for ExecutionResult finish method integration."""

    def test_finish_method_with_timing(self):
        """
        Scenario: Testing finish method with timing calculation

        Expected:
        - Should set end_time to current datetime
        - Should calculate total_duration correctly
        - Should update status based on results
        """
        start_time = datetime(2024, 1, 1, 12, 0, 0)
        end_time = datetime(2024, 1, 1, 12, 5, 0)  # 5 minutes later

        result = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.PENDING,
            start_time=start_time,
        )

        # Add some results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
            ]
        )

        with patch("clignite.core.results.execution_result.datetime") as mock_datetime:
            mock_datetime.now.return_value = end_time
            result.finish()

        assert result.end_time == end_time
        assert result.total_duration == 300.0  # 5 minutes in seconds
        assert result.status == ExecutionStatus.COMPLETED

    def test_finish_method_without_start_time(self):
        """
        Scenario: Testing finish method without start_time

        Expected:
        - Should set end_time to current datetime
        - Should handle missing start_time gracefully
        - Should not calculate duration
        """
        result = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.PENDING,
            start_time=None,
        )

        # Add some results
        result.add_results([CommandResult("cmd1", CommandStatus.SUCCESS)])

        with patch("clignite.core.results.execution_result.datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(2024, 1, 1, 12, 5, 0)
            result.finish()

        assert result.end_time == datetime(2024, 1, 1, 12, 5, 0)
        assert result.total_duration == 0.0  # No start_time, so no duration calculated

    def test_finish_method_status_update(self):
        """
        Scenario: Testing finish method with status update

        Expected:
        - Should update status based on current results
        - Should handle different result combinations
        - Should maintain consistency
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Add mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
            ]
        )

        result.finish()

        assert result.status == ExecutionStatus.PARTIAL
        assert result.is_partial is True
        assert result.success_rate == 50.0


class TestExecutionResultGetSummary:
    """Test cases for ExecutionResult get_summary method integration."""

    def test_get_summary_with_complete_data(self):
        """
        Scenario: Testing get_summary with complete data

        Expected:
        - Should return comprehensive summary
        - Should include all metrics
        - Should format timestamps correctly
        - Should update status based on results (COMPLETED -> PARTIAL due to failed command)
        """
        start_time = datetime(2024, 1, 1, 12, 0, 0)
        end_time = datetime(2024, 1, 1, 12, 5, 0)

        result = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.COMPLETED,
            start_time=start_time,
            end_time=end_time,
            total_duration=300.0,
        )

        # Add mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
                CommandResult("cmd3", CommandStatus.FAILED),
                CommandResult("cmd4", CommandStatus.PENDING),
            ]
        )

        summary = result.get_summary()

        assert summary["execution_id"] == "test-execution"
        assert summary["status"] == "partial"
        assert summary["total_commands"] == 4
        assert summary["successful"] == 2
        assert summary["failed"] == 1
        assert summary["pending"] == 1
        assert summary["running"] == 0
        assert summary["success_rate"] == 50.0
        assert summary["total_duration"] == 300.0
        assert summary["start_time"] == "2024-01-01T12:00:00"
        assert summary["end_time"] == "2024-01-01T12:05:00"

    def test_get_summary_with_minimal_data(self):
        """
        Scenario: Testing get_summary with minimal data

        Expected:
        - Should return summary with default values
        - Should handle missing timestamps
        - Should work with empty results
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        summary = result.get_summary()

        assert summary["execution_id"] == "test-execution"
        assert summary["status"] == "pending"
        assert summary["total_commands"] == 0
        assert summary["successful"] == 0
        assert summary["failed"] == 0
        assert summary["pending"] == 0
        assert summary["running"] == 0
        assert summary["success_rate"] == 0.0
        assert summary["total_duration"] == 0.0
        assert summary["start_time"] is not None  # Should be set by default
        assert summary["end_time"] is None

    def test_get_summary_with_running_execution(self):
        """
        Scenario: Testing get_summary with running execution

        Expected:
        - Should return summary for running execution
        - Should include running commands count
        - Should handle partial completion
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.RUNNING
        )

        # Add mixed results including running
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.RUNNING),
                CommandResult("cmd3", CommandStatus.PENDING),
            ]
        )

        summary = result.get_summary()

        assert summary["status"] == "running"
        assert summary["total_commands"] == 3
        assert summary["successful"] == 1
        assert summary["failed"] == 0
        assert summary["pending"] == 1
        assert summary["running"] == 1
        assert abs(summary["success_rate"] - 33.333333333333336) < 1e-13  # 1/3 * 100


class TestExecutionResultComplexScenarios:
    """Test cases for ExecutionResult complex integration scenarios."""

    def test_execution_result_workflow_simulation(self):
        """
        Scenario: Simulating a complete execution workflow

        Expected:
        - Should handle workflow progression correctly
        - Should update status at each step
        - Should maintain consistent state
        """
        result = ExecutionResult(
            execution_id="workflow-execution", status=ExecutionStatus.PENDING
        )

        # Step 1: Add pending commands
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.PENDING),
                CommandResult("cmd2", CommandStatus.PENDING),
            ]
        )
        assert result.status == ExecutionStatus.PENDING
        assert result.pending_count == 2

        # Step 2: Start execution
        result.results[0].status = CommandStatus.RUNNING
        result._update_status()
        assert result.status == ExecutionStatus.RUNNING
        assert result.running_count == 1

        # Step 3: Complete first command
        result.results[0].status = CommandStatus.SUCCESS
        result._update_status()
        assert result.status == ExecutionStatus.RUNNING
        assert result.success_count == 1

        # Step 4: Start second command
        result.results[1].status = CommandStatus.RUNNING
        result._update_status()
        assert result.status == ExecutionStatus.RUNNING

        # Step 5: Complete second command
        result.results[1].status = CommandStatus.SUCCESS
        result._update_status()
        assert result.status == ExecutionStatus.COMPLETED
        assert result.success_count == 2
        assert result.success_rate == 100.0

    def test_execution_result_with_metadata_integration(self):
        """
        Scenario: Testing ExecutionResult with metadata integration

        Expected:
        - Should handle metadata correctly
        - Should preserve metadata through operations
        - Should work with complex metadata structures
        """
        complex_metadata = {
            "workflow_id": "wf-123",
            "user_id": "user-456",
            "config": {"timeout": 300, "retries": 3},
            "tags": ["production", "critical"],
        }

        result = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.PENDING,
            metadata=complex_metadata,
        )

        # Add results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
            ]
        )

        # Finish execution
        result.finish()

        # Verify metadata is preserved
        assert result.metadata == complex_metadata
        assert result.metadata["workflow_id"] == "wf-123"
        assert result.metadata["config"]["timeout"] == 300
        assert "production" in result.metadata["tags"]

        # Verify summary includes metadata context
        summary = result.get_summary()
        assert summary["execution_id"] == "test-execution"
        assert result.metadata["workflow_id"] == "wf-123"
