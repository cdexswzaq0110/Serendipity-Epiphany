# Changelog

## 3.0.0 — 2026-12-25

**The whole repo is now in English:** skills, always-on rules, agents, hook messages, tools, templates, tests and documents. The Chinese README is kept as [`README.zh-TW.md`](README.zh-TW.md). Skill, agent, hook, file and environment variable names did not change.

Why a major version: every skill `description` was rewritten, and the description decides when a skill triggers. If you need the Chinese text, stay on 2.2.0.

**Not only a translation: the content of some references changed.** In `se-technical-design` and `se-system-design` (they share the same reference files):

- Retry only when repeating is safe. The Chinese text said to retry every timeout and 5xx.
- New: four classes of write, "at least once or at most once", and late success (a payment confirmed after its reservation expired).
- New in estimation: formulas, peak factors, rough limits for one node and sizing a waiting room.
- Data layer: the fixed threshold of about 50 TiB for sharding is gone. The conditions are now "tuning is exhausted" plus size, write rate or region.
- `se-system-design/SKILL.md` was restructured into three modes.

Two smaller additions: the table of splits that `se-ml-lifecycle` referred to but never had, and the five evidence grades inside the `se-feasibility` reference, so it can be read without the rules.

Fixed along the way:

- `templates/_meta/bootstrap_check.sh` could never pass. It required exactly 6 rule files when there are 7, and it counted table rows in `CONTEXT.md` while the template uses `**Term**:` entries. It now checks the six always-on rules by name and counts defined terms.
- Paths such as `.claude/skills/extended/…` in the templates and docs were wrong since the flat layout of 2.1.0. They now point to `.claude/skills/<name>`.
- Rule 8 of the maintenance contract pointed to `eval-bar.md`, which no longer existed.
- Several places used "Process" where the text meant a ticket or a node. The original meaning is restored.
- Outdated numbers in the documents (always-on lines, skills, agents) were corrected.
- `docs/eval/run_eval.py` ignored group F of the trigger cases, so it could never be run. It is now parsed.
- `run_eval.py` recognized only "Not logged in". An expired login or a usage limit would have been scored as FAIL. It now stops without scoring.
- `run_eval.py` also measured the person running it. It now leaves out the personal CLAUDE.md, skills, memory and git status.
- `capabilities.py` listed some blocking hooks as "always". It now shows their real mode.
- The version in `.claude-plugin/plugin.json` had stayed at 2.1.0. It now matches `skills/VERSION`.

Not verified:

- A trigger rate for most skills. The English cases were run once: **12/17 cases, 27/34 runs** ([run log](docs/eval/trigger-cases.md#run-log)). Only `se-resume` has enough independent cases to count. Known miss: "review it for me" loads the built-in `code-review`, not `se-spec-review`.
- Whether the English descriptions trigger better or worse than the Chinese ones. That needs both editions under the same conditions.
- The end-to-end benchmark. All numbers in the README and `docs/eval/` were measured with the Chinese edition.

`docs/eval/runs/*.json` is raw evidence and is kept unchanged, so parts of it are in Chinese. A few test cases also keep Chinese input on purpose, to check UTF-8 handling on Windows.

## 2.2.0 — 2026-12-01

Failures from real runs of Agora (a coding agent orchestration tool that uses this bundle) on 2026-11-30, plus four sources, were compared for coverage first (L0006), and only the gaps were filled. For the table, the items left out and why, see [`docs/design/2026-12-01-v2.2-coverage/`](docs/design/2026-12-01-v2.2-coverage/README.md). Nothing was added to the always-on content.

- **New extended skill `se-agent-eval`:** design an evaluation for an LLM feature or a coding agent. Four-part cases, a hidden grader, checking the grader first with a reference solution and with "do nothing", k repeated runs reported as pass@1 / pass^k, measuring false completion, calibrating an LLM judge, and error analysis before changing the prompt. An example is in `references/worked-example.md` (Agora's 12-task evaluation set).
- **`se-technical-design`:** one line each added to verification and anti-patterns. Every slice goes through all layers, brings its own tests and can be verified alone, and the first slice must already run and be testable. Do not cut by layer, and have no slice that only writes tests. Evidence: Agora cut by layer into 4 tasks with tests last, and none of the first slices could be verified alone (34.4 minutes). Body only; the description did not change.
- **`se-preflight`:** nested execution added to environment isolation. A CLI started inside an agent session inherits the host's environment and login (L0018). Body only.
- Lessons: **L0017** (a test task is not a project: trace every line written for the user to a source), **L0018** (nested execution inherits the host's login), **L0019** (one working example is not an evaluation).
- Trigger cases: group F added (F1 comes from a real conversation).
- Not verified: the trigger rate of `se-agent-eval` (maintenance contract #8; group F has not been run).

## 2.1.0 — 2026-11-18

Integrated 2.0.0 with PRs #6–#15 on main. 2.0.0 had been branched from PR #5 (the local clone was behind) and missed the 26 commits after it. This version keeps all behaviour of main and takes only the structure from 2.0.0. The design, GPT's red team and the final plan are in [`docs/design/2026-11-18-v2.1-integration/`](docs/design/2026-11-18-v2.1-integration/).

- **All behaviour of main is kept:** memory admission, general capability (`capabilities.py`, `se-acquire`, the promotion gate for candidate skills, `mine.py`), checkpoint and resume (`checkpoint.py`, `se-resume`), the learning signal, the end-to-end benchmark, the maintenance contract loaded by path, discard protection, and the modes and environment variables of 8 hooks.
- **The harmful rule that 2.0.0 had brought back is gone again:** the always-on content no longer says "stop and ask when on main". `473d4cc` had shown it to be harmful in the end-to-end benchmark. It is main's version again: create a branch yourself, without asking.
- **Flat layout for Claude Code:** `install --layout flat` puts every skill at `.claude/skills/<name>/`. 2.0.0 installed extended skills under `.claude/skills/extended/`, where Claude Code may not find them. The default `bundle` layout is unchanged and Agora still uses it.
- **v1 skills replaced by core skills were merged into them:** `se-minimal-change`, `se-two-axis-review` and the v1 versions of `se-debug` and `se-feasibility`. Their full text moved unchanged to `references/` of the matching core skill, and agent preloads and all references now use the core names. Retired names are listed in `skills/extended/superseded.json`.
- **Improvements main made to v1 skills were ported to the core:**
  - `se-debug` adds external signals;
  - `se-minimal-implementation` adds "first ask whether a model is needed" and "create a branch yourself when on main";
  - `se-work-order` adds "in an unfamiliar codebase, look up conventions read-only first" and "verification must touch the deliverable".
- **Hooks rewritten in Python:** every gate keeps its own entry point, with the same modes, environment variables and exit codes as main. Main's `selftest.sh` moved unchanged to `tests/hooks_selftest.sh`, now calling the Python versions, plus 4 canonical router cases: 139/139. It caught 3 real bugs during the rewrite. Hook latency for an ordinary Bash call: 75 ms in Python, 89 ms in main's Bash. In other projects, router and promote still check and write `.claude/skills`. For the version GPT delivered and what the review found, see design documents 04 and 05.
- New extended skills `se-acquire` and `se-resume`. `se-epiphany` uses main's description, whose triggering had been measured.
- Lessons: L0006 (cp950) of 2.0.0 was renumbered **L0015**. New: **L0016** (branch from the remote's default branch; 2.0.0 was branched from an outdated local clone).
- Not verified: the trigger rate of the core skill descriptions in Claude Code (maintenance contract #8; B1–B3 in `docs/eval/trigger-cases.md` use the new names but have not been rerun).

## 2.0.0 — 2026-11-17

- Created `skills/`, a canonical Agent Skills bundle: 9 core skills and an optional extended tier.
- Added a reproducible sync tool (`build` / `install` / `check`) and a manifest with normalized SHA-256 hashes.
- `.claude/skills/` became install output and is no longer maintained by hand.
- Hooks moved from Bash to cross-platform Python. A normal rejection fails closed, an internal error blocks only high-risk operations, and there is a one-time break-glass.
- Shortened `CLAUDE.md`, `AGENTS.md` and the README. Lessons are written only when they have value across rounds.

### Skill migration

| Old name | 2.0 core name |
|---|---|
| `se-discovery`, `se-clarify`, `se-design` (problem definition) | `se-problem-definition` |
| `se-feasibility` | `se-feasibility` |
| `se-sdlc` (requirements) | `se-product-contract` |
| `se-system-design` | `se-technical-design` |
| None | `se-work-order` |
| `se-minimal-change` | `se-minimal-implementation` |
| `se-two-axis-review` (spec axis) | `se-spec-review` |
| `se-two-axis-review` (engineering axis) | `se-quality-review` |
| `se-debug` | `se-debug` |

The full old versions were kept in `skills/extended/` for anyone who needs the complete workflow.
