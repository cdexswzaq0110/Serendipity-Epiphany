# AGENTS.md

The entry point for instructions in this project is [`CLAUDE.md`](CLAUDE.md). **Read it first.**

This `AGENTS.md` exists for one reason: to let agents other than Claude Code (Codex, Gemini CLI, opencode and others) find that entry point. Its content is not repeated here, because two copies drift apart.

## Three things for agents other than Claude Code

Part of this setup is tied to Claude Code: automatic skill loading, subagent dispatch and the PreToolUse hook. On other agents those become documents you have to read yourself.

**Even without automatic loading, these three rules still hold, and they are the core of the setup:**

1. **Every conclusion carries an evidence grade:** confirmed, inferred, candidate, unknown or unverified. Choose one and leave no bare claims. Details in [`.claude/rules/evidence-grades.md`](.claude/rules/evidence-grades.md).
2. **Branch before touching code.** If you are on main, create a branch yourself; it is reversible, so do not ask. Leave uncommitted changes that are not part of this task as they are. Stop to ask only when existing work would be overwritten or discarded.
3. **Create a backup tag before a destructive git operation:** `reset --hard`, `push --force`, `branch -D`, `rebase`.

## Where things are

| Looking for | Where |
|---|---|
| Standing rules (six, plus one that loads only when changing this setup) | `.claude/rules/` |
| Capabilities loaded on demand | Source in `skills/` (nine core skills + `extended/`); installed in `.claude/skills/`; routing in `.claude/skills/INDEX.md` |
| Subagent templates (14) | `.claude/agents/` |
| Deterministic gates (Python hooks; self-test in `tests/hooks_selftest.sh`) | `.claude/hooks/` |
| Lesson ledger | `docs/lessons/` |
| Why each rule exists | `.claude/ABLATION.md`, `docs/DESIGN_RATIONALE.md` |

## What runs on other agents

`.claude/hooks/*.py` needs only the Python 3.11 standard library and git, not Claude Code. Any agent that can run an external command before a tool call can attach them. They read a JSON payload from stdin and answer with an exit code (2 = block, 1 = warn, 0 = allow).

`templates/_meta/bootstrap_check.sh`, `docs/eval/run_eval.py` and `scripts/sync_skills.py` are standalone scripts too. `.claude/skills/` is a synced copy: change a skill in `skills/`, then build, install and check with `scripts/sync_skills.py`.

The five Python scripts in `.claude/tools/` (capability self-model, cross-project ledger, skill promotion gate, resuming from checkpoints, experience mining) do not depend on Claude Code either, and any agent can call them. **Automatic** checkpoints rely on a Claude Code hook. Other agents do not get those, but `checkpoint.py step / verify / decide / resume` still work.
