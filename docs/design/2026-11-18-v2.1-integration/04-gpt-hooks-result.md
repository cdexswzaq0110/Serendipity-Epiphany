> GPT's own report, translated from Chinese. Some of its claims did not hold up; see [05-claude-review-of-hooks](05-claude-review-of-hooks.md).

## Summary of the work

[confirmed] The 8 Bash hooks were turned into Python 3.11 entry points that use only the standard library:

- `guard_branch.py`
- `guard_critical.py`
- `check_router.py`
- `check_memory.py`
- `guard_discard.py`
- `guard_done.py`
- `checkpoint.py`
- `recall_lessons.py`

Shared logic is in `hooklib.py`, which supports:

- the beginning of a command, `&&`, `;`, `|`, newline, `(`, `do/then/else`
- global options such as `git -C`, `git -c`, `--no-pager`
- excluding heredoc bodies, unterminated heredocs, `<<<` here-strings
- a one-time `BREAK_GLASS`
- UTF-8 stdout / stderr
- on an internal error, blocking high-risk operations and letting low-risk ones through
- for git dubious ownership, no settings file is written; it is allowed only through `safe.directory` on the command line

[confirmed] The old hook `.sh` files, `_command.sh` and `selftest.sh` were deleted. `templates/_meta/bootstrap_check.sh`, which is not a hook, was kept.

## Router and tools

[confirmed] `check_router.py` now takes canonical `skills/` as its source:

- checks the core and `extended/` directories against `skills/INDEX.md`
- checks `/se-*` references in always-on files
- computes the flat projection with `sync_skills.flat_plan()`
- compares content hashes in the manifest with the installed files
- does not compare provenance fields such as `source_commit`
- keeps the prefilter on the scope of the change

[confirmed] Tools brought in line:

- `capabilities.py` recognizes Python hooks and reads `DEFAULT_MODE`
- `promote_skill.py` writes to `skills/extended/<name>` and the canonical INDEX
- promotion builds and validates in a staging area first, then installs flat
- on failure the canonical changes are rolled back
- current documents use the Python hook names
- the ABLATION history keeps the old Bash names, with only the 2026-11-18 measurement row added

## Acceptance results

[confirmed] Full tests:

```text
..........................................................................................................................................................
----------------------------------------------------------------------
Ran 154 tests in 5.474s

OK
```

[confirmed] `tests/SELFTEST_MAP.md`:

```text
selftest-map: 135/135 OK
```

[confirmed] Every mapping points to a test name that unittest discovery can find.

[confirmed] Fake payloads on the real repo:

```text
check_router exit=0
check_memory exit=0
```

[confirmed] Evaluation tools (output translated):

```text
python docs/eval/run_eval.py --list
14 cases
```

```text
python docs/eval/run_eval.py --parse-only <test transcript>
skills: [] | not-logged-in: False
dispatch groups: (none) -> serial / no dispatch
largest tool batch in one message: 0
```

[confirmed] Other checks:

- apart from the command, events, matchers, `if`, timeouts, async and statusMessage in the settings are the same as in HEAD
- `capabilities.py --json`: exit 0
- `git diff --check`: exit 0
- no commit, no branch switch, no change to git settings

## Environment variable compatibility

| Name | Default | Event | Effect | Test |
|---|---:|---|---|---|
| `SE_GUARD_BRANCH_MODE` | `warn` | PreToolUse | branch gate, exit 1/2 | `test_branch_rejection_really_blocks` |
| `SE_GUARD_CRITICAL_MODE` | `block` | PreToolUse | gate for destructive git | `test_destructive_git_requires_backup_tag` |
| `SE_CHECK_ROUTER_MODE` | `block` | PreToolUse | router / canonical gate | `test_selftest_028`–`043` |
| `SE_CHECK_MEMORY_MODE` | `block` | PreToolUse | admission gate for lessons | `test_selftest_044`–`054` |
| `SE_GUARD_DONE_MODE` | `block` | Stop | self-check before finishing, blocks once | `test_selftest_055`–`058` |
| `SE_LEARN_NUDGE` | `on` | Stop | reminder from the learning signal | `test_selftest_119`–`125` |
| `SE_ALLOW_DISCARD` | not set | PreToolUse | allows discarding after agreement | `test_selftest_126`–`135` |
| `SE_EVAL` | not set | SessionStart/Stop | suppresses recall and reminders during evaluation | `test_selftest_061`, `121` |
| `CLAUDE_PROJECT_DIR` | cwd | all | project root | hook integration tests |
| `CLAUDE_PID` | not set | checkpoint | process identity of the session | checkpoint mapping tests |
| `SERENDIPITY_HOME` | `~/.claude/serendipity` | recall | location of the cross-project ledger | recall mapping tests |

## Latency on Windows

[confirmed] Method: on the same Windows machine, run in sequence the 5 PreToolUse hooks that one Bash tool call triggers, with the same payload, 20 times each, and take the median. Process start-up is included.

| Case | Bash | Python |
|---|---:|---:|
| Ordinary non-git command | 130.70 ms | 466.84 ms |
| `git commit` | 137.35 ms | 571.64 ms |
| Starts with `rm` | 130.19 ms | 607.41 ms |

[confirmed] The numbers were added to the 2026-11-18 history row in `.claude/ABLATION.md`.

[confirmed] The Python version is clearly slower on this Windows machine. This is the main remaining performance risk.

## Git state

[confirmed] Main changes:

- Modified: settings, ABLATION, the shared hook layer, tools, related rules and the README
- Added: 5 Python hooks that did not exist before, tests for the command parser, the mapping of 135 items and the test entry point
- Deleted: 9 Bash hook helpers and entry points, and `selftest.sh`
- Not committed
- No push, reset, rebase or other destructive git operation

The full list was verified with `git status --short` and includes the changes in `.claude/hooks/`, tools, documents and `tests/` described above.
