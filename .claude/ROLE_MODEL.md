# Role Model

**A role is "who owns correctness at which level". An execution unit is "how it runs". They are independent.**

The Scheduler can wear a role's hat, or the role can be sent out as a Thread or Process. What decides is whether isolation buys anything (`rules/dispatch.md`), not the role itself.

---

## 1. Upstream is more abstract, downstream more concrete

```mermaid
flowchart TD
    L1["L1 Business value<br/>PM"]
    L2A["L2 Users and business logic<br/>UX / UI / SA"]
    L2B["L2→L3 System and data<br/>Architect / SD / DBA"]
    L3["L3 Code and machines<br/>Dev / QA / DevOps"]

    L1 -->|"Translation 1<br/>value → behaviour"| L2A
    L2A -->|"Translation 2<br/>behaviour → structure"| L2B
    L2B -->|"Translation 3<br/>structure → execution"| L3

    classDef abs fill:#8957e5,stroke:#8957e5,color:#fff
    classDef mid fill:#1f6feb,stroke:#1f6feb,color:#fff
    classDef con fill:#238636,stroke:#238636,color:#fff
    class L1 abs
    class L2A,L2B mid
    class L3 con
```

**The three translation boundaries are three gates.** Skip one and downstream receives a false requirement that it filled in by itself.

This is the same thing `rules/register.md` says: **the only legitimate path between L1 and L3 is L2.** Handing a business goal straight to Dev is asking Dev to invent the business rules.

---

## 2. Ten roles

| # | Role | Owns correctness of | In one line | Main deliverable |
|---|---|---|---|---|
| 1 | **PM** | Business value | Why do this | Problem statement, success conditions, scope and **what not to do** |
| 2 | **UX** | User behaviour | How the user moves | User flow, critical path, failure and empty states |
| 3 | **UI** | Presentation | What it looks like | Interface spec, states, consistency rules |
| 4 | **SA** | Business rules | How the system decides | Rule table, conditions, exceptions and boundaries |
| 5 | **Architect** | System evolution | How the system survives | Architecture decisions, scalability, trade-off table |
| 6 | **SD** | Development structure | How the modules grow | Module boundaries, test seams, vertical slices |
| 7 | **DBA** | Data correctness | How the data is stored | Data model, indexes, migration and consistency protection |
| 8 | **Dev** | Implementation | Actually builds it | Working code, with verification in proportion to risk |
| 9 | **QA** | Results | Confirms it is not broken | Findings on the Spec and Standards axes |
| 10 | **DevOps / SRE** | Running in production | Keeps it alive | Deployment, monitoring, alerts, rollback path |

---

## 3. Roles and execution units

**Not every role needs an agent.** The test is still rule 1 in `rules/dispatch.md`: what does isolation buy?

| Role | Execution unit | Why |
|---|---|---|
| **PM** | Scheduler wears the hat + `se-clarify` / `se-feasibility` | Its work is **talking with people** (the GIL), not computation to send out |
| **UX / UI** | `thread-ux` | Read-only analysis of existing flows and conventions; runs alongside other analyses |
| **SA** | `thread-sa` | Read-only analysis of business rules and exceptions; produces a rule table |
| **Architect** | `thread-system-architect` | A read-only second opinion with the strongest reasoning configuration |
| **SD** | Scheduler wears the hat + `se-design` | Seams and slices count only once a person confirms them |
| **DBA** | `thread-dba` | Read-only audit of the data model and queries, with its own checklist |
| **Dev** | `process-worker` | **Writes to the working tree,** so it needs full isolation |
| **QA** | `thread-reviewer-spec` + `thread-reviewer-standards` | The axes must be isolated and not read each other in round one |
| **DevOps / SRE** | `thread-devops` | Read-only assessment of deployment and observability |

### Roles that can run in parallel

The analyses by UX, SA, DBA and DevOps **do not write to the same places**, so they form one thread pool:

```mermaid
flowchart LR
    S["Scheduler<br/>PM hat"] --> F(("Fork"))
    F --> UX["thread-ux"]
    F --> SA["thread-sa"]
    F --> DBA["thread-dba"]
    F --> OPS["thread-devops"]
    UX --> B(("Barrier"))
    SA --> B
    DBA --> B
    OPS --> B
    B --> A["thread-system-architect<br/>converges on architecture decisions"]
```

**The Architect must come after the barrier,** because it needs all four analyses to weigh trade-offs.

---

## 4. Which two levels AI changed

```
Dev    AI can write most of the code
QA     AI can generate test cases
────────────────────────────────  the two levels above changed greatly
The other eight have hardly changed
```

**Because those eight define the problem and control complexity.**

What this means for the setup:

| Effect | In practice |
|---|---|
| The quality of upstream output decides how well AI works | The three translation gates cannot be skipped |
| Dev became cheap, so the bottleneck moves to "was it clearly defined?" | `se-clarify` and confirming seams in `se-design` matter more than before |
| More is generated, so verification costs more | QA's axes are not merged, and `process-worker` may not approve its own work |
| One wrong upstream decision makes downstream produce the wrong thing at speed | `evidence-grades`: estimates and measurements must be worded differently |

**AI does not replace downstream. It amplifies upstream mistakes faster.**

---

## 5. Handover contract

When a role hands over to the next, it includes three things. If any is missing, downstream fills it in by itself, and nobody has reviewed what it filled in.

```
1 Output        the correctness this level owns, written out concretely
2 Undecided     what I did not decide, and who should
3 Assumptions   what I assumed in order to continue, and what must be redone if it is wrong
```

**Undecided and assumed are different things.** Undecided means nobody has chosen yet. Assumed means I chose and nobody confirmed. If they are mixed, downstream treats assumptions as approved.

Handover between Processes uses `templates/HANDOFF.md`. Handover between roles goes in the role's own deliverable.

---

## 6. When not to run all ten

**Not every project needs ten roles.** Running all ten for a prototype is the classic case of over-governance (`rules/thinking-boundary.md`).

| Situation | At least |
|---|---|
| Personal prototype, testing an idea | PM (why) + Dev + one runnable check |
| Someone else will take over | + SA (rules written down) + SD (seams) + QA |
| It has a user interface | + UX |
| It stores data | + DBA (**the data model is the most expensive thing to change**) |
| It goes live and must stay up | + Architect + DevOps |

The test: **if this role is skipped, who will make up for it, when, and at what cost?** If the answer is "nobody, and nobody needs to", skip it.

The full procedure is in [`skills/se-sdlc/SKILL.md`](skills/se-sdlc/SKILL.md).
