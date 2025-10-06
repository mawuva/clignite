# mypy: ignore-errors

"""
Unit tests for the timing module.
"""

import time
from datetime import datetime

import pytest

from clignite.utils.timing import (
    Timer,
    format_duration,
    get_current_timestamp,
    measure_time,
    measure_time_context,
    parse_duration,
    sleep_with_progress,
)


class TestTimer:
    """Test cases for Timer class."""

    def test_timer_initialization(self):
        """
        Scenario: Initializing a new Timer instance

        Expected:
        - Timer should not be running
        - Duration should be None
        - is_running should be False
        - is_stopped should be False
        """
        timer = Timer()
        assert not timer.is_running
        assert timer.duration is None
        assert not timer.is_stopped

    def test_timer_start(self):
        """
        Scenario: Starting a timer

        Expected:
        - Timer should be running
        - is_running should be True
        - is_stopped should be False
        """
        timer = Timer()
        timer.start()
        assert timer.is_running
        assert not timer.is_stopped

    def test_timer_stop(self):
        """
        Scenario: Stopping a timer

        Expected:
        - Timer should not be running
        - Duration should be returned
        - is_running should be False
        - is_stopped should be True
        """
        timer = Timer()
        timer.start()
        time.sleep(0.01)  # Small delay to ensure duration > 0
        duration = timer.stop()

        assert duration > 0
        assert not timer.is_running
        assert timer.is_stopped
        assert timer.duration == duration

    def test_timer_stop_without_start(self):
        """
        Scenario: Stopping a timer that was never started

        Expected:
        - Should raise RuntimeError
        """
        timer = Timer()
        with pytest.raises(RuntimeError, match="Timer was not started"):
            timer.stop()

    def test_timer_reset(self):
        """
        Scenario: Resetting a timer

        Expected:
        - Timer should not be running
        - Duration should be None
        - is_running should be False
        - is_stopped should be False
        """
        timer = Timer()
        timer.start()
        timer.stop()
        timer.reset()

        assert not timer.is_running
        assert timer.duration is None
        assert not timer.is_stopped

    def test_timer_context_manager(self):
        """
        Scenario: Using timer as context manager

        Expected:
        - Timer should start automatically
        - Timer should stop automatically on exit
        - Duration should be available
        """
        with Timer() as timer:
            assert timer.is_running
            time.sleep(0.01)

        assert not timer.is_running
        assert timer.is_stopped
        assert timer.duration > 0

    def test_timer_string_representation_not_started(self):
        """
        Scenario: String representation of timer that was never started

        Expected:
        - Should return "Not started"
        """
        timer = Timer()
        assert str(timer) == "Not started"

    def test_timer_string_representation_running(self):
        """
        Scenario: String representation of running timer

        Expected:
        - Should return "Running" with duration
        """
        timer = Timer()
        timer.start()
        time.sleep(0.01)
        result = str(timer)
        assert "Running" in result
        assert "ms" in result or "s" in result

    def test_timer_string_representation_stopped(self):
        """
        Scenario: String representation of stopped timer

        Expected:
        - Should return formatted duration
        """
        timer = Timer()
        timer.start()
        time.sleep(0.01)
        timer.stop()
        result = str(timer)
        assert "ms" in result or "s" in result


class TestFormatDuration:
    """Test cases for format_duration function."""

    def test_format_duration_negative(self):
        """
        Scenario: Formatting negative duration

        Expected:
        - Should return "0ms"
        """
        result = format_duration(-1.0)
        assert result == "0ms"

    def test_format_duration_nanoseconds(self):
        """
        Scenario: Formatting very small duration in nanoseconds

        Expected:
        - Should return nanoseconds format
        """
        result = format_duration(0.0000005)  # 0.5 microseconds = 500 nanoseconds
        assert "ns" in result

    def test_format_duration_microseconds(self):
        """
        Scenario: Formatting small duration in microseconds

        Expected:
        - Should return microseconds format
        """
        result = format_duration(0.0001)  # 100 microseconds
        assert "μs" in result

    def test_format_duration_milliseconds(self):
        """
        Scenario: Formatting duration in milliseconds

        Expected:
        - Should return milliseconds format
        """
        result = format_duration(0.1)  # 100 milliseconds
        assert "ms" in result

    def test_format_duration_seconds(self):
        """
        Scenario: Formatting duration in seconds

        Expected:
        - Should return seconds format with 2 decimal places
        """
        result = format_duration(30.5)  # 30.5 seconds
        assert "s" in result
        assert "30.50" in result

    def test_format_duration_minutes(self):
        """
        Scenario: Formatting duration in minutes and seconds

        Expected:
        - Should return minutes and seconds format
        """
        result = format_duration(90.5)  # 1 minute 30.5 seconds
        assert "m" in result
        assert "s" in result

    def test_format_duration_hours(self):
        """
        Scenario: Formatting duration in hours, minutes and seconds

        Expected:
        - Should return hours, minutes and seconds format
        """
        result = format_duration(3661.5)  # 1 hour 1 minute 1.5 seconds
        assert "h" in result
        assert "m" in result
        assert "s" in result


class TestMeasureTime:
    """Test cases for measure_time decorator."""

    def test_measure_time_decorator(self):
        """
        Scenario: Using measure_time decorator on a function

        Expected:
        - Function should return (result, duration) tuple
        - Duration should be positive
        - Result should be the original function result
        """

        @measure_time
        def test_function():
            time.sleep(0.01)
            return "test_result"

        result, duration = test_function()
        assert result == "test_result"
        assert duration > 0

    def test_measure_time_decorator_with_args(self):
        """
        Scenario: Using measure_time decorator on function with arguments

        Expected:
        - Function should work with arguments
        - Should return (result, duration) tuple
        """

        @measure_time
        def test_function(x, y):
            time.sleep(0.01)
            return x + y

        result, duration = test_function(1, 2)
        assert result == 3
        assert duration > 0


class TestMeasureTimeContext:
    """Test cases for measure_time_context function."""

    def test_measure_time_context(self):
        """
        Scenario: Using measure_time_context as context manager

        Expected:
        - Should yield a Timer instance
        - Timer should be running inside context
        - Timer should be stopped after context
        """
        with measure_time_context() as timer:
            assert isinstance(timer, Timer)
            assert timer.is_running
            time.sleep(0.01)

        assert timer.is_stopped
        assert timer.duration > 0


class TestGetCurrentTimestamp:
    """Test cases for get_current_timestamp function."""

    def test_get_current_timestamp(self):
        """
        Scenario: Getting current timestamp

        Expected:
        - Should return ISO format timestamp
        - Should be a valid datetime string
        """
        timestamp = get_current_timestamp()
        assert isinstance(timestamp, str)
        # Should be able to parse as datetime
        datetime.fromisoformat(timestamp)


class TestParseDuration:
    """Test cases for parse_duration function."""

    def test_parse_duration_simple_number(self):
        """
        Scenario: Parsing simple number as seconds

        Expected:
        - Should return the number as seconds
        """
        assert parse_duration("5") == 5.0
        assert parse_duration("5.5") == 5.5

    def test_parse_duration_seconds(self):
        """
        Scenario: Parsing duration with seconds

        Expected:
        - Should return seconds value
        """
        assert parse_duration("30s") == 30.0
        assert parse_duration("30.5s") == 30.5

    def test_parse_duration_minutes(self):
        """
        Scenario: Parsing duration with minutes

        Expected:
        - Should return minutes converted to seconds
        """
        assert parse_duration("2m") == 120.0
        assert parse_duration("2.5m") == 150.0

    def test_parse_duration_hours(self):
        """
        Scenario: Parsing duration with hours

        Expected:
        - Should return hours converted to seconds
        """
        assert parse_duration("1h") == 3600.0
        assert parse_duration("1.5h") == 5400.0

    def test_parse_duration_complex(self):
        """
        Scenario: Parsing complex duration string

        Expected:
        - Should parse all components correctly
        """
        assert parse_duration("1h30m45s") == 3600 + 1800 + 45
        assert parse_duration("2h15m30.5s") == 7200 + 900 + 30.5

    def test_parse_duration_empty_string(self):
        """
        Scenario: Parsing empty duration string

        Expected:
        - Should return 0.0
        """
        assert parse_duration("") == 0.0
        assert parse_duration("   ") == 0.0

    def test_parse_duration_invalid_string(self):
        """
        Scenario: Parsing invalid duration string

        Expected:
        - Should raise ValueError
        """
        with pytest.raises(ValueError):
            parse_duration("invalid")

        with pytest.raises(ValueError):
            parse_duration("1h2m3s4x")  # Invalid unit

    def test_parse_duration_case_insensitive(self):
        """
        Scenario: Parsing duration string with different cases

        Expected:
        - Should be case insensitive
        """
        assert parse_duration("1H30M45S") == 3600 + 1800 + 45
        assert parse_duration("1h30M45s") == 3600 + 1800 + 45


class TestSleepWithProgress:
    """Test cases for sleep_with_progress function."""

    def test_sleep_with_progress_no_callback(self):
        """
        Scenario: Sleeping with progress but no callback

        Expected:
        - Should sleep for the specified duration
        - Should not raise any errors
        """
        start_time = time.time()
        sleep_with_progress(0.01)
        end_time = time.time()

        assert end_time - start_time >= 0.01

    def test_sleep_with_progress_with_callback(self):
        """
        Scenario: Sleeping with progress and callback

        Expected:
        - Should call callback with progress values
        - Progress should start at 0 and end at 1
        - Should sleep for the specified duration
        """
        progress_values = []

        def progress_callback(progress):
            progress_values.append(progress)

        start_time = time.time()
        sleep_with_progress(0.05, progress_callback)
        end_time = time.time()

        assert end_time - start_time >= 0.05
        assert len(progress_values) > 0
        assert progress_values[0] >= 0.0
        assert progress_values[-1] >= 1.0

    def test_sleep_with_progress_zero_duration(self):
        """
        Scenario: Sleeping with zero duration

        Expected:
        - Should return immediately
        - Should not call callback
        """
        callback_called = False

        def progress_callback(progress):
            nonlocal callback_called
            callback_called = True

        sleep_with_progress(0, progress_callback)
        assert not callback_called

    def test_sleep_with_progress_negative_duration(self):
        """
        Scenario: Sleeping with negative duration

        Expected:
        - Should return immediately
        - Should not call callback
        """
        callback_called = False

        def progress_callback(progress):
            nonlocal callback_called
            callback_called = True

        sleep_with_progress(-1, progress_callback)
        assert not callback_called
