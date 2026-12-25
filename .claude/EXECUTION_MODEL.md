# Execution Model

**Decomposition, dispatch and parallel coordination** are all named after the operating system's model of concurrency.

Not because it sounds good. Dependencies, context boundaries, conflicting file writes and quotas on outside resources really are scheduling and synchronization problems. Borrowing the vocabulary gives judgement a ready intuition: **you already know that two threads writing the same memory causes trouble.**

---

## 1. Decomposition

Work is split into exactly three levels. **A unit that can be dispatched on its own is a Process. A smaller parallel unit is a Thread.**

```
Workload (one round of work)
│
├─ Process ──────── A unit that can be dispatched and verified on its own
│   │               Fully isolated context; values pass by message (IPC)
│   │
│   ├─ Thread ───── A smaller unit that can run in parallel inside a Process
│   │               Its own context window, shared working tree, read-only or no write conflict
│   │
│   └─ Coroutine ── A method loaded into the same context; no isolation, no parallelism
│
└─ Process ──────── (independent of the previous one, or sharing only a write lock)
```

### Criteria

A **Process** must satisfy all four. Missing any means it was cut wrongly:

1. **Complete:** it delivers a result observable end to end, not one technical layer.
2. **Independently verifiable:** its acceptance criteria can be observed or reproduced directly. "Implementation complete" is not one.
3. **Fits in a new Process:** starting from zero context, it can read what it needs and still finish.
4. **Seams settled:** where the tests go is already confirmed.

If it does not fit in one Process, it was cut too coarsely. Cut again.
If it cannot be verified on its own, it was cut too finely. Merge it upward.

A **Thread** is a subtask inside a Process that **does not write to the working tree**, or whose **writes do not overlap other Threads'**. Typical examples: broad search, multi-axis review, checking several sources.

A **Coroutine** is not a unit of work but a **method**. Loading a skill is yielding into it, and it yields back when done.

### Minimize dependencies

When decomposing, **maximize the number of initially ready Processes**. Do not create a `Depends on` because of:

- Numbering or a suggested order
- Shared read-only code
- An unchecked "might conflict"

It is a real dependency only when **the later one needs something the earlier one produces or decides**.

> **A write conflict is not a dependency. It is a mutex.** If two Processes both change the same file, give them the same lock and let the scheduler run them one after the other. Do not chain them with `Depends on`.
>
> The difference: **a lock means they cannot run at the same time; a dependency means the order is fixed.** The wrong label invents a false critical path.

---

## 2. Dispatch

### Choose the unit

```
Does it need isolation?
├─ No ──────────────────────────────────────── Coroutine (load the skill, stay in the same context)
└─ Yes
   ├─ Read-only, no writes to the tree ─────── Thread
   └─ Writes to the tree, or needs a clean context ── Process
```

| Unit | Isolation | Parallel | Cost | When to use |
|---|---|---|---|---|
| **Coroutine** | None (same context) | No | Very low | You need a **method**, not isolation |
| **Thread** | Own context window, shared working tree | Yes | Low | Read-only fan-out: search, review, second opinion, gathering evidence |
| **Process** | Full (own context, own history) | Yes | High | One vertical slice; the boundary between planning and implementation |
| **Connection** | An outside resource | Limited by quota | Depends | CLI, MCP server, browser session, DB, API quota, GPU |

**The default is a Coroutine.** Threads and Processes have a start-up cost (rebuilding context, rereading files, merging results), so pay it only when isolation really buys something. "Splitting the work looks more professional" is not something isolation buys.

### Three roles

| Role | What it is | Does | Does not |
|---|---|---|---|
| **Scheduler** | The main Process | Decompose, dispatch, verify, converge | Do Worker-level work |
| **Supervisor** | A read-only Thread with the strongest reasoning configuration | Is consulted only at **commitment boundaries**: strategy, critique of the decomposition, risk, taste | **Never executes** |
| **Worker** | A member of the Thread pool or Process pool | Uses the cheapest configuration that passes verification | Approve its own work or pick up the next Process |

**Commitment boundaries:** escalate to the Supervisor in only these four cases. Otherwise it stays off the hot path:

1. Two Workers' results contradict each other beyond the available context
2. The same subtask has failed verification twice
3. A judgement falls outside the agreed success conditions
4. The plan needs a structural change

There are also two mandatory consultations: before the plan is final (critique the decomposition) and once the deliverable takes shape (taste and risk).

> **The model is a knob; the levels are what stays.** Model names change. "The Supervisor uses the strongest reasoning you can get, and Workers use the cheapest configuration that passes verification" does not.

### Dispatch record

Record **before** every dispatch: unit, role, actual agent or CLI, actual model, actual reasoning effort, locks held, and the basis for the difficulty.

If you cannot get a value, write `unknown`. **An expected value is not evidence of execution.**

---

## 3. Parallel coordination

### Ready queue

```
Ready Queue = { Process | every Depends on is complete ∧ every lock it needs is available }
```

- **Dispatch everything that is ready, using all the parallelism the platform allows.** Do not hold back.
- Whenever a Process finishes, is blocked or releases its write scope, **recalculate the ready queue at once**.
- Serialize only for a real dependency, shared data that cannot be isolated, a critical section, or a hard platform limit.

### Pools

A pool means **a limit, reuse and no leaks**.

| Pool | Members | Limit | Release | Forbidden |
|---|---|---|---|---|
| **Thread pool** | Read-only subagents | The platform's parallelism; use all of it | Ends after reporting a structured result, keeping no state | Members reading each other's conclusions (the first round must be independent) |
| **Process pool** | Independent tasks | The number of write scopes that can be safely isolated | Releases all write locks at the end and updates the ready queue | Two Processes doing git writes on the same branch |
| **Connection pool** | Outside resources | The resource's own quota | Returned after use | Acquiring without releasing (zombie sessions) |

### Three rules for the connection pool

Outside resources are not unlimited. An AI CLI has a concurrency and rate limit, an MCP server has connections and start-up cost, a browser session has a login, a DB or API has a connection limit, and a GPU takes one job at a time.

1. **Probe before use.** Do not just check that the command exists; it must really run.
2. **Record which backend was really used.** Keep each capability as an ordered list, "preferred ▸ fallback". Switching means changing the order, not rewriting the workflow.
3. **On failure, fall back and say so.** The most expensive part of a silent fallback is not performance. **You think you have a guarantee that you do not have.**

### Synchronization primitives

| Primitive | What it is here | If violated |
|---|---|---|
| **Ready queue** | Processes whose `Depends on` are all complete | Dispatching without recalculating: halfway through you find the prerequisite is not ready |
| **Mutex (write lock)** | Writes to the same file, module, schema, migration or lockfile; git writes on the same branch | Changes overwrite each other |
| **Semaphore** | Limit on parallelism: platform limit, API rate limit, number of GPUs | 429s, timeouts, throttling |
| **Critical section** | Irreversible operations: `push --force`, `reset --hard`, migration, deployment, deleting data | No way back |
| **Barrier** | The overall acceptance after every Process finishes | Each part claims completion, but the whole does not hold |
| **Fork / join** | Dispatch → converge on a conclusion | Fork without join: results scattered across Threads, integrated by nobody |
| **Race condition** | Two sessions move the same ref at once | Duplicate cherry-picks, mismatched branch tips |
| **Deadlock** | Two Processes wait for each other's output | Everything stops. Split the dependency or merge them |
| **Starvation** | A Process never runs because it is always judged in conflict | Shrink its write scope |
| **GIL** | **The user.** Decisions a person must make are serialized globally | Handing over three decisions at once blocks all three |

### Remember the GIL

A person's decision is a global lock. **Only one question should be waiting for an answer at any time.**

- Look up **facts** yourself (environment, code, documents, tools).
- Give people only **decisions**, one at a time, with a recommendation and its cost.
- When there are several gaps, ask only about those where a wrong guess means redoing the work (at most 3). State your other assumptions and carry on.

---

## 4. How the components map

| Component | In the execution model | Meaning |
|---|---|---|
| `rules/` | **Kernel** | Always present, inherited by every Process and Thread, cannot be turned off |
| `skills/` | **Coroutine library** | Yield into it in the same context, yield back when done |
| `agents/` | **Thread / Process templates** | Isolation, tool permissions and release are fixed at creation |
| Task / new session | **Process** | Own context, no shared memory |
| Subagent | **Thread** | Own context window, shared working tree |
| Handover text | **IPC message** | The only legitimate way to pass values between Processes. It must be serializable and self-contained |
| `CONTEXT.md` | **Shared memory segment** | Names and definitions shared by all. Changing it changes everyone's assumptions |
| `docs/lessons/` | **Persistent storage** | Survives across Processes; it is still there when they die |
| `.git/serendipity/journal.jsonl` | **Journal (as in a journaling file system)** | For when a Process **dies unexpectedly**. The hook writes checkpoints before that, and a restart compares them with reality (fsck) before resuming. See `se-resume` |
| Context window | **Memory** | Has a limit and can run out (OOM) |
| Compaction | **Swap** | Swapping out and back in loses fidelity. If you can start a new Process, do not swap |

### Memory management

| Concept | Rule |
|---|---|
| **High-water mark, about 120k** | If you approach it before decomposition is finished, write to a plan file and start a new Process. Do not push on |
| **OOM** | The context overflows. The symptom is the model forgetting things confirmed earlier |
| **Swap (compaction)** | Loses fidelity. Processes continue from **written output** (plan file, tests, commits), not conversation summaries |
| **Do not interrupt** | Explore → plan → decompose, all in one Process. Swap halfway and every later Process rests on summarized reasoning |
| **Must interrupt** | Between Processes. The implementation details of one are noise for the next |

---

## 5. Escalation and fallback

| Situation | Action |
|---|---|
| A Worker reports insufficient capability (**with reproducible evidence**) | A new Worker with a stronger configuration takes over the same Process and existing evidence |
| Already on the strongest configuration and still blocked | Keep investigating the actual blocker, or ask a person |
| A Thread cannot get the data it needs | Report the blocker; do not widen the scope by guessing |
| The preferred connection fails | Fall back and **say which one it changed to**. Never switch silently |
| A role has no available path at all | The Scheduler stands in with the same budget. Mark the output `[degraded: <role>]` and state that context isolation no longer holds. **At most one role** |
