"""Receive Codex hooks or set a manual display override on this computer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

STATE_DIR = Path(__file__).resolve().parent.parent / ".indicator-state"
STATES = ("IDLE", "RUNNING", "APPROVAL", "DONE", "ERROR")
EVENT_STATES = {
    "UserPromptSubmit": "RUNNING",
    "PermissionRequest": "APPROVAL",
    "PostToolUse": "RUNNING",
    "Stop": "DONE",
    "Interrupt": "IDLE",
}


def write_record(path, record):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    # Replace within the same directory so the reader sees a complete record.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=STATE_DIR,
                                     suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(record, stream)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def handle_hook(payload):
    session = payload.get("session_id")
    event = payload.get("hook_event_name")
    if not isinstance(session, str) or not session:
        return
    key = hashlib.sha256(session.encode("utf-8")).hexdigest()
    path = STATE_DIR / ("session-" + key + ".json")
    if event == "SessionEnd":
        path.unlink(missing_ok=True)
    elif event in EVENT_STATES:
        write_record(path, {"state": EVENT_STATES[event], "updated": time.time()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("hook")
    setter = sub.add_parser("set")
    setter.add_argument("state", choices=STATES)
    sub.add_parser("clear")
    args = parser.parse_args()
    if args.action == "hook":
        try:
            handle_hook(json.load(sys.stdin))
        except (ValueError, TypeError, OSError, AttributeError):
            # A display failure must never change Codex's approval decision.
            pass
    elif args.action == "set":
        write_record(STATE_DIR / "override.json", {"state": args.state})
    else:
        (STATE_DIR / "override.json").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
