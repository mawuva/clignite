# mypy: ignore-errors

"""
Unit tests for subprocess_executor module - Unit tests only.
"""

import tempfile
from unittest.mock import patch

from clignite.core import CommandResult, CommandStatus, CommandType, ExecutionContext
from clignite.executors.subprocess_executor import SubprocessExecutor


class TestSubprocessExecutorInitialization:
    """Test cases for SubprocessExecutor initialization."""

    def test_subprocess_executor_initialization(self):
        """
        Scenario: Creating a SubprocessExecutor

        Expected:
        - Should initialize with CommandType.SUBPROCESS
        - Should be properly configured
        """
        executor = SubprocessExecutor()

        assert executor.command_type == CommandType.SUBPROCESS


class TestSubprocessExecutorExecute:
    """Test cases for SubprocessExecutor execute method."""

    def test_execute_with_simple_command(self):
        """
        Scenario: Executing a simple command

        Expected:
        - Should return CommandResult with SUCCESS status
        - Should include command output
        - Should have correct metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="echo Hello World",
            )

            assert isinstance(result, CommandResult)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS
            assert "Hello World" in result.output
            assert result.metadata["command"] == ["echo", "Hello", "World"]

    def test_execute_with_list_command(self):
        """
        Scenario: Executing a command provided as a list

        Expected:
        - Should execute command successfully
        - Should include command in metadata
        - Should handle list format correctly
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command=["echo", "Hello", "World"],
            )

            assert result.status == CommandStatus.SUCCESS
            assert "Hello World" in result.output
            assert result.metadata["command"] == ["echo", "Hello", "World"]

    def test_execute_with_shell_command(self):
        """
        Scenario: Executing a command with shell=True

        Expected:
        - Should execute command in shell
        - Should include shell flag in metadata
        - Should handle shell-specific syntax
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="echo 'Hello World'",
                shell=True,
            )

            assert result.status == CommandStatus.SUCCESS
            assert "Hello World" in result.output
            assert result.metadata["shell"] is True

    def test_execute_with_custom_working_directory(self):
        """
        Scenario: Executing a command with custom working directory

        Expected:
        - Should use custom working directory
        - Should include working directory in metadata
        - Should execute successfully
        """
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            # Use platform-specific command to get current directory
            if os.name == "nt":  # Windows
                command = "echo %CD%"
            else:  # Unix/Linux
                command = "pwd"

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command=command,
                cwd=temp_dir,
                shell=True,  # Required for environment variable expansion on Windows
            )

            assert result.status == CommandStatus.SUCCESS
            # On Windows, 'echo %CD%' prints the current directory
            # On Unix, 'pwd' prints the current directory
            assert temp_dir in result.output
            assert result.metadata["working_directory"] == temp_dir

    def test_execute_with_custom_environment(self):
        """
        Scenario: Executing a command with custom environment variables

        Expected:
        - Should use custom environment
        - Should execute successfully
        - Should include environment in context
        """
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            # Use platform-specific syntax for environment variables
            if os.name == "nt":  # Windows
                command = "echo %TEST_VAR%"
            else:  # Unix/Linux
                command = "echo $TEST_VAR"

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command=command,
                env={"TEST_VAR": "test_value"},
                shell=True,  # Required for environment variable expansion on Windows
            )

            assert result.status == CommandStatus.SUCCESS
            assert "test_value" in result.output

    def test_execute_with_timeout(self):
        """
        Scenario: Executing a command with timeout

        Expected:
        - Should respect timeout setting
        - Should include timeout in metadata
        - Should handle timeout appropriately
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="echo Hello World",
                timeout=5.0,
            )

            assert result.status == CommandStatus.SUCCESS
            assert result.metadata["timeout"] == 5.0

    def test_execute_with_dry_run(self):
        """
        Scenario: Executing with dry run enabled

        Expected:
        - Should not execute actual command
        - Should return dry run message
        - Should have SUCCESS status
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir, dry_run=True)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="echo Hello World",
            )

            assert result.status == CommandStatus.SUCCESS
            assert "[DRY RUN]" in result.output
            assert "Would execute" in result.output

    def test_execute_without_command(self):
        """
        Scenario: Executing without providing a command

        Expected:
        - Should handle empty command gracefully
        - Should return appropriate result
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
            )

            # Should handle empty command gracefully
            assert isinstance(result, CommandResult)

    def test_execute_with_failing_command(self):
        """
        Scenario: Executing a command that fails

        Expected:
        - Should return FAILED status
        - Should include error information
        - Should have non-zero return code
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="false",  # Command that always fails
            )

            assert result.status == CommandStatus.FAILED
            assert result.return_code != 0

    def test_execute_with_check_return_code_false(self):
        """
        Scenario: Executing a command with check_return_code=False

        Expected:
        - Should return SUCCESS status even with non-zero return code
        - Should not treat non-zero return code as error
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="false",  # Command that always fails
                check_return_code=False,
            )

            assert result.status == CommandStatus.SUCCESS
            assert result.return_code != 0

    def test_execute_with_capture_output_false(self):
        """
        Scenario: Executing a command with capture_output=False

        Expected:
        - Should not capture stdout and stderr
        - Should have empty output and error
        - Should still execute successfully
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="echo Hello World",
                capture_output=False,
            )

            assert result.status == CommandStatus.SUCCESS
            assert result.output == ""
            assert result.error == ""
            assert result.metadata["capture_output"] is False

    @patch("subprocess.run")
    def test_execute_with_timeout_expired(self, mock_run):
        """
        Scenario: Executing a command that times out

        Expected:
        - Should handle TimeoutExpired exception
        - Should return FAILED status
        - Should include timeout information
        """
        import subprocess

        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            # Mock subprocess.run to raise TimeoutExpired
            mock_run.side_effect = subprocess.TimeoutExpired(
                cmd="sleep 10", timeout=1, output="partial output"
            )

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="sleep 10",
                timeout=1,
            )

            assert result.status == CommandStatus.FAILED
            assert "timed out" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "timeout"

    @patch("subprocess.run")
    def test_execute_with_general_exception(self, mock_run):
        """
        Scenario: Executing a command that raises a general exception

        Expected:
        - Should handle general exceptions
        - Should return FAILED status
        - Should include exception information
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            # Mock subprocess.run to raise a general exception
            mock_run.side_effect = OSError("Command not found")

            result = executor.execute(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="nonexistent_command",
            )

            assert result.status == CommandStatus.FAILED
            assert "Command not found" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "OSError"


class TestSubprocessExecutorCanUndo:
    """Test cases for SubprocessExecutor can_undo method."""

    def test_can_undo_default(self):
        """
        Scenario: Testing can_undo with default parameters

        Expected:
        - Should return False (subprocess commands cannot be undone)
        - Should work without additional parameters
        """
        executor = SubprocessExecutor()

        result = executor.can_undo()
        assert result is False

    def test_can_undo_with_kwargs(self):
        """
        Scenario: Testing can_undo with various keyword arguments

        Expected:
        - Should return False regardless of kwargs
        - Should ignore all parameters
        """
        executor = SubprocessExecutor()

        # Test with different kwargs
        test_kwargs = [
            {},
            {"command": "echo hello"},
            {"command": "echo hello", "timeout": 5.0},
            {"complex_param": {"nested": "value"}},
        ]

        for kwargs in test_kwargs:
            result = executor.can_undo(**kwargs)
            assert result is False


class TestSubprocessExecutorUndo:
    """Test cases for SubprocessExecutor undo method."""

    def test_undo_not_supported(self):
        """
        Scenario: Attempting to undo a subprocess command

        Expected:
        - Should return FAILED status
        - Should include error message about unsupported undo
        - Should have appropriate metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
            )

            assert result.status == CommandStatus.FAILED
            assert "cannot be undone" in result.error
            assert result.return_code == -1
            assert result.metadata["error_type"] == "unsupported_undo"

    def test_undo_with_kwargs(self):
        """
        Scenario: Attempting to undo with various keyword arguments

        Expected:
        - Should return FAILED status regardless of kwargs
        - Should ignore all parameters
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.undo(
                command_id="test-command",
                display_name="Test Command",
                context=context,
                command="echo hello",
                timeout=5.0,
            )

            assert result.status == CommandStatus.FAILED
            assert "cannot be undone" in result.error


class TestSubprocessExecutorValidate:
    """Test cases for SubprocessExecutor validate method."""

    def test_validate_with_valid_command(self):
        """
        Scenario: Validating with a valid command

        Expected:
        - Should return True
        - Should accept valid commands
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.validate(context, command="echo hello")
            assert result is True

    def test_validate_with_list_command(self):
        """
        Scenario: Validating with a command provided as a list

        Expected:
        - Should return True
        - Should accept list commands
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.validate(context, command=["echo", "hello"])
            assert result is True

    def test_validate_with_empty_command(self):
        """
        Scenario: Validating with an empty command

        Expected:
        - Should return False
        - Should reject empty commands
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.validate(context, command="")
            assert result is False

    def test_validate_with_none_command(self):
        """
        Scenario: Validating with None as command

        Expected:
        - Should return False
        - Should reject None commands
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.validate(context, command=None)
            assert result is False

    def test_validate_without_command(self):
        """
        Scenario: Validating without providing a command

        Expected:
        - Should return False
        - Should require command parameter
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.validate(context)
            assert result is False

    def test_validate_with_empty_list_command(self):
        """
        Scenario: Validating with an empty list command

        Expected:
        - Should return False
        - Should reject empty list commands
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            executor = SubprocessExecutor()

            result = executor.validate(context, command=[])
            assert result is False


class TestSubprocessExecutorGetEstimatedDuration:
    """Test cases for SubprocessExecutor get_estimated_duration method."""

    def test_get_estimated_duration_default(self):
        """
        Scenario: Getting estimated duration with default parameters

        Expected:
        - Should return 1.0 (default for subprocess commands)
        - Should be a float value
        """
        executor = SubprocessExecutor()

        duration = executor.get_estimated_duration()
        assert duration == 1.0
        assert isinstance(duration, float)

    def test_get_estimated_duration_with_kwargs(self):
        """
        Scenario: Getting estimated duration with various keyword arguments

        Expected:
        - Should return 1.0 regardless of kwargs
        - Should accept any keyword arguments
        """
        executor = SubprocessExecutor()

        # Test with different kwargs
        test_kwargs = [
            {},
            {"command": "echo hello"},
            {"command": "echo hello", "timeout": 5.0},
            {"complex_param": {"nested": "value"}},
        ]

        for kwargs in test_kwargs:
            duration = executor.get_estimated_duration(**kwargs)
            assert duration == 1.0
            assert isinstance(duration, float)
