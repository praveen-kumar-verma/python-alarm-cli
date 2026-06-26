# CLI Alarm Clock

A simple Python command-line alarm clock. Set alarms by time, list them, delete them, and run a monitor that rings when each alarm is due.

## Requirements

- Python 3.10+
- Optional: [simpleaudio](https://pypi.org/project/simpleaudio/) for cross-platform WAV playback

If `simpleaudio` is not installed, the app falls back to system audio:

- **Windows** — `winsound` (stdlib)
- **macOS** — `afplay`
- **Linux** — `aplay` or `paplay`

## Installation

Clone or download this project, then from the project root:

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt   # optional; see note below
```

**Note on `simpleaudio`:** Prebuilt wheels are available for Python 3.10–3.12. On newer Python versions (e.g. 3.13+) or without Microsoft C++ Build Tools on Windows, `pip install simpleaudio` may fail. The app still works using the system audio fallback above.

## Usage

Run all commands from the project root:

```bash
python -m alarm <command>
```

### Add an alarm

```bash
python -m alarm add 07:30
python -m alarm add 22:15
```

Times must be in `HH:MM` format (24-hour). If the time has already passed today, the alarm is scheduled for tomorrow.

### List alarms

```bash
python -m alarm list
```

Shows each alarm's ID, time, next ring date, and countdown.

### Delete an alarm

```bash
python -m alarm delete 1
```

### Run the alarm monitor

```bash
python -m alarm run
```

Starts monitoring all saved alarms. When an alarm fires:

1. The alarm sound loops continuously
2. The alarm time is shown on screen
3. Press **Enter** to dismiss
4. Completed alarms are removed automatically

Press **Ctrl+C** to stop monitoring without deleting pending alarms.

## Example session

```bash
python -m alarm add 07:30
# Alarm #1 added for 07:30 (2026-06-28 07:30, rings in 08:12:34)

python -m alarm add 22:00
python -m alarm list

python -m alarm run
# Monitoring 2 alarm(s). Press Ctrl+C to stop.
```

## Data storage

Alarms are saved to:

```
~/.cli-alarm-clock/alarms.json
```

Each entry stores an `id` and `time` (`HH:MM`). Fire times are calculated when you list or run alarms.

## Project structure

```
cli-alarm-clock/
├── alarm/
│   ├── __main__.py    # Entry point (python -m alarm)
│   ├── main.py        # Command dispatch and coordination
│   ├── cli.py         # Argument parsing
│   ├── clock.py       # Time parsing and scheduling
│   ├── storage.py     # JSON persistence
│   ├── runner.py      # Alarm monitoring loop
│   ├── alert.py       # Sound playback and dismiss
│   └── assets/
│       └── alarm.wav  # Bundled alarm sound
├── tests/
│   └── test_clock.py
└── requirements.txt
```

## Module responsibilities

| Module    | Role                                      |
|-----------|-------------------------------------------|
| `cli.py`  | Parse `add`, `list`, `delete`, `run`      |
| `clock.py`| Validate times, compute next alarm        |
| `storage.py` | Save and load alarms from JSON       |
| `runner.py`  | Wait for alarms, trigger alerts      |
| `alert.py`   | Loop alarm sound until dismissed     |
| `main.py`    | Wire everything together             |

## License

MIT (or your preferred license)
