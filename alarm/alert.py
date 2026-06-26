"""Alarm ringing and dismiss handling."""

from __future__ import annotations

import shutil
import subprocess
import sys
import threading
from pathlib import Path

_DEFAULT_SOUND = Path(__file__).resolve().parent / "assets" / "alarm.wav"


def default_sound_path() -> Path:
    """Return the path to the bundled alarm sound file."""
    return _DEFAULT_SOUND


def ring_until_dismissed(label: str, sound_path: Path | None = None) -> None:
    """Play alarm sound in a loop until the user presses Enter.

    Uses simpleaudio when installed; otherwise falls back to system audio.
    """
    path = sound_path or _DEFAULT_SOUND
    if not path.is_file():
        raise FileNotFoundError(f"Alarm sound not found: {path}")

    stop_event = threading.Event()
    _print_ringing_banner(label)

    player = threading.Thread(
        target=_playback_loop,
        args=(path, stop_event),
        daemon=True,
    )
    player.start()

    try:
        input()
    finally:
        stop_event.set()
        _stop_playback()
        player.join(timeout=2.0)


def _playback_loop(path: Path, stop_event: threading.Event) -> None:
    if _simpleaudio_available():
        _loop_simpleaudio(path, stop_event)
    else:
        _loop_system(path, stop_event)


def _simpleaudio_available() -> bool:
    try:
        import simpleaudio  # noqa: F401
    except ImportError:
        return False
    return True


def _loop_simpleaudio(path: Path, stop_event: threading.Event) -> None:
    import simpleaudio as sa

    wave_obj = sa.WaveObject.from_wave_file(str(path))
    state: dict[str, object] = {"play_obj": None}

    while not stop_event.is_set():
        play_obj = wave_obj.play()
        state["play_obj"] = play_obj
        while play_obj.is_playing() and not stop_event.is_set():
            stop_event.wait(timeout=0.1)
        if stop_event.is_set() and play_obj.is_playing():
            play_obj.stop()
            break


def _loop_system(path: Path, stop_event: threading.Event) -> None:
    if sys.platform == "win32":
        _loop_winsound(path, stop_event)
    else:
        _loop_unix(path, stop_event)


def _loop_winsound(path: Path, stop_event: threading.Event) -> None:
    import winsound

    flags = winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP
    winsound.PlaySound(str(path), flags)
    stop_event.wait()
    winsound.PlaySound(None, winsound.SND_PURGE)


def _loop_unix(path: Path, stop_event: threading.Event) -> None:
    if sys.platform == "darwin":
        command = ["afplay", str(path)]
    else:
        player = shutil.which("aplay") or shutil.which("paplay")
        if player is None:
            raise RuntimeError(
                "No audio backend found. Install simpleaudio "
                "(pip install simpleaudio) or aplay/paplay."
            )
        command = [player, str(path)]

    while not stop_event.is_set():
        process = subprocess.Popen(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        while process.poll() is None and not stop_event.is_set():
            stop_event.wait(timeout=0.1)
        if stop_event.is_set() and process.poll() is None:
            process.terminate()
            process.wait(timeout=1)


def _stop_playback() -> None:
    if not _simpleaudio_available():
        if sys.platform == "win32":
            import winsound

            winsound.PlaySound(None, winsound.SND_PURGE)
        return

    import simpleaudio as sa

    sa.stop_all()


def _print_ringing_banner(label: str) -> None:
    line = "=" * 44
    print()
    print(line)
    print(f"  ALARM: {label}")
    print(line)
    print("Press Enter to dismiss...")
    print()
