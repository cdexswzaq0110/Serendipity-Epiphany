# P<NN> - <Process title>

A **Process** is a unit that can be dispatched and verified on its own. For the criteria see [`.claude/EXECUTION_MODEL.md`](../.claude/EXECUTION_MODEL.md).

---

- **Source**: <section> of `<path to the plan or spec>`
- **Depends on**: none / `P<NN>` (**only if it really needs that Process's output or decision**)
- **Write lock**: none / `<files, modules, schemas or shared resources it will actually write>`
- **Suggested unit**: Process / Thread / Coroutine (<one-sentence reason>)

> `Depends on` and `Write lock` are different things.
> A dependency fixes the order. A lock means they cannot run at the same time, in any order.
> **Marking a write conflict as a dependency invents a false critical path.**

## Deliverable

Describe what will actually be true when this Process is finished, **as user or system behaviour**.

Not "implement module X" but "after the user does A, they see B".

## Acceptance criteria

- <Something that can be observed, operated and reproduced>
- <Same>

> "Implementation complete" is not an acceptance criterion. It only claims that the work is done.
> "Tests pass" can be **evidence**, but it cannot replace the result the feature should achieve.
> If there is an interface, the criteria include actually using it.

## Test seam

<At which confirmed seam the tests go. An unconfirmed seam is not a valid place for a test.>

## Commands that must be run

```bash
<the actual verification commands>
```

## Internal Threads (optional)

Read-only subtasks that can run in parallel inside this Process. **Do not list any whose writes overlap.**

| Thread | What it does | What it reads |
|---|---|---|

---

## Execution record (filled in by the Scheduler)

| Field | Value |
|---|---|
| Unit | Process / Thread / Coroutine |
| Role | Worker / Supervisor |
| Actual agent / CLI | |
| Actual model | |
| Actual reasoning effort | |
| Locks held | |
| Difficulty and why | |
| Base SHA | |
| Review revision | |
| Status | PENDING / DISPATCHED / PASS / FIX / ESCALATED / BLOCKED |
| Retries | |

> If the actual model or reasoning effort cannot be found, write `unknown`. **An expected value is not evidence of execution.**
