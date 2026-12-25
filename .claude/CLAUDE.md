# Components and Maintenance Rules

The introduction is in the root [`CLAUDE.md`](../CLAUDE.md). What each component is responsible for, and the eight maintenance rules **for changing this setup itself**, are in [`rules/harness-maintenance.md`](rules/harness-maintenance.md). That file loads automatically when you read files under `.claude/`, `docs/lessons/` or `docs/eval/`, and takes no context during ordinary coding.

Design principle: **thick skills, thin runtime.** The always-on part holds only constraints that apply to every piece of work and differ from the model's default behaviour.

## Runtime context

Do not write conversation or subagent summaries into shadow documents inside the project. Claude Code's session and task mechanisms handle temporary state. What deserves long-term keeping goes to `docs/lessons/`, ADRs, template documents or test evidence.

Purely transitional handover notes go in the OS temp directory, **not in the repo**.
