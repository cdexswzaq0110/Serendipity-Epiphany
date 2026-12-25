# Dispatch Contracts

Read this only when you are about to hand work out. The rules for slicing and the ready queue are in `SKILL.md`.

## What to send (complete every time, no placeholders)

- The actual project location, project instructions and the code directly related to this Process
- The approved spec, this Process, `CONTEXT.md` and related ADRs
- The actual branch and SHA
- Deliverable, acceptance criteria, test seams and commands that must be run
- **The write locks this Process holds** and any known parallel conflicts

A write lock is **not a file allowlist**. It declares a boundary. It tells the Worker "these places are yours; report before going beyond them", not "you may only touch these files".

## Worker contract

When sending a Process or Thread to implement something, include this verbatim:

```text
You are the temporary Worker for this Process, and responsible only for finishing this one.

Use the execution configuration the Scheduler chose; do not switch it yourself. Before
starting, climb the minimal implementation ladder (se-minimal-implementation). Use TDD
where it applies. Load se-debug only when you hit an unexpected error.

Within the approved scope, make the technical decisions you need. Public interfaces, data
models and architecture may change as the approved content allows, but may not go beyond the
approved result. If you need to touch another Process's lock, change the requirement or
handle an irreversible risk, stop and report to the Scheduler.

Deliver the smallest complete implementation, with verification in proportion to the risk.
Leave one runnable check for non-trivial logic. Where you deliberately cut a corner, leave a
`DEBT: <ceiling>. Upgrade: <trigger>` marker.

Do not dispatch reviewers, approve your own work, pick up the next Process, or
commit, push, merge or rebase without explicit permission. Keep any user changes already in
the working tree.

When finished, report: baseline, review revision, diff, file list, summary of changes,
acceptance commands, exit codes, key output and known risks. Then freeze the snapshot.

When you receive findings, reproduce each one. A finding is a claim to be verified, not an
order to follow. If it holds, fix it. If not, provide a reproducible counter-example or the
smallest test that would settle it, and return it to the original reviewer. Do not accept
blindly to close the matter, and do not keep arguing without new evidence.
```

If the platform supports it, let the same agent do the fix and the recheck. If not, use a new isolated agent and give it the **complete snapshot and existing evidence**, so it does not have to reconstruct everything from fragments.

## Reviewer contract

See Phase 3 of the two-axis review in `se-spec-review`. The Scheduler is responsible for only one thing: **give the same frozen snapshot to Reviewer A and Reviewer B, and make sure they do not consult each other in the first round.**

## Recording a dispatch (core rule 4)

Record **before** each dispatch:

| Field | Notes |
|---|---|
| Unit | Coroutine, Thread or Process |
| Source of settings | Default routing, or the actual path of the config file |
| Role | Worker, Reviewer A, Reviewer B or Supervisor |
| Actual agent or CLI | Which one was really used |
| Actual model | |
| Actual reasoning effort | |
| Locks held | |
| Difficulty and reason | Workers only. For reviewers write "difficulty routing does not apply" |

If you cannot get the actual model or effort, write `unknown`. **Do not use an expected value as evidence of execution.**

## Choosing a model by difficulty

| Condition | Configuration |
|---|---|
| Clear, local and low-risk, with a neighbouring implementation to follow and quick verification, and **no** cross-module design, schema, migration, permission, security, data risk or public interface | A faster available model |
| Anything else, or the difficulty is uncertain | The most capable available model |

Reviewers **do not switch models by difficulty**. They use the default of the actual reviewer backend. Routing by difficulty saves money, and saving it on review invalidates the guarantee of the whole workflow.

If the user has specified a model, **do not apply** difficulty routing. You may mention once before the first dispatch that removing the model setting restores automatic routing, but **do not wait for a reply**; continue with the user's setting.

Fixing only the CLI does not turn off difficulty routing. The CLI and the model are routed separately.

## Escalation ladder

| Situation | Action |
|---|---|
| The Worker gives **reproducible** evidence that its capability is not enough | A new Worker with a stronger configuration, given the same Process and existing evidence |
| A valid finding proves the core approach cannot work | Same |
| The same valid finding remains after a fix | Same |
| Already on the strongest configuration and still blocked | Keep investigating the actual blocker, or ask a person |
| An external skill or CLI is unavailable | State the actual status briefly and meet the same responsibility with what is available. If two isolated reviewers are not possible, **report the actual blocker**; do not pretend it was done |

## Degraded mode

When a role has no available path at all:

1. Explain how to set it up.
2. Offer a fallback: the Scheduler stands in for that role, **with the same budget**.
3. Mark affected sections and the final result `[degraded: <role>]`, and state that **context isolation no longer holds**.

A fallback covers **at most one role**. With two or more unavailable there is no team any more. Say so, and continue as ordinary single-model work.

This is the **only exception** to "do not do Worker-level work".
