# mypy: ignore-errors

"""
Unit tests for internal_executor module - Unit tests only.
"""

import tempfile

from clignite.core import CommandResult, CommandStatus, CommandType, ExecutionContext
from clignite.executors.internal_executor import InternalExecutor


class TestInternalExecutorInitialization:
    """Test cases for InternalExecutor initialization."""

    def test_internal_executor_initialization(self):
        """
        Scenario: Creating an InternalExecutor

        Expected:
        - Should initialize with CommandType.INTERNAL
        - Should be properly configured
        """
        executor = InternalExecutor()

        assert executor.command_type == CommandType.INTERNAL


class TestInternalExecutorExecute:
    """Test cases for InternalExecutor execute method."""

    def test_execute_with_simple_function(self):
        """
        Scenario: Executing a simple function

        Expected:
        - Should return CommandResult with SUCCESS status
        - Should include function output
        - Should have correct metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def test_function():
                return "Hello, World!"

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                function=test_function,
            )

            assert isinstance(result, CommandResult)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS
            assert "Hello, World!" in result.output
            assert result.metadata["function_name"] == "test_function"

    def test_execute_with_function_that_returns_tuple(self):
        """
        Scenario: Executing a function that returns (success, message) tuple

        Expected:
        - Should process tuple result correctly
        - Should set appropriate status based on success value
        - Should include message in output or error
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def success_function():
                return True, "Operation completed successfully"

            def failure_function():
                return False, "Operation failed"

            # Test success case
            result = executor.execute(
                command_id="success-command",
                display_name="Success Command",
                context=context,
                function=success_function,
            )

            assert result.status == CommandStatus.SUCCESS
            assert "Operation completed successfully" in result.output
            assert result.error == ""

            # Test failure case
            result = executor.execute(
                command_id="failure-command",
                display_name="Failure Command",
                context=context,
                function=failure_function,
            )

            assert result.status == CommandStatus.FAILED
            assert "Operation failed" in result.error
            assert result.return_code == 1

    def test_execute_with_function_that_returns_boolean(self):
        """
        Scenario: Executing a function that returns boolean

        Expected:
        - Should process boolean result correctly
        - Should set appropriate status based on boolean value
        - Should include appropriate message
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def true_function():
                return True

            def false_function():
                return False

            # Test True case
            result = executor.execute(
                command_id="true-command",
                display_name="True Command",
                context=context,
                function=true_function,
            )

            assert result.status == CommandStatus.SUCCESS
            assert "completed successfully" in result.output

            # Test False case
            result = executor.execute(
                command_id="false-command",
                display_name="False Command",
                context=context,
                function=false_function,
            )

            assert result.status == CommandStatus.FAILED
            assert "failed" in result.error
            assert result.return_code == 1

    def test_execute_with_function_that_returns_command_result(self):
        """
        Scenario: Executing a function that returns CommandResult

        Expected:
        - Should return the CommandResult directly
        - Should not process it further
        - Should preserve original result
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def function_returning_command_result():
                return CommandResult(
                    command_id="nested-command",
                    status=CommandStatus.SUCCESS,
                    output="Nested result",
                    execution_time=0.1,
                )

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                function=function_returning_command_result,
            )

            assert isinstance(result, CommandResult)
            assert result.command_id == "nested-command"
            assert result.status == CommandStatus.SUCCESS
            assert result.output == "Nested result"

    def test_execute_with_function_that_accepts_context(self):
        """
        Scenario: Executing a function that accepts context parameter

        Expected:
        - Should pass context to function
        - Should execute successfully
        - Should include context in function call
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def function_with_context(context):
                return f"Working directory: {context.working_directory}"

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                function=function_with_context,
            )

            assert result.status == CommandStatus.SUCCESS
            assert temp_dir in result.output

    def test_execute_with_function_that_accepts_args_and_kwargs(self):
        """
        Scenario: Executing a function with positional and keyword arguments

        Expected:
        - Should pass args and kwargs to function
        - Should execute successfully
        - Should include arguments in metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def function_with_args(arg1, arg2, kwarg1=None, kwarg2=None):
                return f"args: {arg1}, {arg2}, kwargs: {kwarg1}, {kwarg2}"

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                function=function_with_args,
                args=["value1", "value2"],
                kwargs={"kwarg1": "kwvalue1", "kwarg2": "kwvalue2"},
            )

            assert result.status == CommandStatus.SUCCESS
            assert "value1" in result.output
            assert "value2" in result.output
            assert "kwvalue1" in result.output
            assert "kwvalue2" in result.output
            assert result.metadata["args"] == ["value1", "value2"]
            assert result.metadata["kwargs"]["kwarg1"] == "kwvalue1"

    def test_execute_with_dry_run(self):
        """
        Scenario: Executing with dry run enabled

        Expected:
        - Should not execute function
        - Should return dry run message
        - Should have SUCCESS status
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir, dry_run=True)
            executor = InternalExecutor()

            def test_function():
                return "This should not be executed"

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                function=test_function,
            )

            assert result.status == CommandStatus.SUCCESS
            assert "[DRY RUN]" in result.output
            assert "This should not be executed" not in result.output

    def test_execute_without_function(self):
        """
        Scenario: Executing without providing a function

        Expected:
        - Should return FAILED status
        - Should include error message
        - Should have appropriate metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
            )

            assert result.status == CommandStatus.FAILED
            assert "No function provided" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "no_function"

    def test_execute_with_function_that_raises_exception(self):
        """
        Scenario: Executing a function that raises an exception

        Expected:
        - Should catch exception and return FAILED status
        - Should include exception message in error
        - Should have appropriate metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def failing_function():
                raise ValueError("Test exception")

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                function=failing_function,
            )

            assert result.status == CommandStatus.FAILED
            assert "Test exception" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "ValueError"


class TestInternalExecutorUndo:
    """Test cases for InternalExecutor undo method."""

    def test_undo_with_simple_function(self):
        """
        Scenario: Undoing with a simple function

        Expected:
        - Should return CommandResult with SUCCESS status
        - Should include function output
        - Should have correct metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def undo_function():
                return "Undo completed"

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                undo_function=undo_function,
            )

            assert isinstance(result, CommandResult)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS
            assert "Undo completed" in result.output
            assert result.metadata["undo_function_name"] == "undo_function"

    def test_undo_with_dry_run(self):
        """
        Scenario: Undoing with dry run enabled

        Expected:
        - Should not execute undo function
        - Should return dry run message
        - Should have SUCCESS status
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir, dry_run=True)
            executor = InternalExecutor()

            def undo_function():
                return "This should not be executed"

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                undo_function=undo_function,
            )

            assert result.status == CommandStatus.SUCCESS
            assert "[DRY RUN]" in result.output
            assert "This should not be executed" not in result.output

    def test_undo_without_undo_function(self):
        """
        Scenario: Undoing without providing an undo function

        Expected:
        - Should return FAILED status
        - Should include error message
        - Should have appropriate metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
            )

            assert result.status == CommandStatus.FAILED
            assert "No undo function provided" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "no_undo_function"

    def test_undo_with_function_that_raises_exception(self):
        """
        Scenario: Undoing with a function that raises an exception

        Expected:
        - Should catch exception and return FAILED status
        - Should include exception message in error
        - Should have appropriate metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def failing_undo_function():
                raise RuntimeError("Undo failed")

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                undo_function=failing_undo_function,
            )

            assert result.status == CommandStatus.FAILED
            assert "Undo failed" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "RuntimeError"


class TestInternalExecutorCanUndo:
    """Test cases for InternalExecutor can_undo method."""

    def test_can_undo_default(self):
        """
        Scenario: Testing can_undo with default parameters

        Expected:
        - Should return False by default
        - Should work without additional parameters
        """
        executor = InternalExecutor()

        result = executor.can_undo()
        assert result is False

    def test_can_undo_with_can_undo_true(self):
        """
        Scenario: Testing can_undo with can_undo=True

        Expected:
        - Should return True
        - Should accept can_undo parameter
        """
        executor = InternalExecutor()

        result = executor.can_undo(can_undo=True)
        assert result is True

    def test_can_undo_with_can_undo_false(self):
        """
        Scenario: Testing can_undo with can_undo=False

        Expected:
        - Should return False
        - Should accept can_undo parameter
        """
        executor = InternalExecutor()

        result = executor.can_undo(can_undo=False)
        assert result is False

    def test_can_undo_with_additional_kwargs(self):
        """
        Scenario: Testing can_undo with additional keyword arguments

        Expected:
        - Should ignore additional kwargs
        - Should only use can_undo parameter
        """
        executor = InternalExecutor()

        result = executor.can_undo(can_undo=True, extra_param="value")
        assert result is True

        result = executor.can_undo(can_undo=False, extra_param="value")
        assert result is False


class TestInternalExecutorValidate:
    """Test cases for InternalExecutor validate method."""

    def test_validate_with_callable_function(self):
        """
        Scenario: Validating with a callable function

        Expected:
        - Should return True
        - Should accept callable functions
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            def test_function():
                pass

            result = executor.validate(context, function=test_function)
            assert result is True

    def test_validate_with_non_callable_function(self):
        """
        Scenario: Validating with a non-callable function

        Expected:
        - Should return False
        - Should reject non-callable objects
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            result = executor.validate(context, function="not a function")
            assert result is False

    def test_validate_without_function(self):
        """
        Scenario: Validating without providing a function

        Expected:
        - Should return False
        - Should require function parameter
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            result = executor.validate(context)
            assert result is False

    def test_validate_with_none_function(self):
        """
        Scenario: Validating with None as function

        Expected:
        - Should return False
        - Should reject None values
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = InternalExecutor()

            result = executor.validate(context, function=None)
            assert result is False


class TestInternalExecutorGetEstimatedDuration:
    """Test cases for InternalExecutor get_estimated_duration method."""

    def test_get_estimated_duration_default(self):
        """
        Scenario: Getting estimated duration with default parameters

        Expected:
        - Should return 0.1 (default for internal functions)
        - Should be a float value
        """
        executor = InternalExecutor()

        duration = executor.get_estimated_duration()
        assert duration == 0.1
        assert isinstance(duration, float)

    def test_get_estimated_duration_with_kwargs(self):
        """
        Scenario: Getting estimated duration with various keyword arguments

        Expected:
        - Should return 0.1 regardless of kwargs
        - Should accept any keyword arguments
        """
        executor = InternalExecutor()

        # Test with different kwargs
        test_kwargs = [
            {},
            {"function": lambda: None},
            {"function": lambda: None, "param": "value"},
            {"complex_param": {"nested": "value"}},
        ]

        for kwargs in test_kwargs:
            duration = executor.get_estimated_duration(**kwargs)
            assert duration == 0.1
            assert isinstance(duration, float)
