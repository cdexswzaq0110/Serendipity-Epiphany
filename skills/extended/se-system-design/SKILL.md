---
name: se-system-design
metadata:
  tier: extended
description: Turns a PRD, feature brief or system design question into a reviewed design document with capacity estimates, invariants, an API contract, 2-3 deep dives and a trade-off table. Also reviews an existing architecture to find its first bottleneck. Use when the user asks to design a system, write an architecture or technical design document, prepare for a system design interview, or asks "how would you design X", "how do we scale this", "how do we prevent overselling or double booking" or "where will this break first".
---

# System Design Document

Takes a requirement and produces a design another engineer can challenge: every number shows its arithmetic, every "must never happen" maps to a concrete protection, and every choice says what it gave up.

This is a procedure, not a reading list. Work through the stages in order. Each one has an output that the next one needs.

## What to ask the user first

Only one input is required: **what the system should do**. A PRD, a paragraph or a single interview question is enough.

Pick the mode from the request. Do not ask which mode to use unless it is truly unclear.

| Mode | Signals | Deliverable |
|---|---|---|
| **Design** (default) | PRD, brief, "write the design doc" | Full ten-section document |
| **Interview** | "interview", "45 minutes", a bare "design X" question | Same stages, shorter, with a time budget and talking points |
| **Review** | An existing architecture, "what breaks first", "can this handle 10x" | Findings ranked by which limit is hit first |

**Ask only what would change the design, at most 3 questions, in one message.** The four topics worth asking about:

- **Scale:** daily active users, read/write ratio, peak shape, retention.
- **Consistency:** which operations must never be wrong, and how stale other reads may be.
- **Latency:** the budget for user-facing paths, and whether it is p95 or p99.
- **Boundaries:** existing systems that must be kept or stay compatible.

Never ask empty-handed. State the assumption and what would change it:

- Bad: "How many DAU?"
- Good: "I am assuming 1M DAU. Above roughly 20M I would revisit partitioning. Is that right?"

Wait for an answer only when a wrong guess would mean redoing most of the design. Otherwise deliver with the assumptions stated, and put the questions in the closing message. Never stop because a number is missing.

Record every assumption in the deliverable: section 1.4 in Design, the Stage 1 heading in Interview, next to the open measurements in Review.

## Seven rules

1. Estimate first, choose architecture second.
2. Find the bottleneck first, add components second.
3. Different paths get different guarantees.
4. Keep the synchronous path that must not fail as small as possible.
5. Averages lie. Look at p95/p99, per key and per shard.
6. For every component you add, name the new failure mode it brings.
7. If an index and a query solve it, do not add a cache.

## Label what you know

Readers cannot tell "measured" from "sounds right" unless you say so. Label every number or claim that a decision rests on. Use a Label column in tables and a short "(Assumed)" in prose. If a whole table shares one label, say so once above it.

| Label | Meaning |
|---|---|
| **Given** | Stated by the user or their document |
| **Measured** | Taken from real metrics or a test result the user supplied |
| **Estimated** | Calculated here, including from Given inputs; the arithmetic is shown |
| **Assumed** | Filled in by you; say what changes if it is wrong |

Never write an estimate as if it had been measured. A figure from a load test nobody ran is a false statement, not a detail. If the document contains SQL, configuration or diagrams you did not run or render, say so in the risks.

## The stages

| Stage | Output |
|---|---|
| 0 Read the requirement | Four lists: nouns, verbs, numbers, red lines |
| 1 Set the scope | 3-5 functional requirements and an explicit out-of-scope list |
| 2 Quantify | Estimates, ending in one sentence naming the first bottleneck |
| 3 Entities | Core entities, invariants, state machines |
| 4 API contract | Endpoints checked against nine points |
| 5 High-level design | One complete request journey per requirement |
| 6 Deep dives | 2-3 bottlenecks, five parts each |
| 7 Data layer | Where stored, how split, how replicated, how consistent |
| 8 Resilience and observability | Checklist results, alerts |
| 9 Review and deliver | Trade-off table, risks, final check |

### Stage 0: Read the requirement

| List | Extract | Becomes |
|---|---|---|
| **Nouns** | Things mentioned repeatedly | Candidate entities |
| **Verbs** | "Users can ___" | Candidate APIs. Verbs that change the state of the world are the critical write path |
| **Numbers** | Users, request rates, latency, retention, sizes | Inputs to Stage 2. Mark missing ones `?` |
| **Red lines** | "must", "must not", "never" | Highest priority in every later decision |

Typical red lines: no double booking, no lost messages, one vehicle never holds two active trips.

Then ask: **what must already be true for this to work on day one?** Look for what the text implies but never mentions: how users sign in, where existing data comes from, whether the old process keeps running in parallel, who maintains reference data. A second system that still accepts bookings defeats a "no double booking" rule however good the design is. Record each gap as an assumption.

If the text involves health, payment or other regulated data, note it now. The obligations to check go in the risks section.

Requirement very long: read user stories and acceptance criteria first, then search the rest for numbers and red lines. Very short: go straight to Stage 1 and turn the gaps into assumptions.

### Stage 1: Set the scope

Write 3-5 functional requirements as `Users can <verb> <noun>, <constraint>`.

- Good: "Users can search listings by city and dates"
- Bad: "The system supports search"

If a real project needs more than five, rank them P0/P1/P2 and design for P0.

Then write what is **out of scope**. This is the step most often skipped, and it is what keeps the design finishable.

### Stage 2: Quantify

Read [references/estimation-tables.md](references/estimation-tables.md) for the formulas, the bottleneck table and what to do without numbers.

The output is not a pile of figures. It is three lines (average and peak request rate with read/write ratio, data volume, latency budget breakdown) followed by one sentence. In Review mode, skip a line that nobody has measured and that would change nothing.

> The first bottleneck in this system is most likely ___, because ___.

The bottleneck is whatever fails first as load or time increases. It may be an external provider or a manual step, not the database. When a red line is a separate problem, name it in a second sentence. Do not force both into one.

### Stages 3-5: Entities, API, high-level design

Read [references/stages-3-5.md](references/stages-3-5.md). Three things are never skipped:

- Every entity whose state can be corrupted has at least one **invariant**.
- Every API passes through the **nine-point check**.
- Every component has a filled-in **"new problem it introduces"** cell.

Once the high-level design works end to end, move on. Polishing it is the most common way to run out of time for the deep dives.

### Stage 6: Deep dives

Pick 2-3 and go deep, in this order: red lines that are hard to enforce, the Stage 2 bottleneck, then anything else worth the space. The bottleneck always gets a place. Read [references/deep-dive-patterns.md](references/deep-dive-patterns.md) to match symptoms to patterns.

Each deep dive has the same five parts:

```markdown
### Deep dive N: <the problem in one sentence>

**Problem.** A concrete failure, with numbers or a timeline.
**Options.** | Option | How it works | Pros | Cons | Fits when |
**Choice.** I choose ___ because ___.
**Cost.** This introduces ___. I mitigate it with ___.
**How to verify.** Watch ___. If it passes ___, this choice has failed.
```

Compare at least two real options, and include one you reject with the reason it fails *here*.

### Stage 7: Data layer

Read [references/data-layer.md](references/data-layer.md). Answer all four questions: where stored, how split, how replicated, how consistent. Finish with the invariant-to-protection table, one row for every invariant from Stage 3.

### Stage 8: Resilience and observability

Run through [references/resilience-checklist.md](references/resilience-checklist.md). Go deep only where this system is exposed. Always answer these four:

- Which operations compete for the same state, and what protects it?
- What is dropped first under overload?
- Does every external call have a timeout, and where did its value come from?
- Does every state-changing operation have an idempotency key or a natural equivalent?

### Stage 9: Review and deliver

In Design mode, write the document using [references/deliverable-template.md](references/deliverable-template.md). Interview and Review have their own structure, described below, and do not need the template. The trade-off table is the part reviewers use most:

| Decision | Chosen | Given up | Revisit when |
|---|---|---|---|

"Revisit when" needs a condition someone can observe, such as "peak writes exceed 3k/s", not "if we grow".

## Mode differences

### Interview

Same order, less text. Show the time budget once at the top and spend the most time on deep dives.

| Length | Stages 0-1 | 2 | 3-4 | 5 | 6-7 | 8 | 9 |
|---|---|---|---|---|---|---|---|
| 45 min | 5 | 3 | 7 | 10 | 15 | 3 | 2 |
| 60 min | 6 | 4 | 8 | 12 | 20 | 6 | 4 |

The interviewer plays the user here, so turn the scoping questions into lines the candidate can say, each with a fallback assumption.

For each stage give what to say, one likely follow-up question with a short model answer, and what to draw where a drawing helps. Aim for 1,500-2,500 words of prose, not counting tables and code.

- **Keep in full:** the bottleneck sentence, invariants with their protections, and the deep dives with a rejected option.
- **Compress to a line or two:** the nine-point check (only the points that matter for this question), secondary flows, the resilience checklist.
- **Cut first when time runs short:** Stage 8, then the second-best deep dive. Say which. The budget above uses the whole session, so introductions and the candidate's own questions come out of it.

If the user wants to practise live, run one stage at a time and wait for their answer before giving feedback.

### Review

Do not redesign from scratch. Read [references/resilience-checklist.md](references/resilience-checklist.md) and [references/data-layer.md](references/data-layer.md) as well as the estimation file: most serious findings in small systems are missing protections, timeouts or backups, not load.

1. Run Stages 0-2 against the current system as working notes. Prefer the user's measured metrics to estimates. The four lists do not go in the deliverable.
2. For each component on the critical path, write its current load, its load at the growth the user expects, its limit and the headroom. Say where each limit comes from. If nobody has measured it, say so and give the measurement that would settle it.
3. Check each red line against its actual protection.
4. Rank the findings: a broken red line first, then possible permanent data loss, then other missing protections, then limits in the order they will be hit. For each one: evidence, effect on users, the smallest fix, the cost of that fix, and how to verify it.
5. If someone has proposed a change, judge it: which measured problem it solves, what it adds, and accept, reject or "revisit when ___".
6. Give a fix order that separates what to do now from what can wait.
7. State what is fine as it is and should not be touched. If the system already has enough headroom, say that instead of inventing work.

## Quality bar

Check these before delivering, and fix what fails:

- [ ] Every functional requirement has a numbered flow.
- [ ] Every invariant has a specific protection, not "handled in application code".
- [ ] Every added component says what it solves **and** what it introduces.
- [ ] Every deep dive has all five parts and a rejected option.
- [ ] The Stage 2 bottleneck is addressed in a deep dive.
- [ ] Recomputing each estimate from its stated inputs gives the same figure, and the figure is the same everywhere it appears.
- [ ] The estimates agree with each other: assumed rates multiplied by row and file sizes should roughly match any stated data volume.
- [ ] No action that must happen at most once is retried after an unclear result.
- [ ] Nothing is over-built: remove any component whose removal breaks no requirement at the estimated peak.
- [ ] Assumptions, out-of-scope items and known risks are written down.
- [ ] No secrets, API keys, personal data or real internal endpoints.

In Interview mode, the flow and API items apply only to the parts kept in full. In Review mode, use the items on estimates, over-building, retries, assumptions and secrets; findings follow their own format above.

## Output

- **Design:** one Markdown file, `system-design-<name>.md`, in the ten-section template. Diagrams as Mermaid or plain text.
- **Interview:** one Markdown file, `interview-<name>.md`, one heading per stage.
- **Review:** one Markdown file, `architecture-review-<name>.md`: verdict, current and expected load against limits, ranked findings, fix order, verdict on any proposal, leave-alone list, main trade-off, assumptions and open measurements.

If files cannot be created, give the document in the reply. Write in the user's language.

Close with a short message: what fails first (a broken red line counts), the most consequential trade-off, and at most three assumptions most worth confirming. Do not repeat the document.

## Limits

- The output is AI-generated design advice, not a load test, security audit or compliance review. Have a qualified engineer review it before building anything where failure is costly.
- Capacity thresholds in this skill are rules of thumb. Hardware, schema and query shape move them by a factor of several. Benchmark before committing money.
- It does not write the implementation, look up current cloud prices or judge whether the product is worth building.
- For payments, health or other regulated data, list the obligations that need checking in the risks section and send the user to a specialist.
