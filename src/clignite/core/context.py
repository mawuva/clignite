"""
Execution context for the CLI starter kit.

This module provides the ExecutionContext class that holds all the
configuration and state needed for command execution.
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class ExecutionContext:
    """
    Context for command execution.

    This class holds all the configuration, state, and metadata needed
    for executing commands in the CLI starter kit.

    Attributes:
        working_directory (Path): Directory where commands should be executed.
        environment (Dict[str, str]): Environment variables for command execution.
        timeout (Optional[float]): Timeout for command execution in seconds.
        verbose (bool): Whether to show verbose output.
        dry_run (bool): Whether to simulate execution without actually running commands.
        parallel (bool): Whether to allow parallel execution.
        max_parallel (int): Maximum number of parallel executions.
        metadata (Dict[str, Any]): Additional metadata for the execution.
        created_at (datetime): When this context was created.
    """

    working_directory: Path
    environment: Dict[str, str] = field(default_factory=dict)
    timeout: Optional[float] = None
    verbose: bool = False
    dry_run: bool = False
    parallel: bool = False
    max_parallel: int = 4
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        """Post-initialization processing."""
        if isinstance(self.working_directory, str):
            self.working_directory = Path(self.working_directory)

        # Ensure working directory exists
        self.working_directory.mkdir(parents=True, exist_ok=True)

    def add_metadata(self, key: str, value: Any) -> None:
        """
        Add metadata to the context.

        Args:
            key (str): Metadata key.
            value (Any): Metadata value.
        """
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """
        Get metadata from the context.

        Args:
            key (str): Metadata key.
            default (Any): Default value if key not found.

        Returns:
            Any: Metadata value or default.
        """
        return self.metadata.get(key, default)

    def set_environment(self, key: str, value: str) -> None:
        """
        Set an environment variable.

        Args:
            key (str): Environment variable name.
            value (str): Environment variable value.
        """
        self.environment[key] = value

    def get_environment(self, key: str, default: str = "") -> str:
        """
        Get an environment variable.

        Args:
            key (str): Environment variable name.
            default (str): Default value if not found.

        Returns:
            str: Environment variable value or default.
        """
        return self.environment.get(key, default)

    def copy(self) -> "ExecutionContext":
        """
        Create a copy of this context.

        Returns:
            ExecutionContext: A copy of this context.
        """
        return ExecutionContext(
            working_directory=self.working_directory,
            environment=self.environment.copy(),
            timeout=self.timeout,
            verbose=self.verbose,
            dry_run=self.dry_run,
            parallel=self.parallel,
            max_parallel=self.max_parallel,
            metadata=self.metadata.copy(),
            created_at=self.created_at,
        )

    def __str__(self) -> str:
        """String representation of the context."""
        return f"ExecutionContext(workdir={self.working_directory}, verbose={self.verbose}, dry_run={self.dry_run})"

    def __repr__(self) -> str:
        """Detailed string representation of the context."""
        return (
            f"ExecutionContext("
            f"working_directory={self.working_directory!r}, "
            f"environment={len(self.environment)} vars, "
            f"timeout={self.timeout}, "
            f"verbose={self.verbose}, "
            f"dry_run={self.dry_run}, "
            f"parallel={self.parallel}, "
            f"max_parallel={self.max_parallel}"
            f")"
        )
