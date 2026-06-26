"""Monitor pending alarms and trigger alerts when due."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from alarm import alert, clock


@dataclass
class PendingAlarm:
    """An alarm waiting to fire."""

    alarm_id: int
    fires_at: datetime
    label: str


def monitor_alarms(
    alarms: list[PendingAlarm],
    on_complete: Callable[[int], None] | None = None,
) -> None:
    """Watch pending alarms, ring when due, and remove completed ones.

    The *alarms* list is mutated in place. Monitoring continues until every
    alarm has fired or the user presses Ctrl+C.
    """
    if not alarms:
        print("No pending alarms.")
        return

    print(f"Monitoring {len(alarms)} alarm(s). Press Ctrl+C to stop.")

    try:
        while alarms:
            now = datetime.now()
            _ring_due_alarms(alarms, now, on_complete)

            if not alarms:
                break

            nearest = min(alarms, key=lambda alarm: alarm.fires_at)
            seconds = clock.seconds_until(nearest.fires_at, now)
            if seconds > 0:
                time.sleep(seconds)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


def _ring_due_alarms(
    alarms: list[PendingAlarm],
    now: datetime,
    on_complete: Callable[[int], None] | None,
) -> None:
    due = sorted(
        (alarm for alarm in alarms if alarm.fires_at <= now),
        key=lambda alarm: alarm.fires_at,
    )
    for alarm in due:
        alert.ring_until_dismissed(alarm.label)
        alarms.remove(alarm)
        if on_complete is not None:
            on_complete(alarm.alarm_id)
