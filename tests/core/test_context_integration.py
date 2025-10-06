# mypy: ignore-errors

"""
Integration tests for ExecutionContext class - Integration tests only.
"""

import tempfile
from pathlib import Path

from clignite.core.context import ExecutionContext


class TestExecutionContextCopy:
    """Test cases for ExecutionContext copy functionality."""

    def test_copy_creates_independent_instance(self):
        """
        Scenario: Copying ExecutionContext creates independent instance

        Expected:
        - Should create a new instance
        - Should have same values but different object identity
        - Should not share references with original
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            original = ExecutionContext(
                working_directory=temp_dir,
                environment={"VAR1": "value1"},
                timeout=30.0,
                verbose=True,
                metadata={"key1": "value1"},
            )

            copied = original.copy()

            # Should be different objects
            assert copied is not original

            # Should have same values
            assert copied.working_directory == original.working_directory
            assert copied.environment == original.environment
            assert copied.timeout == original.timeout
            assert copied.verbose == original.verbose
            assert copied.metadata == original.metadata

    def test_copy_environment_independence(self):
        """
        Scenario: Modifying environment in copy doesn't affect original

        Expected:
        - Changes to copy's environment should not affect original
        - Changes to original's environment should not affect copy
        - Both should maintain independent environment dictionaries
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            original = ExecutionContext(working_directory=temp_dir)
            original.set_environment("ORIGINAL_VAR", "original_value")

            copied = original.copy()
            copied.set_environment("COPY_VAR", "copy_value")

            # Original should not have copy's variable
            assert "COPY_VAR" not in original.environment
            assert original.get_environment("ORIGINAL_VAR") == "original_value"

            # Copy should have both variables
            assert copied.get_environment("ORIGINAL_VAR") == "original_value"
            assert copied.get_environment("COPY_VAR") == "copy_value"

            # Modify original, copy should be unaffected
            original.set_environment("ORIGINAL_VAR", "modified_value")
            assert copied.get_environment("ORIGINAL_VAR") == "original_value"

    def test_copy_metadata_independence(self):
        """
        Scenario: Modifying metadata in copy doesn't affect original

        Expected:
        - Changes to copy's metadata should not affect original
        - Changes to original's metadata should not affect copy
        - Both should maintain independent metadata dictionaries
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            original = ExecutionContext(working_directory=temp_dir)
            original.add_metadata("original_key", "original_value")

            copied = original.copy()
            copied.add_metadata("copy_key", "copy_value")

            # Original should not have copy's metadata
            assert "copy_key" not in original.metadata
            assert original.get_metadata("original_key") == "original_value"

            # Copy should have both metadata
            assert copied.get_metadata("original_key") == "original_value"
            assert copied.get_metadata("copy_key") == "copy_value"

            # Modify original, copy should be unaffected
            original.add_metadata("original_key", "modified_value")
            assert copied.get_metadata("original_key") == "original_value"

    def test_copy_preserves_all_attributes(self):
        """
        Scenario: Copy preserves all attributes correctly

        Expected:
        - All attributes should be copied
        - Complex data structures should be independent
        - Nested modifications should not affect original
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            original = ExecutionContext(
                working_directory=temp_dir,
                environment={"VAR1": "value1", "VAR2": "value2"},
                timeout=30.0,
                verbose=True,
                dry_run=True,
                parallel=True,
                max_parallel=8,
                metadata={"key1": "value1", "key2": [1, 2, 3]},
            )

            copied = original.copy()

            # Test all attributes are preserved
            assert copied.working_directory == original.working_directory
            assert copied.environment == original.environment
            assert copied.timeout == original.timeout
            assert copied.verbose == original.verbose
            assert copied.dry_run == original.dry_run
            assert copied.parallel == original.parallel
            assert copied.max_parallel == original.max_parallel
            assert copied.metadata == original.metadata
            assert copied.created_at == original.created_at


class TestExecutionContextPostInit:
    """Test cases for ExecutionContext post-initialization behavior."""

    def test_post_init_string_to_path_conversion(self):
        """
        Scenario: Post-init converts string working directory to Path

        Expected:
        - String path should be converted to Path object
        - Path object should remain unchanged
        - Directory should be created if it doesn't exist
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            # Test with string path
            context = ExecutionContext(working_directory=temp_dir)
            assert isinstance(context.working_directory, Path)
            assert context.working_directory == Path(temp_dir)

            # Test with Path object (should remain unchanged)
            path_obj = Path(temp_dir) / "subdir"
            context2 = ExecutionContext(working_directory=path_obj)
            assert context2.working_directory == path_obj

    def test_post_init_creates_missing_directory(self):
        """
        Scenario: Post-init creates directory if it doesn't exist

        Expected:
        - Should create the directory structure
        - Should not raise an error
        - Should work with nested paths
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            new_dir = Path(temp_dir) / "new" / "nested" / "directory"

            # Directory shouldn't exist initially
            assert not new_dir.exists()

            context = ExecutionContext(working_directory=str(new_dir))

            # Directory should be created
            assert new_dir.exists()
            assert context.working_directory == new_dir

    def test_post_init_with_existing_directory(self):
        """
        Scenario: Post-init with existing directory

        Expected:
        - Should not raise an error
        - Should use existing directory
        - Should not modify existing directory
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            existing_dir = Path(temp_dir) / "existing"
            existing_dir.mkdir()

            # Directory should exist
            assert existing_dir.exists()

            context = ExecutionContext(working_directory=str(existing_dir))

            # Should use existing directory
            assert context.working_directory == existing_dir
            assert existing_dir.exists()


class TestExecutionContextStateConsistency:
    """Test cases for ExecutionContext state consistency."""

    def test_context_state_after_multiple_operations(self):
        """
        Scenario: Context state remains consistent after multiple operations

        Expected:
        - All operations should work correctly
        - State should remain consistent
        - No side effects between operations
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Add metadata
            context.add_metadata("key1", "value1")
            context.add_metadata("key2", 42)

            # Set environment
            context.set_environment("VAR1", "value1")
            context.set_environment("VAR2", "value2")

            # Verify all operations worked
            assert context.get_metadata("key1") == "value1"
            assert context.get_metadata("key2") == 42
            assert context.get_environment("VAR1") == "value1"
            assert context.get_environment("VAR2") == "value2"

            # Verify state is consistent
            assert len(context.metadata) == 2
            assert len(context.environment) == 2
            assert context.working_directory == Path(temp_dir)

    def test_context_copy_after_modifications(self):
        """
        Scenario: Copying context after modifications preserves state

        Expected:
        - Copy should include all modifications
        - Original and copy should be independent
        - Both should maintain correct state
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            context = ExecutionContext(working_directory=temp_dir)

            # Make modifications
            context.add_metadata("key1", "value1")
            context.set_environment("VAR1", "value1")
            context.verbose = True
            context.dry_run = True

            # Copy after modifications
            copied = context.copy()

            # Both should have same state
            assert copied.get_metadata("key1") == context.get_metadata("key1")
            assert copied.get_environment("VAR1") == context.get_environment("VAR1")
            assert copied.verbose == context.verbose
            assert copied.dry_run == context.dry_run

            # But should be independent
            context.add_metadata("key2", "value2")
            assert "key2" not in copied.metadata
