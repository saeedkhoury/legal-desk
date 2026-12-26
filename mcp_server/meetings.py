"""Mock meeting data: reading, validation and the external date-change helper (T-22).

The MCP server only reads. Changes come from `set_meeting` and `reset`, which the
`dev.py set-meeting` and `dev.py reset-demo` commands call. Neither touches the documents
or the index.
"""

import argparse
import json
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, BaseModel, ConfigDict, RootModel, model_validator

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FILE = ROOT / "data" / "mock" / "meetings.json"
INITIAL_FILE = ROOT / "data" / "mock" / "meetings.initial.json"
CASES = ("A-101", "B-202")
ZONE_NAME = "Asia/Jerusalem"
ZONE = ZoneInfo(ZONE_NAME)


class Meeting(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    starts_at: AwareDatetime
    timezone: Literal["Asia/Jerusalem"]

    @model_validator(mode="after")
    def offset_matches_zone(self):
        expected = self.starts_at.astimezone(ZONE).utcoffset()
        if self.starts_at.utcoffset() != expected:
            raise ValueError(f"offset does not match {ZONE_NAME} on that date")
        return self


class MeetingFile(RootModel[dict[str, Meeting | None]]):
    @model_validator(mode="after")
    def exactly_the_known_cases(self):
        if sorted(self.root) != sorted(CASES):
            raise ValueError(f"cases must be exactly {', '.join(CASES)}")
        return self


def meetings_file() -> Path:
    """The file the server reads: LEGAL_DESK_MEETINGS_FILE, or the demo file."""
    return Path(os.environ.get("LEGAL_DESK_MEETINGS_FILE") or DEFAULT_FILE)


def load(path: Path) -> dict[str, Meeting | None]:
    """Read and validate on every call. Raises ValueError or OSError on a bad file."""
    return MeetingFile.model_validate_json(path.read_bytes()).root


def israel_time(local: str) -> datetime:
    """Turn 'YYYY-MM-DD HH:MM' Israel wall-clock time into an aware datetime."""
    naive = datetime.strptime(local, "%Y-%m-%d %H:%M")
    aware = naive.replace(tzinfo=ZONE)
    # Reject times that do not exist or are ambiguous around a clock change.
    utc = aware.astimezone(ZoneInfo("UTC"))
    if utc.astimezone(ZONE).replace(tzinfo=None) != naive or (
        aware.replace(fold=1).utcoffset() != aware.utcoffset()
    ):
        raise ValueError(f"{local} is not a single valid time in {ZONE_NAME}")
    return aware


def _write(path: Path, data: dict) -> None:
    """Replace the file atomically, so the server never reads half a file."""
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".meetings-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def set_meeting(path: Path, case_id: str, starts_at: datetime | None) -> None:
    """Change one case's meeting in the file at `path`. None means no meeting."""
    if case_id not in CASES:
        raise ValueError(f"unknown case {case_id}")
    data = json.loads(path.read_text(encoding="utf-8"))
    load(path)  # refuse to edit a file that is already invalid
    if starts_at is None:
        data[case_id] = None
    else:
        local = starts_at.astimezone(ZONE).replace(second=0, microsecond=0)
        data[case_id] = {"starts_at": local.isoformat(), "timezone": ZONE_NAME}
    MeetingFile.model_validate(data)
    _write(path, data)


def reset(path: Path, initial: Path) -> None:
    """Restore the starting state from `initial`."""
    load(initial)
    if path.resolve() == initial.resolve():
        raise ValueError("refusing to reset the initial file onto itself")
    tmp = path.with_name(path.name + ".reset.tmp")
    shutil.copyfile(initial, tmp)
    os.replace(tmp, path)


# The AT-2 change: the external helper moves A-101 to this Israel time.
AT2_CHANGE = ("A-101", "2030-05-14 11:30")


def main(argv: list[str] | None = None) -> int:
    """`dev.py set-meeting` and `dev.py reset-demo`. They edit only the file they are given."""
    parser = argparse.ArgumentParser(prog="dev.py")
    commands = parser.add_subparsers(dest="command", required=True)
    change = commands.add_parser("set-meeting", help="change one meeting (AT-2 by default)")
    change.add_argument("--file", type=Path, default=None)
    change.add_argument("--case", choices=CASES, default=AT2_CHANGE[0])
    when = change.add_mutually_exclusive_group()
    when.add_argument("--at", default=AT2_CHANGE[1], help="Israel time, YYYY-MM-DD HH:MM")
    when.add_argument("--none", action="store_true", help="no scheduled meeting")
    restore = commands.add_parser("reset-demo", help="restore the starting meetings")
    restore.add_argument("--file", type=Path, default=None)
    restore.add_argument("--initial", type=Path, default=INITIAL_FILE)
    args = parser.parse_args(argv)
    path = args.file or meetings_file()
    if args.command == "set-meeting":
        starts_at = None if args.none else israel_time(args.at)
        set_meeting(path, args.case, starts_at)
        print(f"{args.case}: {'no meeting' if starts_at is None else args.at} ({path})")
    else:
        reset(path, args.initial)
        print(f"Restored {path} from {args.initial}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
