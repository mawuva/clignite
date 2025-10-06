"""
Helper utilities for the CLI starter kit.

This module provides various helper functions that are used across
different components of the CLI starter kit.
"""

import re
import uuid
from datetime import datetime


def create_execution_id(prefix: str = "exec") -> str:
    """
    Create a unique execution ID.

    Args:
        prefix (str): Prefix for the execution ID.

    Returns:
        str: Unique execution ID.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"{prefix}_{timestamp}_{unique_id}"


def sanitize_command_id(command_id: str) -> str:
    """
    Sanitize a command ID to make it safe for use.

    Args:
        command_id (str): Command ID to sanitize.

    Returns:
        str: Sanitized command ID.
    """
    if not command_id:
        return "unknown"

    # Convert to lowercase and replace invalid characters
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", command_id.lower())

    # Remove multiple consecutive underscores
    sanitized = re.sub(r"_+", "_", sanitized)

    # Remove leading/trailing underscores
    sanitized = sanitized.strip("_")

    # Ensure it's not empty
    if not sanitized:
        sanitized = "unknown"

    # Limit length
    if len(sanitized) > 50:
        sanitized = sanitized[:50]

    return sanitized


def format_command_output(output: str, max_lines: int = 50) -> str:
    """
    Format command output for display.

    Args:
        output (str): Raw command output.
        max_lines (int): Maximum number of lines to show.

    Returns:
        str: Formatted output.
    """
    if not output:
        return ""

    lines = output.split("\n")

    if len(lines) <= max_lines:
        return output

    # Truncate and add indicator
    truncated = lines[:max_lines]
    truncated.append(f"... ({len(lines) - max_lines} more lines)")

    return "\n".join(truncated)
