---
name: se-scheduling
description: The full procedure for breaking down work, dispatching it and coordinating parallel execution. Cuts work vertically into independently verifiable Processes and smaller parallel Threads, builds a ready queue and write locks, chooses execution units, verifies results and converges on delivery. Use when breaking work down, handling several subtasks in parallel, deciding whether to do something yourself or send it out, coordinating several agents or CLIs, or when parallel work hits deadlock, starvation or write conflicts.
metadata:
  tier: extended
---

# Scheduling

The full vocabulary of the execution model is in [`../../EXECUTION_MODEL.md`](../../EXECUTION_MODEL.md). The always-on constraints are in [`../../rules/dispatch.md`](../../rules/dispatch.md). This file is the **operating procedure**.

When you enter this skill you are the **Scheduler**. You own the hot path: decompose, dispatch, verify, converge. **You do not do Worker-level work, and you do not execute through the Supervisor.**

There are exactly three levels of execution unit:

```
Process   A unit that can be dispatched and verified on its own (full context isolation)
  └─ Thread     A smaller unit that can run in parallel inside a Process (read-only or no write conflict)
       └─ Coroutine  A method loaded into the same context (no isolation, no parallelism)
```

---

## Phase 0: Frame (cannot be skipped)

Before dispatching anything, state three things:

1. **The deliverable.**
2. **3 to 5 checkable success conditions.** If the request is too vague to write them, ask one question and stop. Do not start dispatching.
3. **The budget:** roughly how many dispatches and outside lookups. A starting point: `subtasks × 2 dispatches + 5 Supervisor consultations`.

> The budget is not a hard limit. It is the point beyond which overspending **may not be silent**. When it runs out, stop and report, and let a person decide whether to add more or wrap up.

Also **probe your connections**, all at once and not as you go: which CLIs exist, which MCP servers are alive, which API keys are set, how much the platform can run in parallel. If something is missing, say how to fix it and which fallback you will use. For details see `se-preflight`.

---

## Phase 1: Decompose

Cut the work vertically into short, complete, independently verifiable **Processes**. **Cut through every layer.** Do not cut horizontally (all the schema first, then the API), because no horizontal layer can be verified on its own.

### Four criteria

1. **Complete:** it delivers a result observable end to end, not one technical layer.
2. **Independently verifiable:** its acceptance criteria can be observed or reproduced directly.
3. **Fits in a new Process:** starting from zero context, it can read what it needs and still finish.
4. **Seams settled:** where the tests go is already confirmed.

If it does not fit, split it further. If it cannot be verified on its own, merge it upward.

### Before writing a spec for an unfamiliar codebase

When **the intent is clear but you do not know this repo's conventions**, do not write acceptance criteria from imagination. Send a read-only Thread (`thread-scout`) to report neighbouring implementations, existing patterns and where tests live. Then write the spec.

The limit: this only fills in **codebase knowledge**. **"I can't say what done looks like" is not solved here.** That intent has not formed yet. Use `se-discovery` or `se-clarify`; do not ask an agent to decide what you want.

### Process spec

The full template is [`templates/PROCESS_SPEC.md`](../../../templates/PROCESS_SPEC.md). The minimum form:

```markdown
# P<NN> - <title>

- Depends on: none / P<NN>
- Write lock: none / <files, modules or shared resources actually written>
- Suggested unit: Process / Thread / Coroutine

## Deliverable
What is true once this Process is done, described as user or system behaviour.

## Acceptance criteria
- An observable, operable, reproducible way to judge it.

## Internal Threads (optional)
Read-only subtasks that can run in parallel inside this Process. Do not list any with overlapping writes.
```

### Minimize dependencies (the step done wrong most often)

**Before decomposition is finished, maximize the number of initially ready Processes.**

Do not create a `Depends on` because of:

- Numbering or a suggested order
- Shared read-only code
- An unchecked "might conflict"

It is a real dependency only when **the later one needs something the earlier one produces or decides**.

> **A write conflict is not a dependency. It is a mutex.**
> If two Processes both change `src/auth/session.ts`, give them the same lock and let the scheduler run them one after the other. **Do not chain them with `Depends on`.**
> The difference: **a lock means they cannot run at the same time; a dependency means the order is fixed.** Marking a lock as a dependency invents a false critical path.

### When to split into Threads

Inside one Process, subtasks that **do not write to the working tree** or whose **writes never overlap** can run in parallel as Threads:

| Suits a Thread | Does not (keep it sequential inside the Process) |
|---|---|
| Broad search, locating things | Anything that writes to overlapping parts of the working tree |
| Multi-axis review (Spec, Standards) | Anything that needs the previous step's result to start |
| Checking several sources | Anything that touches a schema, migration or lockfile |

### Minimum standard for acceptance criteria

- "Implementation complete" is not an acceptance criterion. It only claims to be done.
- "Tests pass" can be **evidence**, but it does not replace the result the feature should achieve.
- If there is a user interface, the criteria must include an actual walkthrough, not just API responses.

---

## Phase 2: Build the ready queue

```
Ready Queue = { Process | every Depends on is complete ∧ every lock it needs is available }
```

Dispatch rules:

- **Dispatch everything that is ready, using all the parallelism the platform allows.** Do not hold back to be conservative.
- A small overlap in changes does not force you to run in sequence. If the work can be isolated and there is a clear way to merge, verify and undo, run in parallel.
- Serialize only for **a real dependency, shared data that cannot be isolated, a critical section, or a hard platform limit**.
- Whenever a Process finishes, is blocked or releases its write scope, **recalculate the ready queue at once** and dispatch what was unlocked.

### Deadlock and starvation

| Symptom | Fix |
|---|---|
| Two Processes wait for each other's output (deadlock) | A dependency is mislabelled or the cut is wrong. Split the dependency or merge them |
| A Process is always judged in conflict and never runs (starvation) | Its write scope is too wide. Split it, or give it an exclusive time slot |
| The ready queue is always empty | The dependencies form a straight line. Return to Phase 1 and cut again |

---

## Phase 3: Dispatch

### Choose the unit

```
Does it need isolation?
├─ No ──────────────────────────────────────── Coroutine (load the skill and do it yourself)
└─ Yes
   ├─ Read-only, no writes to the tree ─────── Thread
   └─ Writes to the tree, or needs a clean context ── Process
```

**Before the first dispatch, read** [`references/dispatch-contracts.md`](references/dispatch-contracts.md): what to send, the full Worker contract, what to record, choosing a model by difficulty, the escalation ladder and degraded mode.

Three things to remember here:

- **Before** each dispatch, record the actual agent, CLI, model and reasoning effort. If you cannot get a value, write `unknown`. **An expected value is not evidence of execution** (core rule 4).
- A write lock is a **boundary declaration**, not a file allowlist.
- Reviewers **do not switch models by difficulty**. Routing by difficulty saves money, and saving it on review invalidates the guarantee of the whole workflow.

---

## Phase 4: Verify

**Verification must touch the deliverable itself.**

Grepping the README, testing something next door, printing `True` and exiting 0, or checking once more that a file exists: **none of these prove anything**. Run the real command and read the real output.

For what "touching it" means for each kind of deliverable, and which evidence to keep, see [`references/verification-surfaces.md`](references/verification-surfaces.md).

Each result gets one of three verdicts:

| Verdict | Meaning | Action |
|---|---|---|
| **PASS** | It meets its own acceptance criteria, with reproducible evidence | Release its locks and recalculate the ready queue |
| **FIX** | It does not | **Dispatch again, naming the specific failure.** Do not hand-patch a substantial failure |
| **ESCALATE** | It falls outside the success conditions, or verification failed twice | Escalate to the Supervisor or a person |

**Never silently accept a partial pass.**

When Workers' results conflict, **resolve it explicitly; do not take the average.** Judge by this order of evidence:

1. Reproducible failures, and security or data risks
2. Approved specs and acceptance criteria
3. ADRs, formal standards and public contracts
4. Tests, types and execution evidence
5. Engineering experience and code smells

Personal preference alone does not support a conclusion.

---

## Phase 5: Escalate to the Supervisor

The Supervisor is a **read-only Thread running the strongest reasoning model** (`agents/thread-supervisor`). It handles strategy, critique of the decomposition, risk and taste. **It never executes.**

Escalate in only four cases. Otherwise keep it off the hot path:

1. Two Workers' results contradict each other beyond the context you have.
2. The same subtask has failed verification twice.
3. A judgement falls outside the success conditions.
4. The plan needs a structural change.

There are also two **mandatory consultations**: before the plan is final (critique the decomposition) and once the deliverable takes shape (taste and risk). After each one, say **what you changed and what you rejected**.

---

## Phase 6: Converge

- **Barrier:** only after every Process has a PASS, do one overall acceptance against the original request. Each part claiming completion does not make the whole work.
- If there is an interface to operate, actually open it and walk through the main flow. Automated tests and API calls only supplement this. If you cannot, say so, and **do not claim a pass** (see [`references/verification-surfaces.md`](references/verification-surfaces.md)).
- Finish with `se-spec-review`, then `se-quality-review`, `se-branch-lifecycle` and `se-epiphany`.

---

## Status board

After each dispatch step print one line per unit, so nobody has to ask where things stand:

```
T2: FIX → PASS | claude→codex | 1 retry
P4: DISPATCHED | opus-5/high | lock: src/auth/**
P5: BLOCKED    | waiting for P4 | reason: needs P4's schema decision
```

Fields: unit and number, status (PENDING, DISPATCHED, PASS, FIX, ESCALATED, BLOCKED), actual dispatch path, retries, locks held or awaited.

## Done when

- Every Process has a judgeable deliverable and acceptance criteria, with reproducible evidence.
- Dependencies are all real, and write conflicts are marked as locks.
- Every dispatch recorded its actual configuration (`unknown` where unavailable).
- The overall acceptance was run against the original request.
- If the budget was exceeded, work stopped and it was reported.
