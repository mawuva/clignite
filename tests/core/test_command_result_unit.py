# mypy: ignore-errors

"""
Unit tests for CommandResult class - Unit tests only.
"""

from datetime import datetime
from unittest.mock import patch

from clignite.core.results.command_result import CommandResult
from clignite.core.types import CommandStatus


class TestCommandResultInitialization:
    """Test cases for CommandResult initialization."""

    def test_command_result_initialization_with_required_params(self):
        """
        Scenario: Creating CommandResult with required parameters

        Expected:
        - Should set command_id and status
        - Should use default values for optional parameters
        - Should initialize metadata and timestamp in __post_init__
        """
        result = CommandResult(command_id="test-command", status=CommandStatus.SUCCESS)

        assert result.command_id == "test-command"
        assert result.status == CommandStatus.SUCCESS
        assert result.output == ""
        assert result.error == ""
        assert result.return_code == 0
        assert result.execution_time == 0.0
        assert result.metadata == {}
        assert isinstance(result.timestamp, datetime)

    def test_command_result_initialization_with_all_params(self):
        """
        Scenario: Creating CommandResult with all parameters

        Expected:
        - Should set all provided values
        - Should not override provided metadata and timestamp
        - Should preserve all custom values
        """
        custom_metadata = {"key1": "value1", "key2": 42}
        custom_timestamp = datetime(2024, 1, 1, 12, 0, 0)

        result = CommandResult(
            command_id="test-command",
            status=CommandStatus.FAILED,
            output="Test output",
            error="Test error",
            return_code=1,
            execution_time=2.5,
            metadata=custom_metadata,
            timestamp=custom_timestamp,
        )

        assert result.command_id == "test-command"
        assert result.status == CommandStatus.FAILED
        assert result.output == "Test output"
        assert result.error == "Test error"
        assert result.return_code == 1
        assert result.execution_time == 2.5
        assert result.metadata == custom_metadata
        assert result.timestamp == custom_timestamp

    def test_command_result_initialization_with_none_metadata(self):
        """
        Scenario: Creating CommandResult with None metadata

        Expected:
        - Should initialize metadata to empty dict in __post_init__
        - Should not affect other attributes
        """
        result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS, metadata=None
        )

        assert result.metadata == {}
        assert result.command_id == "test-command"
        assert result.status == CommandStatus.SUCCESS

    def test_command_result_initialization_with_none_timestamp(self):
        """
        Scenario: Creating CommandResult with None timestamp

        Expected:
        - Should initialize timestamp to current datetime in __post_init__
        - Should not affect other attributes
        """
        with patch("clignite.core.results.command_result.datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(2024, 1, 1, 12, 0, 0)

            result = CommandResult(
                command_id="test-command", status=CommandStatus.SUCCESS, timestamp=None
            )

            assert result.timestamp == datetime(2024, 1, 1, 12, 0, 0)
            assert result.command_id == "test-command"
            assert result.status == CommandStatus.SUCCESS

    def test_command_result_initialization_with_different_statuses(self):
        """
        Scenario: Creating CommandResult with different CommandStatus values

        Expected:
        - Should preserve the correct CommandStatus
        - Should work with all enum values
        """
        statuses = [
            CommandStatus.PENDING,
            CommandStatus.RUNNING,
            CommandStatus.SUCCESS,
            CommandStatus.FAILED,
            CommandStatus.CANCELLED,
            CommandStatus.SKIPPED,
        ]

        for status in statuses:
            result = CommandResult(command_id="test-command", status=status)
            assert result.status == status


class TestCommandResultProperties:
    """Test cases for CommandResult properties."""

    def test_is_success_property(self):
        """
        Scenario: Testing is_success property

        Expected:
        - Should return True for SUCCESS status
        - Should return False for all other statuses
        """
        success_result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS
        )
        assert success_result.is_success is True

        non_success_statuses = [
            CommandStatus.PENDING,
            CommandStatus.RUNNING,
            CommandStatus.FAILED,
            CommandStatus.CANCELLED,
            CommandStatus.SKIPPED,
        ]

        for status in non_success_statuses:
            result = CommandResult(command_id="test-command", status=status)
            assert result.is_success is False

    def test_is_failed_property(self):
        """
        Scenario: Testing is_failed property

        Expected:
        - Should return True for FAILED status
        - Should return False for all other statuses
        """
        failed_result = CommandResult(
            command_id="test-command", status=CommandStatus.FAILED
        )
        assert failed_result.is_failed is True

        non_failed_statuses = [
            CommandStatus.PENDING,
            CommandStatus.RUNNING,
            CommandStatus.SUCCESS,
            CommandStatus.CANCELLED,
            CommandStatus.SKIPPED,
        ]

        for status in non_failed_statuses:
            result = CommandResult(command_id="test-command", status=status)
            assert result.is_failed is False

    def test_has_output_property_with_empty_output(self):
        """
        Scenario: Testing has_output property with empty output

        Expected:
        - Should return False for empty string
        - Should return False for whitespace-only string
        """
        empty_result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS, output=""
        )
        assert empty_result.has_output is False

        whitespace_result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS, output="   \n\t   "
        )
        assert whitespace_result.has_output is False

    def test_has_output_property_with_content(self):
        """
        Scenario: Testing has_output property with content

        Expected:
        - Should return True for non-empty output
        - Should return True for output with leading/trailing whitespace
        """
        content_result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            output="Test output",
        )
        assert content_result.has_output is True

        whitespace_content_result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            output="  Test output  ",
        )
        assert whitespace_content_result.has_output is True

    def test_has_error_property_with_empty_error(self):
        """
        Scenario: Testing has_error property with empty error

        Expected:
        - Should return False for empty string
        - Should return False for whitespace-only string
        """
        empty_result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS, error=""
        )
        assert empty_result.has_error is False

        whitespace_result = CommandResult(
            command_id="test-command", status=CommandStatus.SUCCESS, error="   \n\t   "
        )
        assert whitespace_result.has_error is False

    def test_has_error_property_with_content(self):
        """
        Scenario: Testing has_error property with content

        Expected:
        - Should return True for non-empty error
        - Should return True for error with leading/trailing whitespace
        """
        content_result = CommandResult(
            command_id="test-command", status=CommandStatus.FAILED, error="Test error"
        )
        assert content_result.has_error is True

        whitespace_content_result = CommandResult(
            command_id="test-command",
            status=CommandStatus.FAILED,
            error="  Test error  ",
        )
        assert whitespace_content_result.has_error is True


class TestCommandResultDataTypes:
    """Test cases for CommandResult data types and values."""

    def test_command_result_with_various_data_types(self):
        """
        Scenario: Testing CommandResult with various data types

        Expected:
        - Should handle different data types in metadata
        - Should preserve type information
        - Should work with complex nested structures
        """
        complex_metadata = {
            "string_value": "hello",
            "int_value": 42,
            "float_value": 3.14,
            "bool_value": True,
            "list_value": [1, 2, 3],
            "dict_value": {"nested": "value"},
            "none_value": None,
        }

        result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            metadata=complex_metadata,
        )

        assert result.metadata == complex_metadata
        assert isinstance(result.metadata["string_value"], str)
        assert isinstance(result.metadata["int_value"], int)
        assert isinstance(result.metadata["float_value"], float)
        assert isinstance(result.metadata["bool_value"], bool)
        assert isinstance(result.metadata["list_value"], list)
        assert isinstance(result.metadata["dict_value"], dict)
        assert result.metadata["none_value"] is None

    def test_command_result_with_numeric_values(self):
        """
        Scenario: Testing CommandResult with numeric values

        Expected:
        - Should handle various numeric types
        - Should preserve precision
        - Should work with edge cases
        """
        result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            return_code=42,
            execution_time=123.456789,
        )

        assert result.return_code == 42
        assert result.execution_time == 123.456789
        assert isinstance(result.return_code, int)
        assert isinstance(result.execution_time, float)

    def test_command_result_with_edge_case_values(self):
        """
        Scenario: Testing CommandResult with edge case values

        Expected:
        - Should handle zero values
        - Should handle negative values
        - Should handle very large values
        """
        result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            return_code=0,
            execution_time=0.0,
        )

        assert result.return_code == 0
        assert result.execution_time == 0.0

        negative_result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            return_code=-1,
            execution_time=-0.5,
        )

        assert negative_result.return_code == -1
        assert negative_result.execution_time == -0.5

    def test_command_result_with_unicode_content(self):
        """
        Scenario: Testing CommandResult with unicode content

        Expected:
        - Should handle unicode characters in output and error
        - Should preserve unicode encoding
        - Should work with special characters
        """
        unicode_output = "Test output with émojis 🚀 and spécial chars"
        unicode_error = "Error with unicode: 测试"

        result = CommandResult(
            command_id="test-command",
            status=CommandStatus.SUCCESS,
            output=unicode_output,
            error=unicode_error,
        )

        assert result.output == unicode_output
        assert result.error == unicode_error
        assert "🚀" in result.output
        assert "测试" in result.error
