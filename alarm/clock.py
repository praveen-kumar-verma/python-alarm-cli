"""Pure time logic: parsing, scheduling, and countdown formatting."""

import re
from datetime import datetime, timedelta

_TIME_PATTERN = re.compile(r"^(\d{1,2}):(\d{2})$")


def parse_time(time_str: str) -> tuple[int, int]:
    """Parse and validate a time string in HH:MM format.

    Accepts one- or two-digit hours (e.g. ``7:30`` or ``07:30``).

    Raises:
        ValueError: If the string is not valid HH:MM or out of range.
    """
    match = _TIME_PATTERN.match(time_str.strip())
    if not match:
        raise ValueError(f"Invalid time format: {time_str!r}. Expected HH:MM (e.g. 07:30).")

    hour = int(match.group(1))
    minute = int(match.group(2))

    if hour > 23:
        raise ValueError(f"Hour must be between 00 and 23, got {hour:02d}.")
    if minute > 59:
        raise ValueError(f"Minute must be between 00 and 59, got {minute:02d}.")

    return hour, minute


def next_alarm(now: datetime, hour: int, minute: int) -> datetime:
    """Return the next datetime when the alarm should fire.

    Uses today's date if the time is still ahead; otherwise schedules tomorrow.
    """
    alarm = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if alarm < now:
        alarm += timedelta(days=1)
    return alarm


def time_to_datetime(time_str: str, now: datetime | None = None) -> datetime:
    """Convert a validated HH:MM string into the next alarm datetime."""
    hour, minute = parse_time(time_str)
    return next_alarm(now or datetime.now(), hour, minute)


def seconds_until(target: datetime, now: datetime | None = None) -> int:
    """Return whole seconds remaining until target (never negative)."""
    remaining = (target - (now or datetime.now())).total_seconds()
    return max(0, int(remaining))


def format_countdown(seconds: int) -> str:
    """Format seconds as HH:MM:SS."""
    total = max(0, seconds)
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
