# Serendipity - Epiphany

**The wisdom you suddenly gain when chance puts a problem in your way.**

This is an engineering harness for Claude Code: standing constraints, on-demand skills, dispatch templates, deterministic gates and verification loops. It assumes you will keep hitting the same kinds of problem. So besides getting work done, it also looks after **keeping what each collision taught you**.

## Starting a round of work

**There is no fixed command sequence.** Capabilities load when the task matches, or when you start one with `/skill-name`.

| What you want to know | Where |
|---|---|
| How a round really runs: A just do it / B plan a round / C clear the fog first / D gather evidence first | [.claude/RUNBOOK.md](.claude/RUNBOOK.md) |
| How work is split, assigned and synchronized (Process / Thread / Coroutine / Pool) | [.claude/EXECUTION_MODEL.md](.claude/EXECUTION_MODEL.md) |
| Who owns correctness at each level (PM / UX / SA / Architect / SD / DBA / Dev / QA / DevOps) | [.claude/ROLE_MODEL.md](.claude/ROLE_MODEL.md) |
| How rules, skills and agents work together | [.claude/WORKFLOW.md](.claude/WORKFLOW.md) |
| Which skill loads when, and how to tell similar ones apart | [.claude/skills/INDEX.md](.claude/skills/INDEX.md) |
| What must not break when changing this setup itself | [.claude/rules/harness-maintenance.md](.claude/rules/harness-maintenance.md) (loads automatically when you do) |
| Why each rule in this setup exists | [docs/DESIGN_RATIONALE.md](docs/DESIGN_RATIONALE.md) |

## Default rhythm

1. **Branch before touching code.** If you are on main, create a branch yourself; it is reversible, so do not ask. Leave uncommitted changes that are not part of this task as they are. Stop to ask only when existing work would be overwritten or discarded.
2. **Climb the minimal implementation ladder before writing code:** not needed > already exists > standard library > platform feature > installed dependency > one line > smallest thing that works (`se-minimal-implementation`).
3. **If a skill applies, load it before acting.** Do not stack several workflow skills on one task.
4. **Every conclusion carries an evidence grade:** `confirmed`, `inferred`, `candidate`, `unknown` or `unverified`. Choose one and leave no bare claims (`rules/evidence-grades.md`).
5. **Choose the unit before dispatching.** No isolation needed: Coroutine (load a skill). Read-only fan-out: Thread. Writing to the working tree or needing a clean context: Process (`rules/dispatch.md`).
6. **A prototype follows the happy path.** Make it work and verifiable first. Do not front-load every regulation, permission and edge case.
7. **Leave a lesson at the end.** If this round taught something the next round will need, write it in `docs/lessons/` (`se-epiphany`).

Prototype, tear down, rebuild is the normal path, not a defect. When things conflict, the result the user directly asked for and `.claude/rules/core-rules.md` come first.

## Bringing this into a new project

Copy `.claude/` and the `templates/` you need, then run `/se-bootstrap` to produce that project's own `CLAUDE.md` and `CONTEXT.md`. Finish with the scripted acceptance in `templates/_meta/bootstrap_check.sh`.

You can also install it as a plugin (`claude --plugin-dir <this repo>`). That gives you the skills, agents and hooks, **but not the standing rules**.

**Do not copy this file over as it is.** It describes Serendipity itself.
