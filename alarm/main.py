"""Orchestrates the alarm flow: parse → dispatch → coordinate."""

from __future__ import annotations

import sys
from datetime import datetime

from alarm import cli, clock, storage


def run(argv: list[str] | None = None) -> int:
    """Application entry point."""
    args = cli.parse_args(argv)

    handlers = {
        "add": _handle_add,
        "list": _handle_list,
        "delete": _handle_delete,
        "run": _handle_run,
    }

    try:
        return handlers[args.command](args)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


def _handle_add(args) -> int:
    fires_at = clock.time_to_datetime(args.time)
    record = storage.add(args.time)
    countdown = clock.format_countdown(clock.seconds_until(fires_at))
    print(
        f"Alarm #{record['id']} added for {args.time} "
        f"({fires_at:%Y-%m-%d %H:%M}, rings in {countdown})"
    )
    return 0


def _handle_list(_args) -> int:
    alarms = storage.list_alarms()
    if not alarms:
        print("No alarms set.")
        return 0

    now = datetime.now()
    print(f"{'ID':<4} {'TIME':<6} {'NEXT RING':<20} {'IN'}")
    print("-" * 44)
    for alarm in alarms:
        fires_at = clock.time_to_datetime(str(alarm["time"]), now)
        countdown = clock.format_countdown(clock.seconds_until(fires_at, now))
        next_ring = fires_at.strftime("%Y-%m-%d %H:%M")
        print(f"{alarm['id']:<4} {alarm['time']:<6} {next_ring:<20} {countdown}")
    return 0


def _handle_delete(args) -> int:
    if storage.delete(args.alarm_id):
        print(f"Alarm #{args.alarm_id} deleted.")
        return 0
    print(f"Error: Alarm #{args.alarm_id} not found.", file=sys.stderr)
    return 1


def _handle_run(_args) -> int:
    from alarm import runner

    now = datetime.now()
    records = storage.list_alarms()
    pending = [
        runner.PendingAlarm(
            alarm_id=int(record["id"]),
            fires_at=clock.time_to_datetime(str(record["time"]), now),
            label=str(record["time"]),
        )
        for record in records
    ]
    runner.monitor_alarms(pending, on_complete=storage.delete)
    return 0
