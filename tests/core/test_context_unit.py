# mypy: ignore-errors

"""
Unit tests for ExecutionContext class - Unit tests only.
"""

import tempfile
from datetime import datetime
from pathlib import Path

from clignite.core.context import ExecutionContext


class TestExecutionContextInitialization:
    """Test cases for ExecutionContext initialization."""

    def test_initialization_with_defaults(self):
        """
        Scenario: Creating ExecutionContext with minimal parameters

        Expected:
        - Should use default values for optional parameters
        - Should convert string path to Path object
        - Should create working directory if it doesn't exist
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            assert isinstance(context.working_directory, Path)
            assert context.environment == {}
            assert context.timeout is None
            assert context.verbose is False
            assert context.dry_run is False
            assert context.parallel is False
            assert context.max_parallel == 4
            assert context.metadata == {}
            assert isinstance(context.created_at, datetime)

    def test_initialization_with_custom_values(self):
        """
        Scenario: Creating ExecutionContext with custom parameters

        Expected:
        - Should use provided values
        - Should convert string path to Path object
        - Should preserve all custom values
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            custom_env = {"VAR1": "value1", "VAR2": "value2"}
            custom_metadata = {"key1": "value1", "key2": 123}

            context = ExecutionContext(
                working_directory=temp_dir,
                environment=custom_env,
                timeout=30.0,
                verbose=True,
                dry_run=True,
                parallel=True,
                max_parallel=8,
                metadata=custom_metadata,
            )

            assert context.working_directory == Path(temp_dir)
            assert context.environment == custom_env
            assert context.timeout == 30.0
            assert context.verbose is True
            assert context.dry_run is True
            assert context.parallel is True
            assert context.max_parallel == 8
            assert context.metadata == custom_metadata

    def test_initialization_string_path_conversion(self):
        """
        Scenario: Creating ExecutionContext with string path

        Expected:
        - Should convert string to Path object
        - Should work with relative and absolute paths
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Test with string path
            context = ExecutionContext(working_directory=temp_dir)
            assert isinstance(context.working_directory, Path)
            assert context.working_directory == Path(temp_dir)

    def test_initialization_creates_directory(self):
        """
        Scenario: Creating ExecutionContext with non-existent directory

        Expected:
        - Should create the directory automatically
        - Should not raise an error
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            new_dir = Path(temp_dir) / "new_subdirectory"

            # Directory shouldn't exist initially
            assert not new_dir.exists()

            context = ExecutionContext(working_directory=str(new_dir))

            # Directory should be created
            assert new_dir.exists()
            assert context.working_directory == new_dir


class TestExecutionContextMetadata:
    """Test cases for ExecutionContext metadata methods."""

    def test_add_metadata(self):
        """
        Scenario: Adding metadata to context

        Expected:
        - Should store the key-value pair
        - Should overwrite existing keys
        - Should accept any type of value
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Add string metadata
            context.add_metadata("string_key", "string_value")
            assert context.metadata["string_key"] == "string_value"

            # Add numeric metadata
            context.add_metadata("number_key", 42)
            assert context.metadata["number_key"] == 42

            # Add list metadata
            context.add_metadata("list_key", [1, 2, 3])
            assert context.metadata["list_key"] == [1, 2, 3]

            # Overwrite existing key
            context.add_metadata("string_key", "new_value")
            assert context.metadata["string_key"] == "new_value"

    def test_get_metadata_existing_key(self):
        """
        Scenario: Getting metadata with existing key

        Expected:
        - Should return the stored value
        - Should not use default value
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            context.add_metadata("test_key", "test_value")

            result = context.get_metadata("test_key", "default_value")
            assert result == "test_value"

    def test_get_metadata_missing_key_with_default(self):
        """
        Scenario: Getting metadata with missing key and default value

        Expected:
        - Should return the default value
        - Should not modify metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            result = context.get_metadata("missing_key", "default_value")
            assert result == "default_value"
            assert "missing_key" not in context.metadata

    def test_get_metadata_missing_key_without_default(self):
        """
        Scenario: Getting metadata with missing key and no default

        Expected:
        - Should return None
        - Should not modify metadata
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            result = context.get_metadata("missing_key")
            assert result is None
            assert "missing_key" not in context.metadata


class TestExecutionContextEnvironment:
    """Test cases for ExecutionContext environment methods."""

    def test_set_environment(self):
        """
        Scenario: Setting environment variables

        Expected:
        - Should store the key-value pair
        - Should overwrite existing variables
        - Should only accept string values
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Set environment variable
            context.set_environment("TEST_VAR", "test_value")
            assert context.environment["TEST_VAR"] == "test_value"

            # Overwrite existing variable
            context.set_environment("TEST_VAR", "new_value")
            assert context.environment["TEST_VAR"] == "new_value"

    def test_get_environment_existing_variable(self):
        """
        Scenario: Getting environment variable that exists

        Expected:
        - Should return the stored value
        - Should not use default value
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)
            context.set_environment("TEST_VAR", "test_value")

            result = context.get_environment("TEST_VAR", "default_value")
            assert result == "test_value"

    def test_get_environment_missing_variable_with_default(self):
        """
        Scenario: Getting environment variable that doesn't exist with default

        Expected:
        - Should return the default value
        - Should not modify environment
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            result = context.get_environment("MISSING_VAR", "default_value")
            assert result == "default_value"
            assert "MISSING_VAR" not in context.environment

    def test_get_environment_missing_variable_without_default(self):
        """
        Scenario: Getting environment variable that doesn't exist without default

        Expected:
        - Should return empty string
        - Should not modify environment
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            result = context.get_environment("MISSING_VAR")
            assert result == ""
            assert "MISSING_VAR" not in context.environment


class TestExecutionContextStringRepresentations:
    """Test cases for ExecutionContext string representations."""

    def test_str_representation(self):
        """
        Scenario: String representation of ExecutionContext

        Expected:
        - Should include working directory
        - Should include verbose flag
        - Should include dry_run flag
        - Should be concise and readable
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(
                working_directory=temp_dir, verbose=True, dry_run=True
            )

            result = str(context)
            assert "ExecutionContext" in result
            assert str(context.working_directory) in result
            assert "verbose=True" in result
            assert "dry_run=True" in result

    def test_repr_representation(self):
        """
        Scenario: Detailed representation of ExecutionContext

        Expected:
        - Should include all important attributes
        - Should show environment variable count
        - Should be detailed and informative
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(
                working_directory=temp_dir,
                environment={"VAR1": "value1", "VAR2": "value2"},
                timeout=30.0,
                verbose=True,
                dry_run=True,
                parallel=True,
                max_parallel=8,
            )

            result = repr(context)
            assert "ExecutionContext" in result
            assert "working_directory=" in result
            assert "environment=2 vars" in result
            assert "timeout=30.0" in result
            assert "verbose=True" in result
            assert "dry_run=True" in result
            assert "parallel=True" in result
            assert "max_parallel=8" in result
