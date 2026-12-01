import argparse
from collections.abc import Callable, Sequence
from pathlib import Path
import sys

from .errors import GradebookError
from .models import TraineeRecord
from .parsing import stream_records_from_file
from .reports import filter_passing, format_table, summarize
from .services import DEFAULT_BASE_URL, fetch_trainee
from .storage import load_state, save_state

DEFAULT_STATE_PATH = Path("day15/gradebook_state.json")


def _read_current_records(state_path: Path) -> list[TraineeRecord]:
    """Return active records from state_path, or an empty list if not created yet."""
    if not state_path.exists():
        return []
    return load_state(state_path)


def _cmd_load(args: argparse.Namespace) -> int:
    state_path: Path = args.state
    records = _read_current_records(state_path)
    loaded = list(stream_records_from_file(args.input_file))
    records.extend(loaded)
    save_state(state_path, records)
    print(f"Loaded {len(loaded)} record(s) from {args.input_file}.")
    return 0


def _cmd_add(args: argparse.Namespace) -> int:
    state_path: Path = args.state
    records = _read_current_records(state_path)
    record = TraineeRecord(name=args.name, score=args.score, tags=list(args.tags))
    records.append(record)
    save_state(state_path, records)
    print(f"Added: {record.name} (score={record.score}, grade={record.grade})")
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    records = _read_current_records(args.state)
    if args.passing:
        records = filter_passing(records)
    print(format_table(records))
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    records = _read_current_records(args.state)
    stats = summarize(records)
    print(f"Total trainees : {stats['total']}")
    print(f"Passing        : {stats['passing']}")
    print(f"Failing        : {stats['failing']}")
    print(f"Average score  : {stats['average']}")
    print(f"Top performer  : {stats['highest'] or 'N/A'}")
    return 0


def _cmd_fetch(args: argparse.Namespace) -> int:
    state_path: Path = args.state
    record = fetch_trainee(args.user_id, base_url=args.base_url)
    if record is None:
        print(f"Error: Could not fetch trainee with ID {args.user_id}.", file=sys.stderr)
        return 1

    records = _read_current_records(state_path)
    records.append(record)
    save_state(state_path, records)
    print(f"Fetched and added: {record.name} (score={record.score}, grade={record.grade})")
    return 0


def _cmd_save(args: argparse.Namespace) -> int:
    records = _read_current_records(args.state)
    save_state(args.json_file, records)
    print(f"Saved {len(records)} record(s) to {args.json_file}.")
    return 0


def _cmd_load_state(args: argparse.Namespace) -> int:
    records = load_state(args.json_file)
    save_state(args.state, records)
    print(f"Restored {len(records)} record(s) from {args.json_file}.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct the CLI argument parser and subcommands."""
    state_parent = argparse.ArgumentParser(add_help=False)
    state_parent.add_argument(
        "--state",
        type=Path,
        default=argparse.SUPPRESS,
        help=f"Path to active JSON state file (default: {DEFAULT_STATE_PATH})",
    )

    parser = argparse.ArgumentParser(
        prog="sprint1_cli",
        description="Trainee Gradebook CLI — Sprint 1 Capstone",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=DEFAULT_STATE_PATH,
        help=f"Path to active JSON state file (default: {DEFAULT_STATE_PATH})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. load <input_file>
    load_parser = subparsers.add_parser(
        "load", parents=[state_parent], help="Stream records from a text file"
    )
    load_parser.add_argument("input_file", type=Path, help="Path to name:score text file")
    load_parser.set_defaults(func=_cmd_load)

    # 2. add <name> <score>
    add_parser = subparsers.add_parser(
        "add", parents=[state_parent], help="Add a single trainee record"
    )
    add_parser.add_argument("name", type=str, help="Trainee name")
    add_parser.add_argument("score", type=int, help="Score between 0 and 100")
    add_parser.add_argument(
        "--tags", nargs="*", default=[], help="Optional skill tags (e.g. --tags python git)"
    )
    add_parser.set_defaults(func=_cmd_add)

    # 3. list [--passing]
    list_parser = subparsers.add_parser(
        "list", parents=[state_parent], help="Display trainee records"
    )
    list_parser.add_argument(
        "--passing", action="store_true", help="Show only passing trainees"
    )
    list_parser.set_defaults(func=_cmd_list)

    # 4. report
    report_parser = subparsers.add_parser(
        "report", parents=[state_parent], help="Show summary statistics"
    )
    report_parser.set_defaults(func=_cmd_report)

    # 5. fetch <user_id>
    fetch_parser = subparsers.add_parser(
        "fetch", parents=[state_parent], help="Fetch a trainee profile from the API"
    )
    fetch_parser.add_argument("user_id", type=int, help="Remote user ID to fetch")
    fetch_parser.add_argument(
        "--base-url",
        type=str,
        default=DEFAULT_BASE_URL,
        help="API base URL",
    )
    fetch_parser.set_defaults(func=_cmd_fetch)

    # 6a. save <json_file>
    save_parser = subparsers.add_parser(
        "save", parents=[state_parent], help="Export active gradebook state to JSON"
    )
    save_parser.add_argument("json_file", type=Path, help="Destination JSON file path")
    save_parser.set_defaults(func=_cmd_save)

    # 6b. load-state <json_file>
    load_state_parser = subparsers.add_parser(
        "load-state", parents=[state_parent], help="Restore gradebook state from JSON"
    )
    load_state_parser.add_argument("json_file", type=Path, help="Source JSON file path")
    load_state_parser.set_defaults(func=_cmd_load_state)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the Trainee Gradebook CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    handler: Callable[[argparse.Namespace], int] = args.func

    try:
        return handler(args)
    except (GradebookError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())