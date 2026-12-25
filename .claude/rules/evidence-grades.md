# Evidence Grades

**Every conclusion someone will base a decision on carries one grade. There are five, no sixth, and no bare claims.**

Why this rule exists: a model's most expensive failure is not "I don't know". It is **writing an inference as if it were a fact**. Readers cannot tell "I ran it" from "I think it should" by the wording, so they treat both the same.

## The five grades

| Grade | Meaning | Must include |
|---|---|---|
| **Confirmed** | Read directly or actually run | file:line, command + exit code, or raw output |
| **Inferred** | Derived from confirmed facts, but not directly observed | The basis (which confirmed facts it follows from) |
| **Candidate** | Possible, but other explanations have not been ruled out | The competing explanations still open |
| **Unknown** | Looked for and not found | Where you looked, and where else one could look |
| **Unverified** | Planned or claimed, but not run | How to verify it, and why that has not happened yet |

**"Unknown" and "unverified" are different.** Unknown is a gap in information. Unverified is a gap in action. Writing "unknown" for tests that have not been run makes people think it cannot be checked.

## How to use them

The shortest inline form:

```
`src/auth.ts:42` does not check token expiry [confirmed]
Expired tokens are accepted until the revocation list syncs [inferred: from the branch at line 42 and the 5-minute revocation cycle]
There may be a second bypass in the middleware [candidate: middleware has its own check, not read yet]
```

In tables (reports, reviews, architecture inventories), add a separate "Evidence grade" column. Do not hint at it through tone.

## No upgrading, no downgrading

- Without new evidence, **do not** write a candidate as inferred or an inference as confirmed.
- An impatient user, a tight deadline or wanting to sound confident are not reasons to upgrade.
- Equally, a confirmed fact is not downgraded because someone dislikes it.

## When you may leave it out

Omit inline marks only in a passage that has **a single grade, stated up front**. For example, a review report may open with "All findings below are confirmed unless marked otherwise", and then need no mark on each.

**You may not omit it** in a passage mixing two or more grades, in a summary someone will use to decide, or in anything written into a document, commit or PR.

## How this fits with other rules

- **Whether to translate a conclusion to the reader's decision level:** see the conversation register in [`register.md`](register.md). Plain language may drop paths and line numbers, but **never the grade**.
- **How grades affect claiming completion:** see core rule 4 in [`core-rules.md`](core-rules.md). If anything is "unverified", it is not complete.
- **Severity of review findings** is a separate axis (blocking, important, suggestion), independent of evidence. Even a suggestion must be confirmed.
