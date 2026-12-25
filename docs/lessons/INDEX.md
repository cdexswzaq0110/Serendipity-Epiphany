# Lesson Ledger Index

**One line per lesson. The content stays in its own file.**

This index is read on every recall, so its length is a cost. For how to maintain it, see [`.claude/skills/se-epiphany`](../../.claude/skills/se-epiphany/SKILL.md).

## Current

| ID | In one sentence | tags | outcome | hits |
|---|---|---|---|---|
| [L0001](0001-ablation-first-run.md) | Always-on rules only grow unless a mechanism removes them | ablation, rules, prompt | useful | 0 |
| [L0002](0002-hook-silent-failure-windows.md) | A gate fails by silently letting things through; prove that it blocks first | hooks, windows, gate | useful | 1 |
| [L0003](0003-eval-harness-pitfalls.md) | Measure the ruler first: the first number usually measures the tool | eval, measurement, method | useful | 0 |
| [L0004](0004-powershell-destroys-utf8-source.md) | Do not read or write source with PowerShell; it destroys non-ASCII for good | windows, encoding, tool choice | useful | 0 |
| [L0005](0005-your-checker-is-the-first-suspect.md) | When something reports "broken", the first suspect is your own check | measurement, judging, debugging | useful | 1 |
| [L0006](0006-external-practice-lists-need-a-coverage-diff.md) | Compare an external best-practice list for coverage before adding anything | external source, coverage, always-on | useful | 0 |
| [L0007](0007-memory-layer-needs-a-trust-boundary.md) | Memory is configuration, so outside content needs a boundary, not just judgement | memory, trust boundary, pollution | useful | 0 |
| [L0008](0008-hand-written-self-description-is-the-part-that-lies.md) | In a self-description, the hand-written part is the part that lies | self-model, generation, consistency | corrected → L0010 | 0 |
| [L0009](0009-a-prefilter-is-not-a-gate.md) | A prefilter is not a decision: a hook's if fires too often, so the script must decide again | hooks, gate, prefilter | useful | 0 |
| [L0010](0010-a-value-nobody-cross-checked-is-the-one-that-lies.md) | What lies is not the hand-written part but the part nobody cross-checked | self-model, consistency, cross-check | useful | 1 |
| [L0011](0011-no-end-marker-means-crashed-only-to-the-successor.md) | No end marker means "crashed" only in the eyes of whoever takes over | resume, interruption, distributed | useful | 0 |
| [L0012](0012-a-broken-checker-breeds-a-ritual.md) | A broken checker breeds a ritual: verify the belief behind a repeated action | superstition, judging, mining | useful | 0 |
| [L0013](0013-a-careful-rule-has-a-cost-only-an-ab-can-see.md) | A careful rule has a cost too, visible only in an end-to-end comparison | end-to-end, benchmark, cost of rules | useful | 0 |
| [L0014](0014-one-shot-destruction-needs-a-gate-not-a-rule.md) | An action that can destroy the user's work once needs a gate, not rule text | guardrail, hooks, user's work | useful | 0 |
| [L0015](0015-hook-output-cp950-on-zh-tw-windows.md) | A script whose output other programs read must set stdout to UTF-8 itself | hooks, windows, encoding | useful | 0 |
| [L0016](0016-branch-from-the-remote-not-the-local-clone.md) | Branch from the remote's default branch, not from the local copy | git, branch, baseline, integration | useful | 0 |
| [L0017](0017-a-test-task-is-not-a-project.md) | A test task is not a project: trace every line written for the user to a source | external material, provenance, evidence | useful | 0 |
| [L0018](0018-a-cli-spawned-inside-an-agent-session-inherits-its-login.md) | A CLI started inside an agent session inherits the host's environment and login | environment, child process, login | useful | 0 |
| [L0019](0019-one-working-example-is-not-an-evaluation.md) | One working example is not an evaluation: test the grader, then measure false completion | evaluation, agent, baseline | useful | 0 |

Cross-project lessons live in the global ledger (`python .claude/tools/lessons.py list`). There is currently 1: G0001 (from L0005).

## Promoted (`outcome: promoted`)

| ID | Promoted to | Date |
|---|---|---|
| - | - | - |

## Archived

Moved to `archive/` after being replaced through `supersedes` or becoming invalid.

| ID | Reason | Replaced by |
|---|---|---|
| - | - | - |

---

## Statistics

- Current: 19 (1 of them `corrected`: L0008, replaced by L0010, content kept)
- Passed VALIDATE: 1 (L0010, first really used on 2026-09-23, when it caught an error)
- Until the next review: 1 (triggered at 20)
- `no-trigger` (no condition for becoming invalid): 0

The lessons were translated into English in 3.0.0. Facts, numbers and dates are unchanged. Quotations from transcripts that were originally Chinese are translated.
