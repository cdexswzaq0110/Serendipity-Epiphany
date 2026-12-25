---
id: L0002
date: 2026-08-31
outcome: useful
tags: [hooks, windows, determinism, gate]
anchors:
  - .claude/hooks/
  - .claude/settings.json
  - .claude/ABLATION.md
supersedes:
source: self-observed   # self-observed | user-stated | external
hits: 1
---

# A gate fails by silently letting things through, so prove that it blocks first

> Update 2026-11-17: the hooks are now Python. For entry points and tests see `.claude/hooks/*.py` and `tests/test_hooks.py`. The Bash details below are kept as evidence of the event.

## When this applies

You turn a natural-language rule into a hook (or any kind of gate), especially on Windows.

## Lesson

**A gate that is written wrongly does not raise an error. It lets everything through.**

With Claude Code hooks, a wrong path, a script that fails to spawn or a wrong exit code all produce only a non-blocking error, and the action still runs. [confirmed: official hooks documentation; only exit 2 blocks, and for other non-zero codes "the action proceeds"]

This is the opposite of ordinary programs. A broken program stops. A broken gate **pretends to protect you**. So the acceptance criterion for a gate is not "it is installed" but **"it really blocked when it should"**. You must see it turn red once before you can trust its green.

Two specific traps on Windows make a gate fail silently:

1. **exec form (with `args`) requires `command` to be a real `.exe`.** Pointing it at a `.sh` fails to spawn. [confirmed: official documentation]
2. **`bash` on the Windows PATH resolves to `C:\Windows\system32\bash.exe`, the WSL launcher, not Git Bash.** [confirmed: `Get-Command bash` on this machine, 2026-08-31] Without WSL it fails outright. With WSL the script runs with different file system semantics, and git state may not match.

The right form is shell form: `"shell": "bash"` + `"command": "bash \"${CLAUDE_PROJECT_DIR}/.claude/hooks/x.sh\""`. Then `bash` is resolved to the Git Bash chosen by Claude Code (`/usr/bin/bash`), the Windows path is passed as an argument, and both kinds of slash work. [confirmed: both path forms tested, exit 0]

## Why it happened

A planning document from outside wrote the hook settings in exec form. Its risk table listed "a wrong path makes the gate fail silently" as the highest risk, **and its own settings were exactly that bug**, because the plan assumed Linux or WSL.

The mistake was not a lack of knowledge about hooks. **Nobody had run it on the target platform.** Settings that were never run look exactly like settings that work.

## Next time

1. **Write the test that turns it red first.** After installing a gate, cause one violation and confirm that the exit code is 2. If you have not seen it red, it is not installed.
2. **Let the script decide by itself, and do not depend entirely on `if` in settings.json.** `guard-critical.sh` greps the command itself; `if` only saves a spawn. The script still holds when the settings layer fails.
3. **Anchor the match to a command position.** `echo git reset --hard is dangerous` must not be blocked. Anchoring with `("command":"|&&|;|\|)git[[:space:]]+…` avoids a whole class of false positives compared with a bare keyword. [confirmed: 13/13 decision cases]
4. **Run the first version as warn (exit 1).** See what it stops and whether it is right, then switch to block. The number of times it fires is itself failure evidence for the rule, which fills in "not registered" in `ABLATION.md`.

## Invalid when

- Claude Code changes the meaning of hook exit codes, or exec form supports `.sh` on Windows. Then recheck the technical details.
- Development moves mainly to Linux or macOS. Points 1 and 4 still hold, and the two Windows traps no longer apply.
- Hook settings gain schema validation or a self-test at install time. Then that mechanism replaces point 1.
