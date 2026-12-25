# Coverage Comparison for 2.2.0: An External Harness, Two Courses and Real Runs of Agora

> The method follows L0006: compare first, then decide what to add. Every always-on item needs failure evidence (maintenance contract #6), so this time **nothing was added to the always-on content**. All gaps were filled in skills that load on demand, or in lessons.

## Sources

| Code | Source | Kind |
|---|---|---|
| G | [claude-Godzilla-z](https://github.com/Zenobia000/claude-Godzilla-z): PLAYBOOK, golden rules, code review, WORKFLOW | External harness |
| C | A 20-hour AI agent course (`awesome-ai-agent-tutorials-2026`): M5 workflow vs agent, AGENTS.md, M8 interviews | External course |
| S | Stanford CS329Z Engineering AI Agents (Fall 2026, cs329z.stanford.edu): L5 harness, L8 multi-agent, L9 optimization, L13 / L15 evaluation, L17 security | External course |
| A | [Agora](https://github.com/cdexswzaq0110/Agora) v0.8.2–v0.9: a coding agent orchestration tool that uses this bundle, run with real models on 2026-11-30 | Our own failure evidence |

## Comparison

| Source | Item | State in 2.1.0 | What we did |
|---|---|---|---|
| G | One question before work to choose a route (A just do it / B plan / C explore) | Covered: A / B / C / D in `RUNBOOK.md` (with an extra D, gather evidence first) | Nothing |
| G | Vertical slices: complete, verifiable alone, fit in a new context | Covered: vertical slices in `se-design`; one line in `se-technical-design` | **Strengthened** `se-technical-design` (evidence from A) |
| G | Golden rules: claim completion with evidence, smallest change, protect the user's work | Covered: `rules/evidence-grades.md`, `se-minimal-implementation`, the discard protection hook | Nothing |
| G | Stable IDs linking requirement, acceptance, implementation and evidence | Covered: stable AC numbers in `se-work-order` | Nothing |
| G | Review spec and standards as two separate axes | Covered: `se-spec-review` → `se-quality-review`; the quality review does not see the spec verdict | Nothing |
| G | A rule stays only with failure evidence | Covered: `ABLATION.md` (an original practice of this setup) | Nothing |
| G | Write only documents that save somebody a round trip | Covered: `templates/` are used when needed, with no duty to fill them in | Nothing |
| C | Fixed steps become a workflow; use an agent only when the next step depends on the result | Covered: "first ask whether a model is needed" in `se-minimal-implementation`, `EXECUTION_MODEL.md` | Nothing |
| C | Every write goes approve → execute → verify; loops have a limit | Covered: deterministic gates in hooks, the three-strikes rule in `se-debug` | Nothing |
| S | Four-part evaluation cases, hidden graders, pass@k / pass^k, LLM judges | **Gap:** 0 mentions in the repo | **New** `se-agent-eval` (evidence from S + A), L0019 |
| S | Prompt injection, red teaming, output guardrails | **Gap:** 0 mentions in the repo | **Left out:** this setup has not met a matching failure. It stays a candidate until it does |
| S | Optimization (GEPA, MIPROv2, GRPO) | Gap | **Left out** as a separate capability. Step 8 of `se-agent-eval` only requires error analysis before changing the prompt, and separate tasks for tuning and reporting. Optimizing weights is outside a coding harness |
| S | Multi-agent: isolation by worktree, a task ledger | Covered: Process in `rules/dispatch.md`, `se-scheduling` | Nothing |
| S | Context engineering and memory | Covered: slimmer context (PR #15), memory admission, the lesson ledger | Nothing |
| A | Tasks cut by layer with tests last → the first slices could not be verified alone, 34.4 minutes | Partly covered (see vertical slices under G) | **Strengthened** `se-technical-design`: one line each in verification and anti-patterns |
| A | A CLI started from an agent session inherited the host environment, authentication failed, a whole round wasted | Partly covered: `se-preflight` dealt only with Windows / WSL | **Strengthened** `se-preflight`, L0018 |
| A | A test question written up as the user's project; numbers copied from a second-hand document | Close: L0008 / L0010 say that self-descriptions need cross-checking | **New** L0017 (sources for external material) |
| A | Claiming reliability from a single working example | Gap (same as evaluation under S) | Merged into `se-agent-eval`, L0019 |
| A | Look at the environment first when analysing requirements, use only installed packages | Covered: "installed dependency" on the ladder in `se-minimal-implementation`, "look up conventions read-only first" in `se-work-order` | Nothing |
| A | At most 3 slices, "verification command" in the document as a fallback, `docs/agora/` is not project content | Specific to Agora | **Left out:** parameters of that tool, not general rules |

## Result

Counted from the table above (20 rows):

- 11 rows were already covered and changed nothing.
- 3 rows strengthened the body of an existing skill (`se-technical-design` twice, `se-preflight` once). Descriptions did not change, so maintenance contract #8 is not affected.
- 3 rows led to something new. Together with the L0018 above: 1 extended skill (`se-agent-eval`) and 3 lessons (L0017–L0019).
- 3 rows were left out (no failure evidence for prompt injection, weight optimization out of scope, parameters specific to Agora), with reasons in the table.

## Not verified

- The trigger rate of `se-agent-eval`: group F in `docs/eval/trigger-cases.md` is written but has not been run.
- The comparison with external items was made by reading documents. For G, the version read on 2026-11-30 counts.
