"""Forward local Codex hook state to the ESP32 over USB serial."""
import argparse
import json
from pathlib import Path
import time

import serial
from serial.tools import list_ports

STATE_DIR = Path(__file__).resolve().parent.parent / ".indicator-state"
STATES = {"IDLE", "RUNNING", "APPROVAL", "DONE", "ERROR"}


def read_record(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def current_state(max_age):
    override = read_record(STATE_DIR / "override.json").get("state")
    if isinstance(override, str) and override in STATES:
        return override
    records = []
    now = time.time()
    for path in STATE_DIR.glob("session-*.json"):
        record = read_record(path)
        state, updated = record.get("state"), record.get("updated")
        if isinstance(state, str) and state in STATES and isinstance(updated, (int, float)):
            if now - updated <= max_age:
                records.append((state, updated))
    # An active session takes precedence over a finished one.
    for state in ("APPROVAL", "RUNNING"):
        if any(item[0] == state for item in records):
            return state
    return max(records, key=lambda item: item[1])[0] if records else "IDLE"


def find_port():
    candidates = [p.device for p in list_ports.comports() if p.vid == 0x10C4]
    if len(candidates) != 1:
        raise RuntimeError("Cannot identify one CP210x port. Specify --port COMx.")
    return candidates[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", help="Serial port, for example COM5")
    parser.add_argument("--max-age", type=float, default=86400,
                        help="Ignore session records older than this many seconds")
    args = parser.parse_args()
    try:
        while True:
            try:
                port = args.port or find_port()
                with serial.Serial(port, 115200, timeout=0, write_timeout=2) as device:
                    # Opening the USB bridge may reset the board.
                    time.sleep(2)
                    last = None
                    print(f"Connected to {port}", flush=True)
                    while True:
                        state = current_state(args.max_age)
                        if state != last:
                            device.write((state + "\n").encode("ascii"))
                            print(state, flush=True)
                            last = state
                        time.sleep(0.15)
            except (serial.SerialException, OSError, RuntimeError) as exc:
                print(f"Serial unavailable: {exc}. Retrying in 3 seconds.", flush=True)
                time.sleep(3)
    except KeyboardInterrupt:
        print("Bridge stopped.")


if __name__ == "__main__":
    main()
