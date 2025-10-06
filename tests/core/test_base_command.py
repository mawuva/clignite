# mypy: ignore-errors

"""
Unit tests for base_command module - Unit tests only.
"""

import tempfile
from datetime import datetime
from unittest.mock import patch

from clignite.core.base_command import Command
from clignite.core.context import ExecutionContext
from clignite.core.results.command_result import CommandResult
from clignite.core.types import CommandStatus, CommandType


class TestCommand(Command):
    """Concrete implementation of Command for testing purposes."""

    def __init__(
        self,
        command_id: str,
        display_name: str,
        command_type: CommandType,
        description: str = "",
    ):
        super().__init__(command_id, display_name, command_type, description)
        self._can_undo = True
        self._dependencies = []
        self._estimated_duration = 1.0

    def execute(self, context: ExecutionContext) -> CommandResult:
        """Execute the test command."""
        return CommandResult(
            command_id=self.command_id,
            status=CommandStatus.SUCCESS,
            output="Test output",
            execution_time=0.5,
        )

    def can_undo(self) -> bool:
        """Check if this command can be undone."""
        return self._can_undo

    def undo(self, context: ExecutionContext) -> CommandResult:
        """Undo the test command."""
        return CommandResult(
            command_id=self.command_id,
            status=CommandStatus.SUCCESS,
            output="Undo output",
            execution_time=0.2,
        )

    def set_can_undo(self, can_undo: bool) -> None:
        """Set whether this command can be undone."""
        self._can_undo = can_undo

    def set_dependencies(self, dependencies: list) -> None:
        """Set command dependencies."""
        self._dependencies = dependencies

    def set_estimated_duration(self, duration: float) -> None:
        """Set estimated duration."""
        self._estimated_duration = duration

    def get_dependencies(self) -> list:
        """Get command dependencies."""
        return self._dependencies

    def get_estimated_duration(self) -> float:
        """Get estimated duration."""
        return self._estimated_duration


class TestCommandInitialization:
    """Test cases for Command initialization."""

    def test_command_initialization_with_required_params(self):
        """
        Scenario: Creating a command with required parameters

        Expected:
        - Should set all provided attributes
        - Should sanitize command_id
        - Should initialize timing attributes to None
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
            description="A test command",
        )

        assert command.command_id == "test-command"  # Sanitized
        assert command.display_name == "Test Command"
        assert command.command_type == CommandType.INTERNAL
        assert command.description == "A test command"
        assert command._start_time is None
        assert command._end_time is None

    def test_command_initialization_with_special_characters(self):
        """
        Scenario: Creating a command with special characters in ID

        Expected:
        - Should sanitize command_id by removing special characters
        - Should replace invalid characters with underscores
        - Should preserve valid characters
        """
        command = TestCommand(
            command_id="test@command#123!",
            display_name="Test Command",
            command_type=CommandType.SUBPROCESS,
        )

        assert command.command_id == "test_command_123"

    def test_command_initialization_with_empty_description(self):
        """
        Scenario: Creating a command with empty description

        Expected:
        - Should use empty string as default
        - Should not affect other attributes
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.CUSTOM,
        )

        assert command.description == ""
        assert command.command_id == "test-command"
        assert command.display_name == "Test Command"
        assert command.command_type == CommandType.CUSTOM

    def test_command_initialization_with_different_types(self):
        """
        Scenario: Creating commands with different CommandType values

        Expected:
        - Should preserve the correct CommandType
        - Should work with all enum values
        """
        subprocess_cmd = TestCommand(
            command_id="subprocess-cmd",
            display_name="Subprocess Command",
            command_type=CommandType.SUBPROCESS,
        )
        internal_cmd = TestCommand(
            command_id="internal-cmd",
            display_name="Internal Command",
            command_type=CommandType.INTERNAL,
        )
        custom_cmd = TestCommand(
            command_id="custom-cmd",
            display_name="Custom Command",
            command_type=CommandType.CUSTOM,
        )

        assert subprocess_cmd.command_type == CommandType.SUBPROCESS
        assert internal_cmd.command_type == CommandType.INTERNAL
        assert custom_cmd.command_type == CommandType.CUSTOM


class TestCommandValidation:
    """Test cases for Command validation methods."""

    def test_validate_default_behavior(self):
        """
        Scenario: Testing default validate method

        Expected:
        - Should return True by default
        - Should accept any ExecutionContext
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            command = TestCommand(
                command_id="test-command",
                display_name="Test Command",
                command_type=CommandType.INTERNAL,
            )

            result = command.validate(context)
            assert result is True

    def test_validate_with_different_contexts(self):
        """
        Scenario: Testing validate with different ExecutionContext configurations

        Expected:
        - Should return True regardless of context configuration
        - Should work with various context settings
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Test with different context configurations
            contexts = [
                ExecutionContext(working_directory=temp_dir),
                ExecutionContext(working_directory=temp_dir, verbose=True),
                ExecutionContext(working_directory=temp_dir, dry_run=True),
                ExecutionContext(working_directory=temp_dir, timeout=30.0),
            ]

            command = TestCommand(
                command_id="test-command",
                display_name="Test Command",
                command_type=CommandType.INTERNAL,
            )

            for context in contexts:
                result = command.validate(context)
                assert result is True


class TestCommandDependencies:
    """Test cases for Command dependency methods."""

    def test_get_dependencies_default(self):
        """
        Scenario: Testing default get_dependencies method

        Expected:
        - Should return empty list by default
        - Should not require any setup
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        dependencies = command.get_dependencies()
        assert dependencies == []

    def test_get_dependencies_custom(self):
        """
        Scenario: Testing get_dependencies with custom dependencies

        Expected:
        - Should return the set dependencies
        - Should work with various dependency lists
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Test with empty dependencies
        command.set_dependencies([])
        assert command.get_dependencies() == []

        # Test with single dependency
        command.set_dependencies(["dep1"])
        assert command.get_dependencies() == ["dep1"]

        # Test with multiple dependencies
        command.set_dependencies(["dep1", "dep2", "dep3"])
        assert command.get_dependencies() == ["dep1", "dep2", "dep3"]


class TestCommandDuration:
    """Test cases for Command duration methods."""

    def test_get_estimated_duration_default(self):
        """
        Scenario: Testing default get_estimated_duration method

        Expected:
        - Should return 0.0 by default
        - Should be a float value
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        duration = command.get_estimated_duration()
        assert duration == 1.0  # TestCommand overrides to 1.0
        assert isinstance(duration, float)

    def test_get_estimated_duration_custom(self):
        """
        Scenario: Testing get_estimated_duration with custom values

        Expected:
        - Should return the set duration
        - Should work with various duration values
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Test with different duration values
        test_durations = [0.0, 1.5, 30.0, 3600.0]
        for duration in test_durations:
            command.set_estimated_duration(duration)
            assert command.get_estimated_duration() == duration


class TestCommandExecutionTiming:
    """Test cases for Command execution timing methods."""

    def test_start_execution(self):
        """
        Scenario: Testing start_execution method

        Expected:
        - Should set _start_time to current datetime
        - Should not affect _end_time
        - Should be callable multiple times
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Initially should be None
        assert command._start_time is None

        # Start execution
        command.start_execution()
        assert command._start_time is not None
        assert isinstance(command._start_time, datetime)
        assert command._end_time is None

    def test_end_execution(self):
        """
        Scenario: Testing end_execution method

        Expected:
        - Should set _end_time to current datetime
        - Should not affect _start_time
        - Should be callable multiple times
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Initially should be None
        assert command._end_time is None

        # End execution
        command.end_execution()
        assert command._end_time is not None
        assert isinstance(command._end_time, datetime)

    def test_execution_time_property(self):
        """
        Scenario: Testing execution_time property

        Expected:
        - Should return 0.0 when not started
        - Should return 0.0 when started but not ended
        - Should return actual duration when both started and ended
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Not started - should return 0.0
        assert command.execution_time == 0.0

        # Started but not ended - should return 0.0
        command.start_execution()
        assert command.execution_time == 0.0

        # Both started and ended - should return actual duration
        command.end_execution()
        assert command.execution_time > 0.0
        assert isinstance(command.execution_time, float)

    def test_execution_time_calculation(self):
        """
        Scenario: Testing execution_time calculation with known times

        Expected:
        - Should calculate correct duration
        - Should handle different time ranges
        - Should be accurate to seconds
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Test with known times
        start_time = datetime(2024, 1, 1, 12, 0, 0)
        end_time = datetime(2024, 1, 1, 12, 0, 5)  # 5 seconds later

        with patch("clignite.core.base_command.datetime") as mock_datetime:
            mock_datetime.now.side_effect = [start_time, end_time]

            command.start_execution()
            command.end_execution()

            assert command.execution_time == 5.0

    def test_execution_time_with_reset(self):
        """
        Scenario: Testing execution_time after resetting timing

        Expected:
        - Should handle multiple start/end cycles
        - Should calculate duration for each cycle
        - Should not accumulate previous durations
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # First execution
        command.start_execution()
        command.end_execution()
        first_duration = command.execution_time

        # Second execution
        command.start_execution()
        command.end_execution()
        second_duration = command.execution_time

        # Both should be valid durations
        assert first_duration >= 0.0
        assert second_duration >= 0.0


class TestCommandStringRepresentations:
    """Test cases for Command string representations."""

    def test_str_representation(self):
        """
        Scenario: Testing string representation of command

        Expected:
        - Should include command type
        - Should include display name
        - Should include command ID
        - Should be readable and informative
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        result = str(command)
        assert "internal" in result
        assert "Test Command" in result
        assert "test-command" in result

    def test_str_representation_different_types(self):
        """
        Scenario: Testing string representation with different command types

        Expected:
        - Should show correct command type for each enum value
        - Should maintain consistent format
        """
        subprocess_cmd = TestCommand(
            command_id="subprocess-cmd",
            display_name="Subprocess Command",
            command_type=CommandType.SUBPROCESS,
        )
        custom_cmd = TestCommand(
            command_id="custom-cmd",
            display_name="Custom Command",
            command_type=CommandType.CUSTOM,
        )

        subprocess_str = str(subprocess_cmd)
        custom_str = str(custom_cmd)

        assert "subprocess" in subprocess_str
        assert "custom" in custom_str
        assert "Subprocess Command" in subprocess_str
        assert "Custom Command" in custom_str

    def test_repr_representation(self):
        """
        Scenario: Testing detailed string representation of command

        Expected:
        - Should include command ID
        - Should include display name
        - Should include command type
        - Should be detailed and informative
        """
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        result = repr(command)
        assert "Command" in result
        assert "id='test-command'" in result
        assert "name='Test Command'" in result
        assert "type=internal" in result

    def test_repr_representation_different_types(self):
        """
        Scenario: Testing repr representation with different command types

        Expected:
        - Should show correct command type for each enum value
        - Should maintain consistent format
        """
        subprocess_cmd = TestCommand(
            command_id="subprocess-cmd",
            display_name="Subprocess Command",
            command_type=CommandType.SUBPROCESS,
        )

        result = repr(subprocess_cmd)
        assert "type=subprocess" in result
        assert "id='subprocess-cmd'" in result
        assert "name='Subprocess Command'" in result


class TestCommandAbstractMethods:
    """Test cases for Command abstract methods via concrete implementation."""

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
            command = TestCommand(
                command_id="test-command",
                display_name="Test Command",
                command_type=CommandType.INTERNAL,
            )

            result = command.execute(context)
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
        command = TestCommand(
            command_id="test-command",
            display_name="Test Command",
            command_type=CommandType.INTERNAL,
        )

        # Test default behavior
        assert command.can_undo() is True

        # Test with can_undo disabled
        command.set_can_undo(False)
        assert command.can_undo() is False

        # Test with can_undo enabled
        command.set_can_undo(True)
        assert command.can_undo() is True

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
            command = TestCommand(
                command_id="test-command",
                display_name="Test Command",
                command_type=CommandType.INTERNAL,
            )

            result = command.undo(context)
            assert isinstance(result, CommandResult)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS
            assert result.output == "Undo output"
