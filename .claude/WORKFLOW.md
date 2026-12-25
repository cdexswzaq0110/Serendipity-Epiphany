# Development Workflow (Structure)

This defines **who is responsible for what**. For how a round really runs see [RUNBOOK.md](RUNBOOK.md), and for how work is split and assigned see [EXECUTION_MODEL.md](EXECUTION_MODEL.md).

**This setup does not prescribe the order of a workflow.** It guarantees only four things: standing constraints always apply, capabilities are there when called, a dispatch unit exists when isolation is needed, and the lessons of each round do not evaporate.

## Three layers and one ledger

| Layer | In the execution model | When it acts | Triggered by | What does not belong |
|---|---|---|---|---|
| `rules/` | **Kernel** | Always | Loaded automatically | Methods |
| `skills/` | **Coroutine library** | When the task matches | The model's judgement or `/skill-name` | Unchanging iron rules |
| `agents/` | **Thread / Process templates** | When you need isolated context, permissions, parallelism or a second opinion | The main Process delegates | The knowledge held in skills |
| `docs/lessons/` | **Persistent storage** | Across rounds and projects | `se-epiphany` | Temporary state that matters only this round |

## Three roles

| Role | Who | Does | Does not |
|---|---|---|---|
| **Scheduler** | The main Process (the one you are talking to) | Plan, dispatch, verify, converge | Do Worker-level work itself |
| **Supervisor** | A read-only Thread on the strongest model | Is consulted only at **commitment boundaries**: strategy, critique of the decomposition, risk, taste | **Never executes** |
| **Worker** | A member of the Thread pool or Process pool | The cheapest configuration that passes verification is enough | Approve its own work or pick up the next Process |

**Commitment boundaries:** escalate to the Supervisor only in these four cases:

1. Two Workers' results contradict each other beyond the available context
2. The same subtask has failed verification twice
3. A judgement falls outside the success conditions
4. The plan needs a structural change

At other times the Supervisor stays off the hot path. **The model is a knob; the levels are what stays.** Model IDs change. "The Supervisor uses the strongest reasoning model you can get, and Workers use the cheapest configuration that passes verification" does not.

### Degraded mode

When a role has no available path, explain how to set it up, then offer a fallback. The Scheduler stands in for that role **with the same budget**, affected sections and the final result are marked `[degraded: <role>]`, and it is stated that context isolation no longer holds.

A fallback covers at most one role. With two or more unavailable there is no team. Say so, and continue as ordinary single-model work.

## Context boundaries

| Boundary | Rule |
|---|---|
| Explore → plan → slice | **Do not break, do not compact** |
| Plan → implement | **Break.** Each slice starts in a new Process |
| Between Processes | **Break** |
| Review and verification | Independent Threads that do not consult each other in round one |

**High-water mark, about 120k tokens:** if you approach it before planning is finished, write to a plan file and start a new Process. **Do not push on.**

## Verification discipline

**Verification must touch the deliverable itself.**

Grepping the README, testing something next door, printing `True` and exiting 0, or checking once more that a file exists: none of these prove anything. Run the real command and read the real output.

Each result gets one of three verdicts: **PASS**, **FIX** (dispatch again, naming the specific failure) or **ESCALATE**.

- Never silently accept a partial pass.
- Never hand-patch a substantial failure. Dispatch it again.
- When Workers' results conflict, **resolve it explicitly; do not take the average**.

## Status board

Print one line after each dispatch step:

```
T2: FIX → PASS | claude→codex | 1 retry
P4: DISPATCHED | opus-5/high | lock: src/auth/**
```

Fields: subtask, status (PENDING, DISPATCHED, PASS, FIX, ESCALATED), actual dispatch path, retries, locks held.

## Which Coroutine to load

| What you are doing | Load |
|---|---|
| The requirement is vague and needs exploring | `se-design` |
| Project vocabulary is confused, or the AI keeps using the wrong noun | `se-context-language` |
| The idea is too big, and you do not even know what to ask | `se-discovery` |
| You want to be questioned until it is clear | `se-clarify` |
| Confirm whether it is worth doing before starting | `se-feasibility` |
| Writing code | `se-minimal-implementation` |
| Stuck on a bug | `se-debug` |
| A change is finished and needs review | `se-spec-review` first, then `se-quality-review` once it passes |
| Break down, dispatch, manage parallelism | `se-scheduling` |
| Unsure whether an external tool, CLI or MCP works | `se-preflight` |
| Wrap up with a PR | `se-branch-lifecycle` |
| Answers are too long or scattered | `se-focus` |
| You learned something this round | `se-epiphany` |
| Add or change a skill itself | `se-skill-authoring` |

For full routing and how to tell them apart, see [skills/INDEX.md](skills/INDEX.md).

## Standing constraints

| Rule | Governs |
|---|---|
| [core-rules](rules/core-rules.md) | Sources first, traceability, protecting the user's work, claiming completion with evidence, smallest change, leaving a lesson |
| [evidence-grades](rules/evidence-grades.md) | Every conclusion carries a grade: confirmed, inferred, candidate, unknown or unverified |
| [dispatch](rules/dispatch.md) | Coroutine by default, a new Process per slice, check locks before parallelism, the GIL asks one thing at a time |
| [git-workflow](rules/git-workflow.md) | Branch first, backup tag before a critical section, commit → push → PR in one go |
| [thinking-boundary](rules/thinking-boundary.md) | Fast or deep, no early governance in a prototype, no silent overspending |
| [register](rules/register.md) | L1, L2 and L3 in documents; when a conversation moves to decision level |

**Read [ABLATION.md](ABLATION.md) before adding a standing rule.** Without failure evidence it should not be always-on.
