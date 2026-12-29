"""Print a Codex hooks.json fragment using this Python and project location."""
import json
from pathlib import Path
import shlex
import subprocess
import sys

def make_hooks():
    script = str(Path(__file__).resolve().with_name("events.py"))
    windows_command = subprocess.list2cmdline([sys.executable, script, "hook"])
    unix_command = shlex.join([sys.executable, script, "hook"])
    events = ("UserPromptSubmit", "PermissionRequest", "PostToolUse", "Stop", "Interrupt", "SessionEnd")
    return {
        event: [{"hooks": [{"type": "command", "command": unix_command,
                           "commandWindows": windows_command, "timeout": 3}]}]
        for event in events
    }


if __name__ == "__main__":
    print(json.dumps({"hooks": make_hooks()}, indent=2, ensure_ascii=False))
