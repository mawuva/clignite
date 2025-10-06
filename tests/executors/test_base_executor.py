# mypy: ignore-errors

"""
Unit tests for base_executor module - Unit tests only.
"""

import tempfile
from datetime import datetime

from clignite.core import CommandResult, CommandStatus, CommandType, ExecutionContext
from clignite.executors.base_executor import BaseExecutor


class ConcreteExecutor(BaseExecutor):
    """Concrete implementation of BaseExecutor for testing purposes."""

    def __init__(self, command_type: CommandType = CommandType.INTERNAL):
        super().__init__(command_type)
        self._can_undo = True
        self._estimated_duration = 1.0

    def execute(
        self,
        command_id: str,
        display_name: str,
        context: ExecutionContext,
        **kwargs: any,
    ) -> CommandResult:
        """Execute the test command."""
        return CommandResult(
            command_id=command_id,
            status=CommandStatus.SUCCESS,
            output="Test output",
            execution_time=0.5,
        )

    def can_undo(self, **kwargs: any) -> bool:
        """Check if this command can be undone."""
        return self._can_undo

    def undo(
        self,
        command_id: str,
        display_name: str,
        context: ExecutionContext,
        **kwargs: any,
    ) -> CommandResult:
        """Undo the test command."""
        return CommandResult(
            command_id=command_id,
            status=CommandStatus.SUCCESS,
            output="Undo output",
            execution_time=0.2,
        )

    def set_can_undo(self, can_undo: bool) -> None:
        """Set whether this command can be undone."""
        self._can_undo = can_undo

    def set_estimated_duration(self, duration: float) -> None:
        """Set estimated duration."""
        self._estimated_duration = duration


class TestBaseExecutorInitialization:
    """Test cases for BaseExecutor initialization."""

    def test_executor_initialization_with_command_type(self):
        """
        Scenario: Creating an executor with a specific command type

        Expected:
        - Should set the command_type attribute
        - Should initialize properly
        """
        executor = ConcreteExecutor(CommandType.SUBPROCESS)

        assert executor.command_type == CommandType.SUBPROCESS

    def test_executor_initialization_with_different_types(self):
        """
        Scenario: Creating executors with different command types

        Expected:
        - Should preserve the correct CommandType for each executor
        - Should work with all enum values
        """
        subprocess_executor = ConcreteExecutor(CommandType.SUBPROCESS)
        internal_executor = ConcreteExecutor(CommandType.INTERNAL)
        custom_executor = ConcreteExecutor(CommandType.CUSTOM)

        assert subprocess_executor.command_type == CommandType.SUBPROCESS
        assert internal_executor.command_type == CommandType.INTERNAL
        assert custom_executor.command_type == CommandType.CUSTOM


class TestBaseExecutorValidation:
    """Test cases for BaseExecutor validation methods."""

    def test_validate_default_behavior(self):
        """
        Scenario: Testing default validate method

        Expected:
        - Should return True by default
        - Should accept any ExecutionContext and kwargs
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = ConcreteExecutor()

            result = executor.validate(context)
            assert result is True

    def test_validate_with_different_contexts(self):
        """
        Scenario: Testing validate with different ExecutionContext configurations

        Expected:
        - Should return True regardless of context configuration
        - Should work with various context settings
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            contexts = [
                ExecutionContext(working_directory=temp_dir),
                ExecutionContext(working_directory=temp_dir, verbose=True),
                ExecutionContext(working_directory=temp_dir, dry_run=True),
                ExecutionContext(working_directory=temp_dir, timeout=30.0),
            ]

            executor = ConcreteExecutor()

            for context in contexts:
                result = executor.validate(context, test_param="value")
                assert result is True

    def test_validate_with_kwargs(self):
        """
        Scenario: Testing validate with various keyword arguments

        Expected:
        - Should return True regardless of kwargs
        - Should accept any keyword arguments
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = ConcreteExecutor()

            # Test with different kwargs
            test_kwargs = [
                {},
                {"param1": "value1"},
                {"param1": "value1", "param2": 42},
                {"complex_param": {"nested": "value"}},
            ]

            for kwargs in test_kwargs:
                result = executor.validate(context, **kwargs)
                assert result is True


class TestBaseExecutorDuration:
    """Test cases for BaseExecutor duration methods."""

    def test_get_estimated_duration_default(self):
        """
        Scenario: Testing default get_estimated_duration method

        Expected:
        - Should return 0.0 by default
        - Should be a float value
        """
        executor = ConcreteExecutor()

        duration = executor.get_estimated_duration()
        assert duration == 0.0
        assert isinstance(duration, float)

    def test_get_estimated_duration_with_kwargs(self):
        """
        Scenario: Testing get_estimated_duration with various keyword arguments

        Expected:
        - Should return 0.0 regardless of kwargs
        - Should accept any keyword arguments
        """
        executor = ConcreteExecutor()

        # Test with different kwargs
        test_kwargs = [
            {},
            {"param1": "value1"},
            {"param1": "value1", "param2": 42},
            {"complex_param": {"nested": "value"}},
        ]

        for kwargs in test_kwargs:
            duration = executor.get_estimated_duration(**kwargs)
            assert duration == 0.0
            assert isinstance(duration, float)


class TestBaseExecutorCreateCommandResult:
    """Test cases for BaseExecutor _create_command_result method."""

    def test_create_command_result_success(self):
        """
        Scenario: Creating a successful command result

        Expected:
        - Should create CommandResult with SUCCESS status
        - Should include all provided parameters
        - Should have correct types
        """
        executor = ConcreteExecutor()
        timestamp = datetime.now()

        result = executor._create_command_result(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            output="Test output",
            error="",
            return_code=0,
            execution_time=1.5,
            metadata={"test": "value"},
            timestamp=timestamp,
        )

        assert isinstance(result, CommandResult)
        assert result.command_id == "test-command"
        assert result.status == CommandStatus.SUCCESS
        assert result.output == "Test output"
        assert result.error == ""
        assert result.return_code == 0
        assert result.execution_time == 1.5
        assert result.metadata == {"test": "value"}
        assert result.timestamp == timestamp

    def test_create_command_result_failure(self):
        """
        Scenario: Creating a failed command result

        Expected:
        - Should create CommandResult with FAILED status
        - Should include error information
        - Should have correct types
        """
        executor = ConcreteExecutor()
        timestamp = datetime.now()

        result = executor._create_command_result(
            command_id="test-command",
            status=CommandStatus.FAILED,
            output="",
            error="Test error",
            return_code=1,
            execution_time=0.5,
            metadata={"error_type": "test_error"},
            timestamp=timestamp,
        )

        assert isinstance(result, CommandResult)
        assert result.command_id == "test-command"
        assert result.status == CommandStatus.FAILED
        assert result.output == ""
        assert result.error == "Test error"
        assert result.return_code == 1
        assert result.execution_time == 0.5
        assert result.metadata == {"error_type": "test_error"}
        assert result.timestamp == timestamp

    def test_create_command_result_with_different_parameters(self):
        """
        Scenario: Creating command results with various parameter combinations

        Expected:
        - Should handle different status values
        - Should handle different data types
        - Should preserve all parameters correctly
        """
        executor = ConcreteExecutor()
        timestamp = datetime.now()

        # Test with different status values
        statuses = [CommandStatus.SUCCESS, CommandStatus.FAILED]
        for status in statuses:
            result = executor._create_command_result(
                command_id="test-command",
                status=status,
                output="Test output",
                error="Test error",
                return_code=0,
                execution_time=1.0,
                metadata={"status": status.value},
                timestamp=timestamp,
            )

            assert result.status == status
            assert result.metadata["status"] == status.value

    def test_create_command_result_with_complex_metadata(self):
        """
        Scenario: Creating command result with complex metadata

        Expected:
        - Should handle complex metadata structures
        - Should preserve nested data
        - Should handle various data types
        """
        executor = ConcreteExecutor()
        timestamp = datetime.now()

        complex_metadata = {
            "simple": "value",
            "number": 42,
            "boolean": True,
            "list": [1, 2, 3],
            "nested": {"key": "value", "number": 123},
        }

        result = executor._create_command_result(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            output="Test output",
            error="",
            return_code=0,
            execution_time=1.0,
            metadata=complex_metadata,
            timestamp=timestamp,
        )

        assert result.metadata == complex_metadata
        assert result.metadata["nested"]["key"] == "value"
        assert result.metadata["nested"]["number"] == 123


class TestBaseExecutorAbstractMethods:
    """Test cases for BaseExecutor abstract methods via concrete implementation."""

    def test_execute_method(self):
        """
        Scenario: Testing execute method implementation

        Expected:
        - Should return CommandResult
        - Should execute successfully
        - Should include proper command_id
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = ConcreteExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
            )

            assert isinstance(result, CommandResult)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS
            assert result.output == "Test output"

    def test_can_undo_method(self):
        """
        Scenario: Testing can_undo method implementation

        Expected:
        - Should return boolean value
        - Should be configurable
        - Should work with different settings
        """
        executor = ConcreteExecutor()

        # Test default behavior
        assert executor.can_undo() is True

        # Test with can_undo disabled
        executor.set_can_undo(False)
        assert executor.can_undo() is False

        # Test with can_undo enabled
        executor.set_can_undo(True)
        assert executor.can_undo() is True

    def test_undo_method(self):
        """
        Scenario: Testing undo method implementation

        Expected:
        - Should return CommandResult
        - Should execute successfully
        - Should include proper command_id
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = ConcreteExecutor()

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
            )

            assert isinstance(result, CommandResult)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS
            assert result.output == "Undo output"
