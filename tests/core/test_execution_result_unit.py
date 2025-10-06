# mypy: ignore-errors

"""
Unit tests for ExecutionResult class - Unit tests only.
"""

from datetime import datetime

from clignite.core.results.command_result import CommandResult
from clignite.core.results.execution_result import ExecutionResult
from clignite.core.types import CommandStatus, ExecutionStatus


class TestExecutionResultInitialization:
    """Test cases for ExecutionResult initialization."""

    def test_execution_result_initialization_with_required_params(self):
        """
        Scenario: Creating ExecutionResult with required parameters

        Expected:
        - Should set execution_id and status
        - Should use default values for optional parameters
        - Should initialize results list and metadata
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        assert result.execution_id == "test-execution"
        assert result.status == ExecutionStatus.PENDING
        assert result.results == []
        assert result.total_duration == 0.0
        assert result.metadata == {}
        assert isinstance(result.start_time, datetime)
        assert result.end_time is None

    def test_execution_result_initialization_with_all_params(self):
        """
        Scenario: Creating ExecutionResult with all parameters

        Expected:
        - Should set all provided values
        - Should not override provided values
        - Should preserve all custom values
        """
        custom_results = [
            CommandResult("cmd1", CommandStatus.SUCCESS),
            CommandResult("cmd2", CommandStatus.FAILED),
        ]
        custom_metadata = {"key1": "value1", "key2": 42}
        custom_start_time = datetime(2024, 1, 1, 12, 0, 0)
        custom_end_time = datetime(2024, 1, 1, 12, 5, 0)

        result = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.COMPLETED,
            results=custom_results,
            start_time=custom_start_time,
            end_time=custom_end_time,
            total_duration=300.0,
            metadata=custom_metadata,
        )

        assert result.execution_id == "test-execution"
        assert result.status == ExecutionStatus.COMPLETED
        assert result.results == custom_results
        assert result.start_time == custom_start_time
        assert result.end_time == custom_end_time
        assert result.total_duration == 300.0
        assert result.metadata == custom_metadata

    def test_execution_result_initialization_with_different_statuses(self):
        """
        Scenario: Creating ExecutionResult with different ExecutionStatus values

        Expected:
        - Should preserve the correct ExecutionStatus
        - Should work with all enum values
        """
        statuses = [
            ExecutionStatus.PENDING,
            ExecutionStatus.RUNNING,
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
            ExecutionStatus.PARTIAL,
        ]

        for status in statuses:
            result = ExecutionResult(execution_id="test-execution", status=status)
            assert result.status == status

    def test_execution_result_initialization_with_end_time(self):
        """
        Scenario: Creating ExecutionResult with end_time

        Expected:
        - Should calculate total_duration in __post_init__
        - Should preserve provided end_time
        - Should work with different time ranges
        """
        start_time = datetime(2024, 1, 1, 12, 0, 0)
        end_time = datetime(2024, 1, 1, 12, 5, 0)  # 5 minutes later

        result = ExecutionResult(
            execution_id="test-execution",
            status=ExecutionStatus.COMPLETED,
            start_time=start_time,
            end_time=end_time,
        )

        assert result.start_time == start_time
        assert result.end_time == end_time
        assert result.total_duration == 300.0  # 5 minutes in seconds


class TestExecutionResultAddMethods:
    """Test cases for ExecutionResult add methods."""

    def test_add_result_single(self):
        """
        Scenario: Adding a single CommandResult

        Expected:
        - Should add the result to the list
        - Should update status based on the result
        - Should maintain result order
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        command_result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS
        )

        result.add_result(command_result)

        assert len(result.results) == 1
        assert result.results[0] == command_result
        assert result.status == ExecutionStatus.COMPLETED

    def test_add_result_multiple(self):
        """
        Scenario: Adding multiple CommandResults one by one

        Expected:
        - Should add each result to the list
        - Should update status based on all results
        - Should maintain result order
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        command_result1 = CommandResult("cmd1", CommandStatus.SUCCESS)
        command_result2 = CommandResult("cmd2", CommandStatus.SUCCESS)
        command_result3 = CommandResult("cmd3", CommandStatus.FAILED)

        result.add_result(command_result1)
        result.add_result(command_result2)
        result.add_result(command_result3)

        assert len(result.results) == 3
        assert result.results[0] == command_result1
        assert result.results[1] == command_result2
        assert result.results[2] == command_result3
        assert result.status == ExecutionStatus.PARTIAL

    def test_add_results_list(self):
        """
        Scenario: Adding multiple CommandResults at once

        Expected:
        - Should add all results to the list
        - Should update status based on all results
        - Should maintain result order
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        command_results = [
            CommandResult("cmd1", CommandStatus.SUCCESS),
            CommandResult("cmd2", CommandStatus.SUCCESS),
            CommandResult("cmd3", CommandStatus.FAILED),
        ]

        result.add_results(command_results)

        assert len(result.results) == 3
        assert result.results == command_results
        assert result.status == ExecutionStatus.PARTIAL

    def test_add_results_empty_list(self):
        """
        Scenario: Adding empty list of CommandResults

        Expected:
        - Should not change the results list
        - Should not change the status
        - Should handle gracefully
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        result.add_results([])

        assert len(result.results) == 0
        assert result.status == ExecutionStatus.PENDING


class TestExecutionResultCountProperties:
    """Test cases for ExecutionResult count properties."""

    def test_success_count_property(self):
        """
        Scenario: Testing success_count property

        Expected:
        - Should return correct count of successful commands
        - Should handle empty results
        - Should handle mixed statuses
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.success_count == 0

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.PENDING),
            ]
        )

        assert result.success_count == 2

    def test_failure_count_property(self):
        """
        Scenario: Testing failure_count property

        Expected:
        - Should return correct count of failed commands
        - Should handle empty results
        - Should handle mixed statuses
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.failure_count == 0

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.FAILED),
                CommandResult("cmd4", CommandStatus.PENDING),
            ]
        )

        assert result.failure_count == 2

    def test_pending_count_property(self):
        """
        Scenario: Testing pending_count property

        Expected:
        - Should return correct count of pending commands
        - Should handle empty results
        - Should handle mixed statuses
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.pending_count == 0

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.PENDING),
                CommandResult("cmd2", CommandStatus.RUNNING),
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.PENDING),
            ]
        )

        assert result.pending_count == 2

    def test_running_count_property(self):
        """
        Scenario: Testing running_count property

        Expected:
        - Should return correct count of running commands
        - Should handle empty results
        - Should handle mixed statuses
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.running_count == 0

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.RUNNING),
                CommandResult("cmd2", CommandStatus.RUNNING),
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.PENDING),
            ]
        )

        assert result.running_count == 2

    def test_total_count_property(self):
        """
        Scenario: Testing total_count property

        Expected:
        - Should return total number of results
        - Should handle empty results
        - Should be consistent with results list length
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.total_count == 0
        assert result.total_count == len(result.results)

        # Add some results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.PENDING),
            ]
        )

        assert result.total_count == 3
        assert result.total_count == len(result.results)


class TestExecutionResultSuccessRate:
    """Test cases for ExecutionResult success rate calculation."""

    def test_success_rate_empty_results(self):
        """
        Scenario: Testing success_rate with empty results

        Expected:
        - Should return 0.0 for empty results
        - Should handle division by zero gracefully
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        assert result.success_rate == 0.0

    def test_success_rate_all_successful(self):
        """
        Scenario: Testing success_rate with all successful commands

        Expected:
        - Should return 100.0 for all successful
        - Should handle perfect success rate
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
                CommandResult("cmd3", CommandStatus.SUCCESS),
            ]
        )

        assert result.success_rate == 100.0

    def test_success_rate_mixed_results(self):
        """
        Scenario: Testing success_rate with mixed results

        Expected:
        - Should calculate correct percentage
        - Should handle partial success
        - Should be accurate to decimal places
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
                CommandResult("cmd3", CommandStatus.FAILED),
                CommandResult("cmd4", CommandStatus.FAILED),
            ]
        )

        assert result.success_rate == 50.0

    def test_success_rate_partial_success(self):
        """
        Scenario: Testing success_rate with partial success

        Expected:
        - Should calculate correct percentage
        - Should handle various success ratios
        - Should be accurate for different counts
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.FAILED),
                CommandResult("cmd4", CommandStatus.FAILED),
                CommandResult("cmd5", CommandStatus.FAILED),
            ]
        )

        assert result.success_rate == 20.0


class TestExecutionResultStatusProperties:
    """Test cases for ExecutionResult status properties."""

    def test_is_success_property(self):
        """
        Scenario: Testing is_success property

        Expected:
        - Should return True for COMPLETED status
        - Should return False for all other statuses
        """
        completed_result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.COMPLETED
        )
        assert completed_result.is_success is True

        non_success_statuses = [
            ExecutionStatus.PENDING,
            ExecutionStatus.RUNNING,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
            ExecutionStatus.PARTIAL,
        ]

        for status in non_success_statuses:
            result = ExecutionResult(execution_id="test-execution", status=status)
            assert result.is_success is False

    def test_is_failed_property(self):
        """
        Scenario: Testing is_failed property

        Expected:
        - Should return True for FAILED status
        - Should return False for all other statuses
        """
        failed_result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.FAILED
        )
        assert failed_result.is_failed is True

        non_failed_statuses = [
            ExecutionStatus.PENDING,
            ExecutionStatus.RUNNING,
            ExecutionStatus.COMPLETED,
            ExecutionStatus.CANCELLED,
            ExecutionStatus.PARTIAL,
        ]

        for status in non_failed_statuses:
            result = ExecutionResult(execution_id="test-execution", status=status)
            assert result.is_failed is False

    def test_is_partial_property(self):
        """
        Scenario: Testing is_partial property

        Expected:
        - Should return True for PARTIAL status
        - Should return False for all other statuses
        """
        partial_result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PARTIAL
        )
        assert partial_result.is_partial is True

        non_partial_statuses = [
            ExecutionStatus.PENDING,
            ExecutionStatus.RUNNING,
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
        ]

        for status in non_partial_statuses:
            result = ExecutionResult(execution_id="test-execution", status=status)
            assert result.is_partial is False


class TestExecutionResultFilterMethods:
    """Test cases for ExecutionResult filter methods."""

    def test_get_failed_results(self):
        """
        Scenario: Testing get_failed_results method

        Expected:
        - Should return only failed results
        - Should handle empty results
        - Should maintain result order
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.get_failed_results() == []

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.FAILED),
            ]
        )

        failed_results = result.get_failed_results()
        assert len(failed_results) == 2
        assert failed_results[0].command_id == "cmd2"
        assert failed_results[1].command_id == "cmd4"

    def test_get_successful_results(self):
        """
        Scenario: Testing get_successful_results method

        Expected:
        - Should return only successful results
        - Should handle empty results
        - Should maintain result order
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.get_successful_results() == []

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.SUCCESS),
                CommandResult("cmd4", CommandStatus.FAILED),
            ]
        )

        successful_results = result.get_successful_results()
        assert len(successful_results) == 2
        assert successful_results[0].command_id == "cmd1"
        assert successful_results[1].command_id == "cmd3"

    def test_get_results_by_status(self):
        """
        Scenario: Testing get_results_by_status method

        Expected:
        - Should return only results with specified status
        - Should handle empty results
        - Should work with all status types
        """
        result = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.PENDING
        )

        # Empty results
        assert result.get_results_by_status(CommandStatus.SUCCESS) == []

        # Mixed results
        result.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.FAILED),
                CommandResult("cmd3", CommandStatus.PENDING),
                CommandResult("cmd4", CommandStatus.SUCCESS),
            ]
        )

        # Test different statuses
        success_results = result.get_results_by_status(CommandStatus.SUCCESS)
        assert len(success_results) == 2
        assert success_results[0].command_id == "cmd1"
        assert success_results[1].command_id == "cmd4"

        failed_results = result.get_results_by_status(CommandStatus.FAILED)
        assert len(failed_results) == 1
        assert failed_results[0].command_id == "cmd2"

        pending_results = result.get_results_by_status(CommandStatus.PENDING)
        assert len(pending_results) == 1
        assert pending_results[0].command_id == "cmd3"
