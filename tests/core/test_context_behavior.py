# mypy: ignore-errors

"""
Behavior tests for ExecutionContext class - Behavior tests only.
"""

import os
import tempfile
from pathlib import Path

from clignite.core.context import ExecutionContext


class TestExecutionContextBusinessLogic:
    """Test cases for ExecutionContext business logic behavior."""

    def test_context_with_relative_paths(self):
        """
        Scenario: Creating context with relative paths

        Expected:
        - Should preserve relative paths as provided
        - Should create directory structure
        - Should work with nested relative paths
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            original_cwd = os.getcwd()
            try:
                # Change to temp directory
                os.chdir(temp_dir)

                # Create context with relative path
                context = ExecutionContext(working_directory="relative/path")

                # Should preserve relative path as provided
                assert context.working_directory == Path("relative/path")
                assert context.working_directory.exists()

            finally:
                # Restore original working directory
                os.chdir(original_cwd)

    def test_context_with_absolute_paths(self):
        """
        Scenario: Creating context with absolute paths

        Expected:
        - Should preserve absolute paths
        - Should create directory structure
        - Should work with complex absolute paths
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            absolute_path = Path(temp_dir) / "absolute" / "path"

            context = ExecutionContext(working_directory=str(absolute_path))

            # Should preserve absolute path
            assert context.working_directory == absolute_path
            assert context.working_directory.exists()
            assert context.working_directory.is_absolute()

    def test_context_environment_variable_behavior(self):
        """
        Scenario: Context environment variable behavior

        Expected:
        - Should handle empty environment variables
        - Should handle special characters in values
        - Should maintain case sensitivity
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Test empty values
            context.set_environment("EMPTY_VAR", "")
            assert context.get_environment("EMPTY_VAR") == ""
            assert context.get_environment("EMPTY_VAR", "default") == ""

            # Test special characters
            context.set_environment("SPECIAL_VAR", "value with spaces and !@#$%")
            assert (
                context.get_environment("SPECIAL_VAR") == "value with spaces and !@#$%"
            )

            # Test case sensitivity
            context.set_environment("CaseSensitive", "value1")
            context.set_environment("casesensitive", "value2")
            assert context.get_environment("CaseSensitive") == "value1"
            assert context.get_environment("casesensitive") == "value2"

    def test_context_metadata_type_behavior(self):
        """
        Scenario: Context metadata with different data types

        Expected:
        - Should handle various data types
        - Should preserve type information
        - Should handle nested structures
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Test different data types
            context.add_metadata("string_value", "hello")
            context.add_metadata("int_value", 42)
            context.add_metadata("float_value", 3.14)
            context.add_metadata("bool_value", True)
            context.add_metadata("list_value", [1, 2, 3])
            context.add_metadata("dict_value", {"nested": "value"})
            context.add_metadata("none_value", None)

            # Verify types are preserved
            assert isinstance(context.get_metadata("string_value"), str)
            assert isinstance(context.get_metadata("int_value"), int)
            assert isinstance(context.get_metadata("float_value"), float)
            assert isinstance(context.get_metadata("bool_value"), bool)
            assert isinstance(context.get_metadata("list_value"), list)
            assert isinstance(context.get_metadata("dict_value"), dict)
            assert context.get_metadata("none_value") is None

    def test_context_timeout_behavior(self):
        """
        Scenario: Context timeout behavior

        Expected:
        - Should handle None timeout (no timeout)
        - Should handle positive timeout values
        - Should handle zero timeout
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Test None timeout
            context1 = ExecutionContext(working_directory=temp_dir, timeout=None)
            assert context1.timeout is None

            # Test positive timeout
            context2 = ExecutionContext(working_directory=temp_dir, timeout=30.0)
            assert context2.timeout == 30.0

            # Test zero timeout
            context3 = ExecutionContext(working_directory=temp_dir, timeout=0.0)
            assert context3.timeout == 0.0

    def test_context_parallel_execution_behavior(self):
        """
        Scenario: Context parallel execution behavior

        Expected:
        - Should handle parallel execution settings
        - Should validate max_parallel values
        - Should maintain consistency between parallel and max_parallel
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Test parallel disabled
            context1 = ExecutionContext(
                working_directory=temp_dir, parallel=False, max_parallel=1
            )
            assert context1.parallel is False
            assert context1.max_parallel == 1

            # Test parallel enabled
            context2 = ExecutionContext(
                working_directory=temp_dir, parallel=True, max_parallel=8
            )
            assert context2.parallel is True
            assert context2.max_parallel == 8

            # Test high max_parallel
            context3 = ExecutionContext(
                working_directory=temp_dir, parallel=True, max_parallel=100
            )
            assert context3.parallel is True
            assert context3.max_parallel == 100


class TestExecutionContextErrorHandling:
    """Test cases for ExecutionContext error handling behavior."""

    def test_context_with_invalid_path_characters(self):
        """
        Scenario: Context with invalid path characters

        Expected:
        - Should handle invalid characters gracefully
        - Should create directory if possible
        - Should not raise exceptions for valid but unusual paths
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Test with path containing spaces and special characters
            unusual_path = Path(temp_dir) / "path with spaces" / "special-chars_123"

            context = ExecutionContext(working_directory=str(unusual_path))

            # Should create the directory
            assert context.working_directory == unusual_path
            assert context.working_directory.exists()

    def test_context_metadata_key_behavior(self):
        """
        Scenario: Context metadata key behavior

        Expected:
        - Should handle various key types
        - Should convert non-string keys to strings
        - Should handle empty keys
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Test with different key types
            context.add_metadata("string_key", "value1")
            context.add_metadata(123, "value2")  # Numeric key
            context.add_metadata("", "empty_key_value")  # Empty key

            # Verify all keys work
            assert context.get_metadata("string_key") == "value1"
            assert context.get_metadata(123) == "value2"
            assert context.get_metadata("") == "empty_key_value"

    def test_context_environment_key_behavior(self):
        """
        Scenario: Context environment key behavior

        Expected:
        - Should handle various environment variable names
        - Should maintain case sensitivity
        - Should handle special characters in keys
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Test with different environment variable names
            context.set_environment("NORMAL_VAR", "value1")
            context.set_environment("VAR_WITH_UNDERSCORES", "value2")
            context.set_environment("VAR-WITH-HYPHENS", "value3")
            context.set_environment("VAR123", "value4")

            # Verify all variables work
            assert context.get_environment("NORMAL_VAR") == "value1"
            assert context.get_environment("VAR_WITH_UNDERSCORES") == "value2"
            assert context.get_environment("VAR-WITH-HYPHENS") == "value3"
            assert context.get_environment("VAR123") == "value4"


class TestExecutionContextWorkflowBehavior:
    """Test cases for ExecutionContext workflow behavior."""

    def test_context_workflow_simulation(self):
        """
        Scenario: Simulating a complete workflow with context

        Expected:
        - Should support typical CLI workflow operations
        - Should maintain state throughout workflow
        - Should allow configuration changes during workflow
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Initialize context
            context = ExecutionContext(working_directory=temp_dir)

            # Simulate workflow steps
            # Step 1: Set up environment
            context.set_environment("WORKFLOW_STEP", "1")
            context.add_metadata("workflow_status", "initialized")

            # Step 2: Configure execution
            context.verbose = True
            context.timeout = 60.0
            context.add_metadata("workflow_status", "configured")

            # Step 3: Add more environment variables
            context.set_environment("EXECUTION_MODE", "production")
            context.add_metadata("workflow_status", "ready")

            # Step 4: Simulate execution
            context.add_metadata("execution_count", 1)
            context.add_metadata("workflow_status", "executing")

            # Verify workflow state
            assert context.get_environment("WORKFLOW_STEP") == "1"
            assert context.get_environment("EXECUTION_MODE") == "production"
            assert context.get_metadata("workflow_status") == "executing"
            assert context.get_metadata("execution_count") == 1
            assert context.verbose is True
            assert context.timeout == 60.0

    def test_context_copy_workflow_behavior(self):
        """
        Scenario: Using context copy in workflow

        Expected:
        - Should allow branching workflows
        - Should maintain independent state
        - Should support parallel workflow execution
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Initialize base context
            base_context = ExecutionContext(working_directory=temp_dir)
            base_context.set_environment("BASE_VAR", "base_value")
            base_context.add_metadata("workflow_type", "base")

            # Create branch contexts
            branch1 = base_context.copy()
            branch2 = base_context.copy()

            # Configure branch1
            branch1.set_environment("BRANCH1_VAR", "branch1_value")
            branch1.add_metadata("workflow_type", "branch1")
            branch1.verbose = True

            # Configure branch2
            branch2.set_environment("BRANCH2_VAR", "branch2_value")
            branch2.add_metadata("workflow_type", "branch2")
            branch2.dry_run = True

            # Verify independent state
            assert base_context.get_environment("BASE_VAR") == "base_value"
            assert "BRANCH1_VAR" not in base_context.environment
            assert "BRANCH2_VAR" not in base_context.environment

            assert branch1.get_environment("BASE_VAR") == "base_value"
            assert branch1.get_environment("BRANCH1_VAR") == "branch1_value"
            assert branch1.get_metadata("workflow_type") == "branch1"
            assert branch1.verbose is True

            assert branch2.get_environment("BASE_VAR") == "base_value"
            assert branch2.get_environment("BRANCH2_VAR") == "branch2_value"
            assert branch2.get_metadata("workflow_type") == "branch2"
            assert branch2.dry_run is True
