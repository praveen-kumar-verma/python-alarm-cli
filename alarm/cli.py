"""Command-line argument parsing."""

import argparse
from argparse import Namespace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alarm",
        description="A simple CLI alarm clock.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new alarm")
    add_parser.add_argument(
        "time",
        help="Alarm time (e.g. 07:30 or 7:30 AM)",
    )

    subparsers.add_parser("list", help="List all alarms")

    delete_parser = subparsers.add_parser("delete", help="Delete an alarm")
    delete_parser.add_argument(
        "alarm_id",
        type=int,
        help="ID of the alarm to delete",
    )

    subparsers.add_parser("run", help="Start the alarm clock and wait for alarms")

    return parser


def parse_args(argv: list[str] | None = None) -> Namespace:
    """Parse CLI arguments and return them for main.py to handle."""
    parser = build_parser()
    return parser.parse_args(argv)
