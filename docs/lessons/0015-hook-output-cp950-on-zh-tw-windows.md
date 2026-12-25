---
id: L0015
date: 2026-11-17
outcome: useful
tags: [hooks, windows, encoding]
anchors:
  - .claude/hooks/hooklib.py
  - scripts/sync_skills.py
supersedes:
source: self-observed
hits: 0
---

# On Traditional Chinese Windows, output from a Python hook defaults to cp950

## What happened

v2.0.0 changed the hooks from Bash to Python. GPT ran `python -m unittest discover -s tests` in its own environment: 13/13 passed. Claude ran it again on the user's Traditional Chinese Windows (console cp950): **2 errors**, `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xa4`.

The cause: a hook is a child process, and Python writes stdout in the console encoding, cp950. The caller (the tests, and Claude Code itself) reads the hook's JSON output as UTF-8. Any Chinese in the message becomes garbage or a decoding error. With `PYTHONIOENCODING=utf-8`, 13/13 passed. The error appears only in the default environment.

## Evidence

- Before the fix: `FAILED (errors=2)` in the default environment, `OK` with `PYTHONIOENCODING=utf-8`.
- After the fix (`hooklib.py` and `sync_skills.py` switch stdout and stderr to UTF-8 at start-up): `Ran 13 tests … OK` in the default environment.

## Rule

- A Python script whose output other programs read (hooks, the sync tool) always calls `sys.stdout.reconfigure(encoding="utf-8")` at start-up, and the same for stderr.
- Cross-platform acceptance must run once in **the user's default console encoding**, not only on a machine with a UTF-8 environment variable. This is the same idea as "prove that it blocks first" in L0002: first prove that it works in the real environment.

**Invalid when:** Python defaults to UTF-8 mode (PEP 686) and all Python versions the users have support it. Then this can be deleted.
