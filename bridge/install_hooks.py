"""Preview, install, or remove this project's hooks in the Codex user config."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import tempfile

from make_hooks import make_hooks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--install", action="store_true")
    action.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
    target = home / "hooks.json"
    additions = make_hooks()
    if not args.install and not args.remove:
        print(f"Target: {target}")
        print(json.dumps({"hooks": additions}, indent=2, ensure_ascii=False))
        return
    config = json.loads(target.read_text(encoding="utf-8-sig")) if target.exists() else {}
    if not isinstance(config, dict) or not isinstance(config.setdefault("hooks", {}), dict):
        raise SystemExit("Existing hooks.json has an unexpected format. No changes made.")
    hooks = config["hooks"]
    for event, groups in additions.items():
        existing = hooks.get(event, [])
        if not isinstance(existing, list):
            raise SystemExit(f"Unexpected format for {event}. No changes made.")
        if args.install:
            hooks[event] = existing + [group for group in groups if group not in existing]
        else:
            hooks[event] = [group for group in existing if group not in groups]
    home.mkdir(parents=True, exist_ok=True)
    if target.exists():
        backup = home / ("hooks.json." + datetime.now().strftime("%Y%m%d%H%M%S%f") + ".bak")
        shutil.copy2(target, backup)
        print(f"Backup: {backup}")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=home,
                                     suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(config, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    try:
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Updated: {target}")


if __name__ == "__main__":
    main()
