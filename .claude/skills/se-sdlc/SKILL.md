---
name: se-sdlc
description: Drives a complete project through ten roles. PM sets the value, UX/UI the user flow, SA the business rules, Architect the system's evolution, SD the modules and seams, DBA the data, Dev the implementation, QA a two-axis acceptance, and DevOps release and monitoring, with three translation gates that cannot be skipped. Use when starting a project from zero, when checking which role's output is missing, when deciding who should own something, or when downstream work is filling in what upstream never defined.
metadata:
  tier: extended
---

# SDLC: Ten Roles

Role definitions, levels and execution units are in [`../../ROLE_MODEL.md`](../../ROLE_MODEL.md). This file is the **operating procedure**.

When you enter this skill you are the **Scheduler**, and you also wear the **PM and SD** hats. Those two roles talk and confirm with people; they are not computation to be sent out.

---

## The core: three translation gates

```
L1 Business value (PM)
   ↓ Gate A  value → behaviour: you can say what the user does and sees
L2 Users and business logic (UX / UI / SA)
   ↓ Gate B  behaviour → structure: you can say how the system decides and how data is stored
L2→L3 System and data (Architect / SD / DBA)
   ↓ Gate C  structure → execution: you can state module boundaries, test seams and release conditions
L3 Code and machines (Dev / QA / DevOps)
```

**Skip any gate and downstream fills the gap by itself, with content nobody reviewed.**

This is `rules/register.md` in practice: the only legitimate path between L1 and L3 goes through L2. **Handing a business goal straight to Dev is asking Dev to invent the business rules.**

---

## Phase 0: Decide which roles to run

**Not every project needs ten roles.** Running all ten for a prototype is the classic case of over-governance.

Ask one question for each role:

> **If this role is skipped, who will make up for it, when, and at what cost?**

If the answer is "nobody, and nobody needs to", skip it, and **write in the plan who was skipped and why**. Otherwise downstream assumes that output exists.

| Situation | At least |
|---|---|
| Personal prototype, testing an idea | PM + Dev + one runnable check |
| Someone else will take over | + SA + SD + QA |
| It has a user interface | + UX |
| It stores data | + DBA (**the data model is the most expensive thing to change**) |
| It goes live and must stay up | + Architect + DevOps |

---

## Phase 1: PM - why do this? (the Scheduler wears the hat)

**If this level has no answer, the nine after it are building the wrong thing at high speed.**

```
1 Problem      Whose pain? How do they deal with it today?
2 Value        What observable thing is different once it is done?
3 Success      3-5 checkable conditions, not "done well"
4 Not doing    Write what is out of scope
5 Who decides  Who sets scope and priority?
```

If question 1 or 2 has no answer, use `se-clarify`.
If it is unclear whether it is worth the investment, use `se-feasibility`.

**"Not doing" is skipped most often, yet it is the boundary for every later role.**

### Gate A: value to behaviour

To pass: **you can say what the user actually does and sees.**

- ❌ "Improve conversion": that is value, not behaviour.
- ✅ "On the checkout page the user can change the quantity directly, without going back to the cart."

If you cannot say it, do not continue. UX and SA will each guess, in different directions.

---

## Phase 2: Analysis in parallel

The analyses by UX, SA, DBA and DevOps **do not write to the same places**, so they can run together:

```
Fork → thread-ux · thread-sa · thread-dba · thread-devops → Barrier
```

**The Architect must come after the barrier,** because it needs all four analyses to weigh trade-offs. That is a real dependency, not a lock.

| Thread | Output | Test in one sentence |
|---|---|---|
| `thread-ux` | Main flow, critical path, **failure and empty states** | What does the user see when stuck? |
| `thread-sa` | Rule table, conditions, **exceptions and boundaries** | What does the system decide on, and what about the grey areas? |
| `thread-dba` | Data model, indexes, **migration and consistency protection** | What does one row represent, and what must never be violated? |
| `thread-devops` | Deployment, metrics, **rollback path** | When it breaks, who knows, and how do you go back? |

**All four must hand over separate "Undecided" and "Assumptions" sections** (the handover contract in `ROLE_MODEL.md`). If they are mixed, downstream treats assumptions as approved.

### Gate B: behaviour to structure

To pass:

- [ ] Every user flow has matching business rules, with **no "we'll see about this"**.
- [ ] Every invariant has a protection in the data layer.
- [ ] Failure paths and empty states are defined, not left for Dev to decide.
- [ ] Every undecided item has a named decision-maker and a deadline.

---

## Phase 3: Architect - how does the system survive?

Bring the four analyses together and produce architecture decisions. **The full nine stages are in `se-system-design`.** This skill needs only three outputs:

1. **The first bottleneck hypothesis,** in one sentence. Estimate before choosing an architecture.
2. **A table of each invariant and its protection.**
3. **A trade-off table:** decision, choice, what was given up, when to reconsider.

Send `thread-system-architect`, or, for a small requirement, let the Scheduler load `se-system-design` and do Stages 0-2 itself.

---

## Phase 4: SD - how do the modules grow? (the Scheduler wears the hat)

Load `se-design`. Two things cannot be skipped:

| Step | Rule |
|---|---|
| **Set the seams** | Reuse before opening new ones. Use the **highest seam where the behaviour can be observed**. Fewer is better. **Confirm with a person before writing the first test** |
| **Slice** | Cut vertically through every layer. Four criteria: complete, independently verifiable, fits in a fresh session, seams settled |

**The seams must be confirmed with a person.** Unconfirmed seams produce tests nobody wants.

### Gate C: structure to execution

To pass:

- [ ] Every Process has a deliverable, acceptance criteria and write locks.
- [ ] Test seams are confirmed, not "we'll decide later".
- [ ] `Depends on` contains only real dependencies; write conflicts are marked as a mutex.
- [ ] Release conditions (from DevOps) are known now, not thought about after building.

Then hand over to `se-scheduling` to build the ready queue and dispatch.

---

## Phase 5: Dev, QA, DevOps

| Role | Execution unit | Discipline |
|---|---|---|
| **Dev** | `process-worker` | Climbs the minimal implementation ladder. **May not approve its own work.** Freezes a snapshot, then reports |
| **QA** | `thread-reviewer-spec` + `thread-reviewer-standards` | Both axes sent at the same time, **not reading each other in round one**, reported separately without ranking |
| **DevOps** | `thread-devops` recheck | Monitoring, an alert owner, and a rollback that was **rehearsed** |

**Verification must touch the deliverable itself:** run the real command, read the real output.

---

## Phase 6: Back to the PM

```mermaid
flowchart LR
    PM["PM<br/>Why do this"] --> UX["UX / UI / SA"]
    UX --> ARCH["Architect / SD / DBA"]
    ARCH --> DEV["Dev / QA / DevOps"]
    DEV -. "What was learned<br/>once it really ran" .-> PM
```

Going live is not the end. **Return to the PM and check: did the original success conditions come true?**

- Yes: decide the next round's scope.
- No: was the value judgement, the behaviour definition or the implementation wrong? **The answer decides which level needs more time next round.**
- If there is something the next round will need, leave a lesson with `se-epiphany`.

---

## Where the weight sits in the age of AI

**AI has greatly changed only two levels, Dev and QA. The other eight have hardly changed, because their work is defining the problem and controlling complexity.**

In practice that does not make upstream easier. It does the opposite:

| Change | Consequence |
|---|---|
| Dev became cheap | The bottleneck moves to "was it clearly defined?" |
| Much more is generated | Verification costs more, so QA's two axes matter even more |
| Upstream makes one mistake | **Downstream produces the wrong thing at high speed** |

**AI does not replace downstream. It amplifies upstream mistakes faster.** That makes the three translation gates more valuable, not less.

---

## Anti-patterns

| Anti-pattern | Instead |
|---|---|
| Jumping from PM to Dev | At least add SA (rules) and SD (seams), or Dev is inventing business rules |
| Running all ten roles before starting | In Phase 0 ask who would make up for each one, and write down which were skipped |
| Chaining UX and SA with `Depends on` | They do not write to the same places. They run in parallel |
| Running the Architect alongside the four analyses | It needs all of them to weigh trade-offs. This is a real dependency |
| Writing "Undecided" and "Assumptions" together | Separate them. Downstream will treat assumptions as approved |
| Stopping at release | Return to the PM, check the success conditions, and attribute the result to a level |
| Running all ten roles for a prototype | `rules/thinking-boundary.md`: a prototype follows the happy path |

## Done when

- Phase 0 decided which roles run, and **the skipped ones are written down with reasons**.
- All three gates were passed, with no gap left for downstream to fill.
- Every role's handover has **Output, Undecided and Assumptions**.
- Every invariant has a matching protection.
- The seams were confirmed with a person, and the slices pass the four criteria.
- The PM's success conditions were checked at the end. A lesson was left only if the next round will need it.
