"""PreToolUse gate: do not discard uncommitted changes that existed before work started (docs/lessons/0014).

The decision is made by tools/checkpoint.py discard-check. This file is only a quick prefilter, so that ordinary
Bash calls do not start another Python process.
Once the user has explicitly agreed, put SE_ALLOW_DISCARD=1 in front of the command to let it through.
"""
import json, os, re, subprocess, sys
from pathlib import Path

DEFAULT_MODE = "block"
CHECKPOINT = Path(__file__).resolve().parents[1] / "tools" / "checkpoint.py"


def needs_check(cmd: str) -> bool:
    if re.search(r"(?:^|[^\w-])rm\s", cmd):
        return True
    try:
        from hooklib import is_git_cmd
    except Exception:  # the shared rules are missing: skip the prefilter and let checkpoint.py decide
        return True
    return is_git_cmd(cmd, r"restore|checkout|clean|reset")


def main() -> int:
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        value = json.loads(raw)
        tool_input = value.get("tool_input") if isinstance(value, dict) else None
        cmd = str(tool_input.get("command", "")) if isinstance(tool_input, dict) else ""
    except Exception:
        return 0  # not a Bash payload; this gate does not apply
    if not cmd or not needs_check(cmd) or not CHECKPOINT.is_file():
        return 0
    project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    try:
        return subprocess.run([sys.executable, str(CHECKPOINT), "discard-check"], input=raw, text=True,
                              encoding="utf-8", cwd=project, timeout=14).returncode
    except Exception:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
