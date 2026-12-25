# Integrating Serendipity 2.1.0: Final Plan (after GPT's Red Team)

The previous version is [01-plan](01-plan.md), and GPT's red team is in [02-gpt-redteam](02-gpt-redteam.md). This document contains only the changed decisions and what was done with each red team finding.

## Done so far

| Commit | Content | Evidence |
|---|---|---|
| `3233f57` | `sync_skills.py install --layout flat`; the superseded list moved to the manifest level in `skills/extended/superseded.json` instead of frontmatter; main's improvements ported to the core `se-debug`, `se-minimal-implementation` and `se-work-order` | unittest 16/16 |
| `6dfc5a9` | merge `origin/main`. Hooks use main's Bash version for now; the always-on content is main's; skills merged three-way into canonical; `.claude/skills` became flat (26 skills); INDEX merged; L0006 renumbered L0015; version 2.1.0. `superseded.json` empty for now | `selftest.sh` 135/135, check-router and check-memory both 0 on this tree, unittest 16/16 |

## What was done with the red team findings

| # | Action |
|---|---|
| 1, 2 | Done: `--layout flat`; on a name collision the core wins and it is recorded in `skipped` in the manifest; the superseded list in `superseded.json` must point to a core skill or the build fails; round-trip and tampering tests exist |
| 3 | Done: `se-acquire`, `se-resume` and their references are in canonical. router, guard-done and promote_skill now read canonical, see B |
| 4, 7 | B: each of the 135 selftest assertions needs a Python test ID and a mapping table. Both suites run side by side during the port, and Bash is deleted only after everything matches |
| 5 | Adopted: the merge commit first uses main's Bash version and runs the selftest; the next commit switches to Python |
| 6 | Handled: main's changes to the v1 `se-debug` went into `skills/extended/se-debug` (v1) through a three-way merge of base and up. "External signals" was rewritten separately into the core `se-debug` |
| 8 | Caught during the merge: check-router blocked `core-rules.md` for pointing to a superseded skill. The reference audit in C searches the whole repo mechanically |
| 9 | Adopted: every gate keeps its own entry point and shares `hooklib`; checkpoint stays asynchronous and separate from blocking gates |
| 10 | Adopted: B must deliver a compatibility table of environment variables |
| 11 | Adopted: `trigger-cases.md`, `run_eval.py` and `SE_EVAL` are treated as one unit. Only `--list` / `--parse-only` are run; the user decides about evaluations that cost quota |
| 12 | Adopted: promote builds and validates in a staging area before replacing, rolls back on failure, and has failure injection tests |
| 13, 14 | Already kept in the merge: `__pycache__/` and `*.pyc` in `.gitignore`; main's version of `dispatch.md` (merged automatically, since 2.0.0 did not change that file) |

## Changed decision: superseded v1 content "moves into" the core and is not thrown away

The v1 `se-minimal-change` (131 lines) and `se-two-axis-review` (137 lines, plus `references/smell-baseline.md`) contain methods the core versions lack: five things that may never be skipped, the `DEBT:` marker, the overengineering review, criteria for seams, the phases of an isolated two-axis review, the finding format, and "a finding is a claim, not a command". Agents preload them as well: `process-worker` preloads `se-minimal-change`, and both reviewers preload `se-two-axis-review`.

**Approach (C1, Claude)**

- Move the sections unique to v1 unchanged into `references/` of the matching core skill, for example:
  - `se-minimal-implementation/references/v1-minimal-change.md`
  - `se-spec-review/references/` and `se-quality-review/references/`: the two-axis workflow, finding format, `smell-baseline.md`
- The core `SKILL.md` stays within Agora's injection limit (4,000 characters) and only gains a pointer: read references when you need the complete method.
- Agent preloads and references, `core-rules.md`, `WORKFLOW.md`, `USAGE.md`, `DESIGN_RATIONALE.md` and the arbitration table in ABLATION now point to the core names.
- Only then does `superseded.json` list `se-minimal-change` and `se-two-axis-review`. The v1 `se-debug` and `se-feasibility` share their names with core skills, so the core already wins. Their unique sections move into the core's references as well.
- History is not rewritten: lessons, history rows in ABLATION and `docs/eval/runs` keep the names of their time.

## B: rewriting the hooks in Python (GPT, in a separate worktree)

GPT's implementation report is [04-gpt-hooks-result](04-gpt-hooks-result.md). Acceptance criteria:

- all 135 assertions have a matching test that passes;
- the cases 2.0.0 missed (D3) pass;
- a compatibility table of environment variables;
- a measurement of the extra hook latency per Bash call (main's Bash version vs Python);
- hook names and commands in the documents are updated.

## E: downstream (Claude, after B and C are merged)

`build` the 2.1.0 bundle from a clean commit, then sync it to:

- Agora `harness/se/`: cargo test, commit to main and push;
- SE-Codex `.agents/skills/`: `se.py test`, push to `feat/se-v2-skills`.

Finally `feat/skills-bundle` fast-forwards to `integrate/2.1` and is pushed, and PR #16 can be merged.

## Not verified (goes into the PR)

- Whether Claude Code really cannot see the nested `extended/`. The flat layout is right either way, so no quota is spent on testing it.
- The trigger rate of the core skill descriptions in Claude Code (maintenance contract #8). It needs many `claude -p` runs, so the user decides.
