# mypy: ignore-errors

"""
Unit tests for the helpers module.
"""

from unittest.mock import patch

from clignite.utils.helpers import (
    create_execution_id,
    format_command_output,
    sanitize_command_id,
)


class TestCreateExecutionId:
    """Test cases for create_execution_id function."""

    def test_create_execution_id_default_prefix(self):
        """
        Scenario: Creating an execution ID with default prefix

        Expected:
        - ID should start with 'exec_'
        - ID should contain timestamp
        - ID should contain UUID part
        - ID should be unique across calls
        """
        with patch("clignite.utils.helpers.datetime") as mock_datetime:
            mock_datetime.now.return_value.strftime.return_value = "20240101_120000"

            with patch("clignite.utils.helpers.uuid.uuid4") as mock_uuid:
                mock_uuid.return_value = "12345678-1234-1234-1234-123456789abc"

                result = create_execution_id()

                assert result.startswith("exec_")
                assert "20240101_120000" in result
                assert "12345678" in result
                assert len(result) > 20

    def test_create_execution_id_custom_prefix(self):
        """
        Scenario: Creating an execution ID with custom prefix

        Expected:
        - ID should start with custom prefix
        - ID should contain timestamp
        - ID should contain UUID part
        """
        with patch("clignite.utils.helpers.datetime") as mock_datetime:
            mock_datetime.now.return_value.strftime.return_value = "20240101_120000"

            with patch("clignite.utils.helpers.uuid.uuid4") as mock_uuid:
                mock_uuid.return_value = "12345678-1234-1234-1234-123456789abc"

                result = create_execution_id("test")

                assert result.startswith("test_")
                assert "20240101_120000" in result
                assert "12345678" in result

    def test_create_execution_id_uniqueness(self):
        """
        Scenario: Creating multiple execution IDs

        Expected:
        - Each ID should be unique
        - IDs should have same structure
        """
        ids = [create_execution_id() for _ in range(10)]

        # All IDs should be unique
        assert len(set(ids)) == 10

        # All should start with exec_
        for id_val in ids:
            assert id_val.startswith("exec_")


class TestSanitizeCommandId:
    """Test cases for sanitize_command_id function."""

    def test_sanitize_command_id_valid_string(self):
        """
        Scenario: Sanitizing a valid command ID

        Expected:
        - Should convert to lowercase
        - Should preserve valid characters (letters, numbers, hyphens, underscores)
        - Should replace invalid characters with underscores
        - Should remove multiple consecutive underscores
        - Should remove leading/trailing underscores
        """
        result = sanitize_command_id("My-Command_123")
        assert result == "my-command_123"

    def test_sanitize_command_id_with_special_characters(self):
        """
        Scenario: Sanitizing command ID with special characters

        Expected:
        - Special characters should be replaced with underscores
        - Multiple consecutive underscores should be collapsed
        - Leading/trailing underscores should be removed
        """
        result = sanitize_command_id("My@Command#123!@#$%")
        assert result == "my_command_123"

    def test_sanitize_command_id_empty_string(self):
        """
        Scenario: Sanitizing an empty command ID

        Expected:
        - Should return "unknown"
        """
        result = sanitize_command_id("")
        assert result == "unknown"

    def test_sanitize_command_id_none_input(self):
        """
        Scenario: Sanitizing None input

        Expected:
        - Should return "unknown"
        """
        result = sanitize_command_id(None)
        assert result == "unknown"

    def test_sanitize_command_id_only_special_characters(self):
        """
        Scenario: Sanitizing command ID with only special characters

        Expected:
        - Should return "unknown" after sanitization
        """
        result = sanitize_command_id("!@#$%^&*()")
        assert result == "unknown"

    def test_sanitize_command_id_length_limit(self):
        """
        Scenario: Sanitizing command ID that exceeds length limit

        Expected:
        - Should be truncated to 50 characters
        """
        long_id = "a" * 100
        result = sanitize_command_id(long_id)
        assert len(result) == 50
        assert result == "a" * 50

    def test_sanitize_command_id_multiple_underscores(self):
        """
        Scenario: Sanitizing command ID with multiple consecutive underscores

        Expected:
        - Multiple underscores should be collapsed to single underscore
        """
        result = sanitize_command_id("my___command____123")
        assert result == "my_command_123"

    def test_sanitize_command_id_leading_trailing_underscores(self):
        """
        Scenario: Sanitizing command ID with leading and trailing underscores

        Expected:
        - Leading and trailing underscores should be removed
        """
        result = sanitize_command_id("___my_command_123___")
        assert result == "my_command_123"


class TestFormatCommandOutput:
    """Test cases for format_command_output function."""

    def test_format_command_output_short_output(self):
        """
        Scenario: Formatting short output that doesn't exceed max_lines

        Expected:
        - Should return original output unchanged
        """
        output = "line1\nline2\nline3"
        result = format_command_output(output, max_lines=10)
        assert result == output

    def test_format_command_output_long_output(self):
        """
        Scenario: Formatting long output that exceeds max_lines

        Expected:
        - Should truncate to max_lines
        - Should add truncation indicator
        - Should show count of remaining lines
        """
        lines = [f"line{i}" for i in range(100)]
        output = "\n".join(lines)
        result = format_command_output(output, max_lines=10)

        result_lines = result.split("\n")
        assert len(result_lines) == 11  # 10 lines + truncation indicator
        assert result_lines[-1] == "... (90 more lines)"

    def test_format_command_output_empty_string(self):
        """
        Scenario: Formatting empty output

        Expected:
        - Should return empty string
        """
        result = format_command_output("")
        assert result == ""

    def test_format_command_output_none_input(self):
        """
        Scenario: Formatting None input

        Expected:
        - Should return empty string
        """
        result = format_command_output(None)
        assert result == ""

    def test_format_command_output_custom_max_lines(self):
        """
        Scenario: Formatting output with custom max_lines

        Expected:
        - Should respect custom max_lines parameter
        - Should show correct count of remaining lines
        """
        lines = [f"line{i}" for i in range(50)]
        output = "\n".join(lines)
        result = format_command_output(output, max_lines=5)

        result_lines = result.split("\n")
        assert len(result_lines) == 6  # 5 lines + truncation indicator
        assert result_lines[-1] == "... (45 more lines)"

    def test_format_command_output_exact_max_lines(self):
        """
        Scenario: Formatting output with exactly max_lines

        Expected:
        - Should return original output without truncation
        """
        lines = [f"line{i}" for i in range(5)]
        output = "\n".join(lines)
        result = format_command_output(output, max_lines=5)
        assert result == output
