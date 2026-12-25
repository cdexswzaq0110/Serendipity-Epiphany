# Serendipity 2.1.0: Integrating 2.0.0 (feat/skills-bundle) with PRs #6–#15 on main

> The first plan. Decisions changed after the red team are in [03-final-plan](03-final-plan.md).

## Background

- `feat/skills-bundle` (2.0.0, 3 commits: `2a39a33`, `91f76d6`, `49163ca`) was branched from `9db0475` (PR #5), because the local clone was behind.
- `origin/main` (`d13bacf`) has 26 more commits after that (PRs #6–#15, 2026-09-05 to 09-24), most with evidence from the end-to-end benchmark or ablation:
  - memory admission (`check-memory`)
  - general capability: `capabilities.py`, `se-acquire`, `skill-candidates/`, `promote_skill.py`, `mine.py`
  - commit gates that decide on the command themselves (`_command.sh`, lesson 0009)
  - checkpoint and resume: `checkpoint.py`, `checkpoint.sh`, `se-resume`
  - the learning signal: `guard-done`, `recall-lessons`
  - the end-to-end benchmark (`docs/eval/bench`)
  - slimmer context: the maintenance contract moved to `rules/harness-maintenance.md`, loaded by path through `paths:`
  - discard protection (`guard-discard`, lesson 0014)
  - a harmful rule removed (`473d4cc`: on main, create a branch yourself instead of stopping to ask)
- A trial merge gave 17 conflicting files. In addition, rename detection applied main's changes to old skills to `.claude/skills/extended/<name>`, while the canonical source in 2.0.0 is `skills/extended/<name>`, which did not receive them.
- Review material: complete copies of both trees, `up/` (`origin/main`) and `base/` (`9db0475`), and the working tree of `feat/skills-bundle`.

## Principles

1. **All behaviour of main that has evidence is kept:** every hook, every mode and environment variable, every lesson, every tool, every always-on line with ablation evidence. 2.0.0 contributes only structure: canonical `skills/`, the sync tool, Python hooks, 9 core skills.
2. **Main is the reference for always-on content** (maintenance contract #6: new always-on content needs failure evidence). Always-on sentences that 2.0.0 added without evidence go back to skills. The harmful rule that 2.0.0 restored ("stop and confirm" when on main, with uncommitted changes or without a named branch) is withdrawn.
3. **Merge, do not rebase.** The branch has been pushed and PR #16 is open. The merge commit must be a working state, and later commits convert step by step.
4. Where a 2.0.0 core skill replaced a v1 skill, every improvement main made to that v1 skill in the meantime must be ported to the core version, and not disappear together with v1.

## Defects found in 2.0.0 (fixed at the same time)

- **D1: extended skills may be invisible in Claude Code.**
  - 2.0.0 installs them at `.claude/skills/extended/<name>/SKILL.md`.
  - The official documentation describes only one level, `.claude/skills/<skill-name>/SKILL.md`, and does not say that it searches recursively. [candidate: inferred from the documentation, not tested]
  - Affected: `se-epiphany`, `se-branch-lifecycle`, `se-scheduling` and others. Main's hooks name `se-epiphany`, `se-acquire` and `se-resume`.
- **D2: the always-on content brought back a harmful rule.** Item 1 of the root `CLAUDE.md` says "stop and confirm first when on main, with uncommitted changes or without a named branch", exactly the rule that `473d4cc` had shown to be harmful with the benchmark and removed.
- **D3: the Python hooks recognize commands less well than main.**
  - `\bgit\s+commit\b` misfires on `echo git commit` and heredoc bodies, and does not recognize `git -C dir commit`.
  - The destructive check requires the beginning of a line or `;&|` before git, so it misses `( git …`, newlines, `do git …` and `git -C x reset --hard`.
  - Main's `_command.sh` and selftest already handle these (lesson 0009).
- **D4: `guard_branch` is block in 2.0.0 and warn on main (`SE_GUARD_BRANCH_MODE`).** Main runs warn first on purpose, to collect evidence.
- **D5: the 2.0.0 router gate scans only INDEX.** It does not check broken `/se-xxx` links in always-on files, and lacks the time saver "skip when no routing file was touched" (measured on main: over 1 second saved each time on Windows).

## Decisions

### A. Skill structure

- **A1: the canonical source stays `skills/`.**
  - `skills/<core>` holds the 9 core skills.
  - `skills/extended/<name>` holds all other skills, including `se-acquire` and `se-resume` from main.
  - Main's changes to v1 skills move from the merged `.claude/skills/extended/<name>` back to `skills/extended/<name>`:
    - `se-epiphany` (plus `references/promotion-gates.md`, `purge.md`)
    - `se-scheduling` (plus `references/verification-surfaces.md`)
    - `se-branch-lifecycle`, `se-minimal-change`, `se-debug`
  - Compare before moving: 2.0.0 changed only paths in these files (R095–R099).
- **A2: superseded v1 skills are no longer installed into Claude Code.**
  - The list: `se-feasibility` (v1), `se-debug` (v1), `se-minimal-change`, `se-two-axis-review`.
  - They stay in `skills/extended/`, and INDEX says what replaced them.
  - The other extended skills are installed as before because they cover uses the core does not: `se-design`, `se-discovery`, `se-clarify`, `se-sdlc`, `se-system-design` (specialist field) and so on.
- **A3: `sync_skills.py install` gets `--layout flat`.**
  - Same rule as SE-Codex: the core first, and only extended skills with another name that are not marked superseded.
  - `.claude/skills/` for Claude Code becomes flat, with every skill at the first level.
  - The default `bundle` layout is unchanged (`harness/se/` in Agora reads the nested layout).
  - The superseded marker goes into the frontmatter of `skills/extended/<name>/SKILL.md` (`superseded-by: se-xxx`).
    - To confirm: does Claude Code fail on unknown frontmatter keys? If in doubt, use the bundle manifest or a machine-readable block in INDEX.
- **A4: port main's improvements into the core skills.**
  - `se-debug` (core): add "external signals: a read-only stretch", with the three-line output format and how it divides work with `thread-scout`.
  - `se-minimal-implementation`: add "step 0: does this need a model at all?". The core version already has the ladder.
  - `se-work-order`: add "in an unfamiliar codebase, send a read-only scout to report conventions before writing acceptance criteria", and the boundary "unclear intent is not solved here".
  - Any "stop and ask about the branch first" in a core skill becomes main's version.
- **A5: merge INDEX.**
  - Main's routing table by situation is the skeleton (with the "do not pick the wrong one" column). Rows pointing to superseded skills use the core name.
  - New sections: "9 core skills (shared by Agora and Codex, injected deterministically by Agora)" and "superseded v1 (not installed; see `skills/extended/<name>` for the full old workflow)".
  - New distinctions in "do not pick the wrong one":
    - `se-problem-definition` vs `se-design` / `se-discovery` / `se-clarify`
    - `se-technical-design` vs `se-system-design`
    - `se-product-contract` vs `se-sdlc`
- **A6: `bundle_version` becomes 2.1.0**, with migration notes in CHANGELOG.

### B. Hooks (all in Python, behaviour equivalent to main)

- **B1: port the decision logic of `_command.sh` to `hooklib`.**
  - Usage: `is_git_cmd(command, subcommand_regex)`.
  - Rules:
    - command positions: the beginning, after `&&`, `;`, `|`, newline, `(`, and after `do` / `then` / `else`;
    - global git options: `-C <dir>`, `-c k=v`, `--no-pager`;
    - heredoc bodies are removed; `<<<` is not a heredoc; after an unterminated heredoc everything counts as its body.
  - Python receives real newlines from decoded JSON, so a literal `\n` needs no handling.
- **B2: port every hook one to one, without changing modes, environment variables or the meaning of messages.**

| main | Python | Mode (environment variable) |
|---|---|---|
| guard-branch | branch gate | warn (`SE_GUARD_BRANCH_MODE`, block becomes optional); for Bash, decides only on a real git commit |
| guard-critical | critical gate | block (`SE_GUARD_CRITICAL_MODE`); blocks when it cannot decide; the backup tag must point to HEAD; suggests a tag name |
| check-router | router gate | block (`SE_CHECK_ROUTER_MODE`); the three-way check runs on canonical `skills/` (core + extended); broken `/se-xxx` links in always-on files; skips when no routing file was touched; also checks that `.claude/skills` matches the manifest (same as `sync_skills.py check`) |
| check-memory | memory gate | block (`SE_CHECK_MEMORY_MODE`); source, promoted, validated, INDEX in both directions; skips when `docs/lessons/` was not touched |
| guard-discard | discard gate | a Python prefilter first, and `checkpoint.py discard-check` only on a hit (import or child process); `SE_ALLOW_DISCARD=1` lets it through |
| guard-done | Stop | blocks only once (`stop_hook_active`); runs router and memory; the learning signal accepts only exit 3 from `checkpoint.py learned`; does not ask with `SE_EVAL` or `SE_LEARN_NUDGE=off` |
| checkpoint | recorder | exit 0 on any failure; errors go to `.git/serendipity/error.log` |
| recall-lessons | SessionStart | prints only pointers; no injection with `SE_EVAL`; at most 10 lessons |

- **B3: keep the error policy of 2.0.0:** a one-time `BREAK_GLASS`; on an internal hook error only high-risk operations (`raw_high_risk`) are blocked, and everything else passes with a note on how to fix it. UTF-8 output is forced.
- **B4: start the interpreter less often.**
  - One Python process per event, for example `pretool.py` running the gates needed for tool_name. Each gate has its own try, so one error does not affect the others.
  - Asynchronous checkpoint events are registered the way main does it.
  - The `if` prefilter may stay, but only to save time and never to decide what is blocked.
  - Measure: the extra hook latency of one Bash call on this Windows machine, once for main and once for the port, with the result written in ABLATION.
- **B5: tests.**
  - Rewrite every case of `selftest.sh` in `tests/test_hooks.py` (unittest, temporary git repos), with no fewer cases.
  - Add the cases from D3 that 2.0.0 missed.
  - Delete `selftest.sh`; documents use `python -m unittest`.
- **B6: settings.**
  - `.claude/settings.json` (`CLAUDE_PROJECT_DIR`) and `.claude/hooks/hooks.json` (plugin, `CLAUDE_PLUGIN_ROOT`) must both register all of main's events, pointing to Python: PreToolUse, Stop, SessionStart, PostToolUse, PostToolUseFailure, StopFailure, UserPromptSubmit.
  - What to do when `python` is missing stays as in the 2.0.0 README.

### C. Tools

- `capabilities.py`: hook detection also recognizes `.py`; skill detection reads the flat `.claude/skills/*/SKILL.md`. With flat, the original glob is right again. It also marks core and extended.
- `promote_skill.py`: a promotion writes to canonical `skills/extended/<name>` and `skills/INDEX.md`, then runs `sync_skills.py build` and `install --layout flat`. It no longer writes to `.claude/skills/` directly.
- `checkpoint.py`, `lessons.py`, `mine.py`: unchanged.
- `docs/eval/bench/bench.py`, `run_eval.py`: only paths and hook names are fixed.

### D. Always-on content and documents

- **Root `CLAUDE.md`:** main's version, with two changes:
  - the skill index link in the routing table becomes `skills/INDEX.md`, with a line saying that `.claude/skills/` is sync output;
  - the skill name in item 2 becomes `se-minimal-implementation`.
  - Items 4 (verification touches the deliverable) and 5 (backup tag), added in 2.0.0, are not always-on: item 5 has a hook and `git-workflow.md`, and item 4 is in the core skills.
- **`.claude/CLAUDE.md`:** main's short version.
- **`rules/harness-maintenance.md`:**
  - main's version, with Python hook names;
  - contract 1 says that canonical is `skills/` and that `.claude/skills` is generated by syncing;
  - one new line: change skills only in `skills/`, then build / install / check.
- **`rules/git-workflow.md`:** main's version, only hook names change.
- **`ABLATION.md`:**
  - main's version, with Python names in the hook table;
  - a history row for 2026-11-18 (2.1.0: what changed, what did not, the measurement from B4);
  - always-on lines counted again.
- **`AGENTS.md`, `README.md`, `docs/USAGE.md`, `DESIGN_RATIONALE.md`, `RUNBOOK.md`, `EXECUTION_MODEL.md`:**
  - merged section by section, with main's content first;
  - from 2.0.0 only: how to use the sync tool, notes on the Python hooks, the distinction between core and extended.
- **Lessons:**
  - L0006 (cp950) of 2.0.0 becomes **L0015** (file name `0015-…`), with `source: self-observed` added;
  - INDEX is the union of both sides;
  - every mention of "L0006 (cp950)" becomes L0015: comments in hooklib, CHANGELOG, Agora's development log.
- **`.out-of-scope/`:** main's.

### E. Downstream

1. SE runs `build` and produces the 2.1.0 bundle.
2. Agora: `install --dest harness/se` (bundle layout) → `cargo test` → commit to main → push. Whether to release v0.6.1 is asked separately.
3. SE-Codex: `install … --dest .agents/skills` → `python se.py test` → commit to `feat/se-v2-skills`, which updates PR #1.

## Who does what, in which order

1. **Claude:** `git merge origin/main` on `feat/skills-bundle`.
   - Conflicting hooks first keep main's Bash version, and settings point to Bash too, so that the merge commit works.
   - Other conflicts are resolved by A and D.
   - Run main's `bash .claude/hooks/selftest.sh` and the 2.0.0 unittest, then commit.
2. **GPT:** B and C in a new worktree.
   - Acceptance: every case of `selftest.sh` has a matching unittest that passes; the D3 cases pass; the B4 measurement is written down.
   - Merged into the branch after Claude's review.
3. **Claude:** the sync layout and skill ports in A2–A6, the downstream work in E, then the push.
4. Final acceptance:
   - `python -m unittest discover -s tests`
   - `sync_skills.py check --dest .claude/skills`
   - 156 tests in Agora, 92 tests in SE-Codex
   - PR #16 can be merged (`mergeable`)

## Not verified (goes into the PR)

- The real behaviour behind D1. One `claude -p` could confirm it, at the cost of the user's quota.
- The trigger test of maintenance contract #8 (`docs/eval/trigger-cases.md`). The core skill descriptions have never been tested for triggering in Claude Code. It needs many `claude -p` runs, so it is left for the user to decide.
