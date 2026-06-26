"""Persist alarms to a JSON file."""

from __future__ import annotations

import json
from pathlib import Path

_STORE_PATH = Path.home() / ".cli-alarm-clock" / "alarms.json"


def list_alarms() -> list[dict[str, int | str]]:
    """Return all stored alarms sorted by id."""
    return sorted(_load(), key=lambda alarm: alarm["id"])


def add(time_str: str) -> dict[str, int | str]:
    """Append an alarm and return the new record."""
    alarms = _load()
    alarm_id = max((alarm["id"] for alarm in alarms), default=0) + 1
    record = {"id": alarm_id, "time": time_str}
    alarms.append(record)
    _save(alarms)
    return record


def delete(alarm_id: int) -> bool:
    """Remove an alarm by id. Returns True if it existed."""
    alarms = _load()
    updated = [alarm for alarm in alarms if alarm["id"] != alarm_id]
    if len(updated) == len(alarms):
        return False
    _save(updated)
    return True


def _load() -> list[dict[str, int | str]]:
    if not _STORE_PATH.is_file():
        return []
    return json.loads(_STORE_PATH.read_text(encoding="utf-8"))


def _save(alarms: list[dict[str, int | str]]) -> None:
    _STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    _STORE_PATH.write_text(json.dumps(alarms, indent=2), encoding="utf-8")
