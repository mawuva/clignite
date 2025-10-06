# mypy: ignore-errors

"""
Unit tests for ResultAggregator class - Unit tests only.
"""

from clignite.core.results.command_result import CommandResult
from clignite.core.results.execution_result import ExecutionResult
from clignite.core.results.result_aggregator import ResultAggregator
from clignite.core.types import CommandStatus, ExecutionStatus


class TestResultAggregatorInitialization:
    """Test cases for ResultAggregator initialization."""

    def test_result_aggregator_initialization(self):
        """
        Scenario: Creating ResultAggregator instance

        Expected:
        - Should initialize with empty executions list
        - Should be ready to accept execution results
        - Should have correct initial state
        """
        aggregator = ResultAggregator()

        assert aggregator.executions == []
        assert len(aggregator) == 0
        assert list(aggregator) == []

    def test_result_aggregator_initialization_multiple_instances(self):
        """
        Scenario: Creating multiple ResultAggregator instances

        Expected:
        - Should create independent instances
        - Should not share state between instances
        - Should work independently
        """
        aggregator1 = ResultAggregator()
        aggregator2 = ResultAggregator()

        assert aggregator1 is not aggregator2
        assert aggregator1.executions is not aggregator2.executions
        assert len(aggregator1) == 0
        assert len(aggregator2) == 0


class TestResultAggregatorAddMethods:
    """Test cases for ResultAggregator add methods."""

    def test_add_execution_single(self):
        """
        Scenario: Adding a single ExecutionResult

        Expected:
        - Should add the execution to the list
        - Should increase length by 1
        - Should maintain execution order
        """
        aggregator = ResultAggregator()
        execution = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.COMPLETED
        )

        aggregator.add_execution(execution)

        assert len(aggregator) == 1
        assert aggregator.executions[0] == execution
        assert list(aggregator)[0] == execution

    def test_add_execution_multiple(self):
        """
        Scenario: Adding multiple ExecutionResults

        Expected:
        - Should add each execution to the list
        - Should maintain execution order
        - Should increase length by number of executions
        """
        aggregator = ResultAggregator()
        execution1 = ExecutionResult("exec1", ExecutionStatus.COMPLETED)
        execution2 = ExecutionResult("exec2", ExecutionStatus.FAILED)
        execution3 = ExecutionResult("exec3", ExecutionStatus.PARTIAL)

        aggregator.add_execution(execution1)
        aggregator.add_execution(execution2)
        aggregator.add_execution(execution3)

        assert len(aggregator) == 3
        assert aggregator.executions[0] == execution1
        assert aggregator.executions[1] == execution2
        assert aggregator.executions[2] == execution3

    def test_add_execution_with_commands(self):
        """
        Scenario: Adding ExecutionResult with CommandResults

        Expected:
        - Should add execution with all its commands
        - Should preserve command relationships
        - Should maintain execution structure
        """
        aggregator = ResultAggregator()
        execution = ExecutionResult(
            execution_id="test-execution", status=ExecutionStatus.COMPLETED
        )

        # Add commands to execution
        execution.add_results(
            [
                CommandResult("cmd1", CommandStatus.SUCCESS),
                CommandResult("cmd2", CommandStatus.SUCCESS),
                CommandResult("cmd3", CommandStatus.FAILED),
            ]
        )

        aggregator.add_execution(execution)

        assert len(aggregator) == 1
        assert aggregator.executions[0].total_count == 3
        assert aggregator.executions[0].success_count == 2
        assert aggregator.executions[0].failure_count == 1


class TestResultAggregatorClearMethod:
    """Test cases for ResultAggregator clear method."""

    def test_clear_empty_aggregator(self):
        """
        Scenario: Clearing empty aggregator

        Expected:
        - Should not raise any errors
        - Should maintain empty state
        - Should be idempotent
        """
        aggregator = ResultAggregator()

        aggregator.clear()

        assert len(aggregator) == 0
        assert aggregator.executions == []

    def test_clear_aggregator_with_executions(self):
        """
        Scenario: Clearing aggregator with executions

        Expected:
        - Should remove all executions
        - Should reset length to 0
        - Should maintain aggregator state
        """
        aggregator = ResultAggregator()
        execution1 = ExecutionResult("exec1", ExecutionStatus.COMPLETED)
        execution2 = ExecutionResult("exec2", ExecutionStatus.FAILED)

        aggregator.add_execution(execution1)
        aggregator.add_execution(execution2)

        assert len(aggregator) == 2

        aggregator.clear()

        assert len(aggregator) == 0
        assert aggregator.executions == []

    def test_clear_and_reuse_aggregator(self):
        """
        Scenario: Clearing aggregator and reusing it

        Expected:
        - Should allow adding new executions after clear
        - Should work normally after clear
        - Should not retain previous state
        """
        aggregator = ResultAggregator()

        # Add some executions
        aggregator.add_execution(ExecutionResult("exec1", ExecutionStatus.COMPLETED))
        aggregator.add_execution(ExecutionResult("exec2", ExecutionStatus.FAILED))

        # Clear
        aggregator.clear()

        # Add new executions
        new_execution = ExecutionResult("exec3", ExecutionStatus.PARTIAL)
        aggregator.add_execution(new_execution)

        assert len(aggregator) == 1
        assert aggregator.executions[0] == new_execution


class TestResultAggregatorLengthAndIteration:
    """Test cases for ResultAggregator length and iteration."""

    def test_length_property(self):
        """
        Scenario: Testing length property

        Expected:
        - Should return correct number of executions
        - Should be consistent with executions list length
        - Should update when executions are added
        """
        aggregator = ResultAggregator()

        assert len(aggregator) == 0

        # Add executions
        aggregator.add_execution(ExecutionResult("exec1", ExecutionStatus.COMPLETED))
        assert len(aggregator) == 1

        aggregator.add_execution(ExecutionResult("exec2", ExecutionStatus.FAILED))
        assert len(aggregator) == 2

        aggregator.add_execution(ExecutionResult("exec3", ExecutionStatus.PARTIAL))
        assert len(aggregator) == 3

    def test_iteration_protocol(self):
        """
        Scenario: Testing iteration protocol

        Expected:
        - Should be iterable
        - Should yield all executions in order
        - Should work with for loops
        """
        aggregator = ResultAggregator()
        execution1 = ExecutionResult("exec1", ExecutionStatus.COMPLETED)
        execution2 = ExecutionResult("exec2", ExecutionStatus.FAILED)
        execution3 = ExecutionResult("exec3", ExecutionStatus.PARTIAL)

        aggregator.add_execution(execution1)
        aggregator.add_execution(execution2)
        aggregator.add_execution(execution3)

        # Test iteration
        executions = list(aggregator)
        assert len(executions) == 3
        assert executions[0] == execution1
        assert executions[1] == execution2
        assert executions[2] == execution3

        # Test for loop
        execution_ids = []
        for execution in aggregator:
            execution_ids.append(execution.execution_id)

        assert execution_ids == ["exec1", "exec2", "exec3"]

    def test_iteration_with_empty_aggregator(self):
        """
        Scenario: Testing iteration with empty aggregator

        Expected:
        - Should not yield any executions
        - Should work with for loops
        - Should not raise errors
        """
        aggregator = ResultAggregator()

        executions = list(aggregator)
        assert executions == []

        # Test for loop
        execution_ids = []
        for execution in aggregator:
            execution_ids.append(execution.execution_id)

        assert execution_ids == []


class TestResultAggregatorGetExecutionsByStatus:
    """Test cases for ResultAggregator get_executions_by_status method."""

    def test_get_executions_by_status_empty_aggregator(self):
        """
        Scenario: Testing get_executions_by_status with empty aggregator

        Expected:
        - Should return empty list for any status
        - Should not raise errors
        - Should work with all status types
        """
        aggregator = ResultAggregator()

        for status in ExecutionStatus:
            results = aggregator.get_executions_by_status(status)
            assert results == []

    def test_get_executions_by_status_single_status(self):
        """
        Scenario: Testing get_executions_by_status with single status

        Expected:
        - Should return only executions with specified status
        - Should maintain execution order
        - Should work with all status types
        """
        aggregator = ResultAggregator()

        # Add executions with different statuses
        aggregator.add_execution(ExecutionResult("exec1", ExecutionStatus.COMPLETED))
        aggregator.add_execution(ExecutionResult("exec2", ExecutionStatus.FAILED))
        aggregator.add_execution(ExecutionResult("exec3", ExecutionStatus.COMPLETED))
        aggregator.add_execution(ExecutionResult("exec4", ExecutionStatus.PARTIAL))

        # Test filtering by status
        completed_executions = aggregator.get_executions_by_status(
            ExecutionStatus.COMPLETED
        )
        assert len(completed_executions) == 2
        assert completed_executions[0].execution_id == "exec1"
        assert completed_executions[1].execution_id == "exec3"

        failed_executions = aggregator.get_executions_by_status(ExecutionStatus.FAILED)
        assert len(failed_executions) == 1
        assert failed_executions[0].execution_id == "exec2"

        partial_executions = aggregator.get_executions_by_status(
            ExecutionStatus.PARTIAL
        )
        assert len(partial_executions) == 1
        assert partial_executions[0].execution_id == "exec4"

    def test_get_executions_by_status_all_statuses(self):
        """
        Scenario: Testing get_executions_by_status with all status types

        Expected:
        - Should work with all ExecutionStatus enum values
        - Should return correct results for each status
        - Should handle edge cases
        """
        aggregator = ResultAggregator()

        # Add executions with all possible statuses
        statuses = [
            ExecutionStatus.PENDING,
            ExecutionStatus.RUNNING,
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
            ExecutionStatus.PARTIAL,
        ]

        for i, status in enumerate(statuses):
            aggregator.add_execution(ExecutionResult(f"exec{i}", status))

        # Test each status
        for i, status in enumerate(statuses):
            results = aggregator.get_executions_by_status(status)
            assert len(results) == 1
            assert results[0].execution_id == f"exec{i}"
            assert results[0].status == status

    def test_get_executions_by_status_mixed_results(self):
        """
        Scenario: Testing get_executions_by_status with mixed results

        Expected:
        - Should filter correctly with mixed statuses
        - Should maintain execution order
        - Should handle multiple executions with same status
        """
        aggregator = ResultAggregator()

        # Add mixed executions
        aggregator.add_execution(ExecutionResult("exec1", ExecutionStatus.COMPLETED))
        aggregator.add_execution(ExecutionResult("exec2", ExecutionStatus.FAILED))
        aggregator.add_execution(ExecutionResult("exec3", ExecutionStatus.COMPLETED))
        aggregator.add_execution(ExecutionResult("exec4", ExecutionStatus.FAILED))
        aggregator.add_execution(ExecutionResult("exec5", ExecutionStatus.COMPLETED))

        # Test filtering
        completed_executions = aggregator.get_executions_by_status(
            ExecutionStatus.COMPLETED
        )
        assert len(completed_executions) == 3
        assert completed_executions[0].execution_id == "exec1"
        assert completed_executions[1].execution_id == "exec3"
        assert completed_executions[2].execution_id == "exec5"

        failed_executions = aggregator.get_executions_by_status(ExecutionStatus.FAILED)
        assert len(failed_executions) == 2
        assert failed_executions[0].execution_id == "exec2"
        assert failed_executions[1].execution_id == "exec4"
