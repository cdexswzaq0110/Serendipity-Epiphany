"""Checkpoint recorder (a write-ahead log): after a tool call it records the working tree fingerprint and whether
the turn ended normally, and prints a resume briefing when there is a checkpoint.
The logic is in tools/checkpoint.py and the procedure in se-resume. This is a recorder, not a gate: any failure
exits 0 and is written to .git/serendipity/error.log, which the briefing points out (docs/lessons/0002).
"""
import os, subprocess, sys
from pathlib import Path

DEFAULT_MODE = "always"


def main() -> int:
    tool = Path(__file__).resolve().parents[1] / "tools" / "checkpoint.py"
    try:
        result = subprocess.run([sys.executable, str(tool), "record"], input=sys.stdin.buffer.read(),
                                cwd=os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), timeout=25,
                                stdout=subprocess.PIPE)
        sys.stdout.buffer.write(result.stdout)
        sys.stdout.flush()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
