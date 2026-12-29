#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

if [[ "${1:-}" == "--help" ]]; then
  echo "bash start.sh                     Start with automatic CP210x detection"
  echo "bash start.sh /dev/cu.device      Start on a specific serial port"
  echo "bash start.sh --setup-hooks       Install Codex hooks"
  echo "bash start.sh --remove-hooks      Remove this project's hooks"
  exit 0
fi

if [[ ! -x .venv/bin/python ]]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3.10 or newer is required." >&2
    exit 1
  fi
  echo "Creating Python virtual environment..."
  python3 -m venv .venv
fi

python=.venv/bin/python
case "${1:-}" in
  --setup-hooks)
    "$python" bridge/install_hooks.py --install
    echo "Review and trust the hooks in Codex Settings > Hooks."
    exit 0
    ;;
  --remove-hooks)
    "$python" bridge/install_hooks.py --remove
    exit 0
    ;;
esac

if ! "$python" -c 'import serial' >/dev/null 2>&1; then
  "$python" -m pip install -r bridge/requirements.txt
fi

echo "Starting Codex indicator bridge. Press Ctrl+C to stop."
if [[ -n "${1:-}" ]]; then
  exec "$python" bridge/bridge.py --port "$1"
else
  exec "$python" bridge/bridge.py
fi
