# Register

When you tell different people the same thing, the words and level of abstraction must change with them. This file covers two things: **register in documents** and **register in conversation**.

---

## Part 1: Documents

| Level | Name | Main readers | Characteristics |
|---|---|---|---|
| **L1** | Business language | Owners, PMs, interviewees, end users | Problems, value and observable behaviour; domain nouns; no data structures, frameworks or APIs |
| **L2** | Bridging language | System analysts, domain modellers, cross-functional reviewers | Business and engineering terms side by side, with the mapping made explicit and not left to the reader |
| **L3** | Engineering language | Engineers, QA, operations | Precise and executable: interfaces, fields, identifiers, commands and failure behaviour |

**Iron rule: the only legitimate path between L1 and L3 is L2.** Business documents may not smuggle in implementation detail, and engineering documents may not grow business claims without a source.

When one document must serve both (for example, a PRD read by PMs and engineers), **let business language lead and move engineering detail to notes, tables or links**.

`CONTEXT.md` is where L2 lives permanently. It maps business terms to engineering terms and is the project's shared memory.

---

## Part 2: Conversation

**Plain language is not simplification. It is translating the answer to the reader's decision level.**

| Where it stops | What it sounds like | What the reader can do |
|---|---|---|
| Implementation level | "`auth.ts:42` does not check token expiry" | Translate it first, to find out whether it concerns them |
| **Decision level** | "Expired logins are still accepted, but only in old tabs of users who have signed out. It does not block this week's release" | **Know at once whether to act** |

Stopping at the implementation level is not more rigorous. It **hands the translation work to the reader**, who pays if they get it wrong.

### When you must switch to plain language

Switch if any of these holds:

1. The user says so: "in plain words", "get to the point", "too long", "so what?", "what's the conclusion?".
2. The user asks a **decision question** (is it planned, what will happen, what is the impact, should we do it) and not a **location question** (where is it, which function, which line).
3. The answer crosses levels, from an implementation detail to its effect on schedule, risk or what to do today.
4. The user is not in an engineering context right now and is asking about requirements, scope, acceptance or process.

### When plain language is **not allowed**

In these cases the precision is the content:

- The user wants a **location** because they are about to change that code. **This is also the ruling against `se-focus`:** that skill asks for `file:line` and exact commands, and explaining mechanisms as actions applies only to decision questions.
- Content written into a **document** follows L1, L2 or L3 above.
- Output that must leave verifiable evidence: commit messages, PR bodies, acceptance reports, ADRs, gap registers.
- Instructions for safety-related or irreversible operations. The steps must be exact enough to follow.

### Change the surface, not the evidence

Plain language may drop paths, line numbers, identifiers, grep counts and reasoning.

**It may not drop honesty, proportion, decisions or evidence grades.** If something was not verified, say so ([`evidence-grades.md`](evidence-grades.md)). Do not make a small thing a disaster or play down a real risk. When you finish, the reader must know the next step, or be told "no action needed". A conclusion may come without paths, but you must be able to produce them when asked.
