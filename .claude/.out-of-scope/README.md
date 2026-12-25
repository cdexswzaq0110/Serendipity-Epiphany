# Rejected Mechanisms

This is where rule 5 of the maintenance contract is carried out: **when a mechanism is retired or rejected, leave a file here** (concept, reasons, precedent). Read it before proposing the idea again.

## Why this directory exists

A rejected idea **keeps being proposed again**, especially one that sounds reasonable. Without a record it has to be argued from the start each time, sometimes with a different conclusion.

This is not a trash can. It is the **memory of decisions**.

## Format

`<mechanism>.md`:

```markdown
# <Mechanism>

- **Proposed**: <YYYY-MM-DD>
- **Rejected**: <YYYY-MM-DD>
- **Status**: rejected / retired / conditionally rejected

## Concept
What it is and which problem it wants to solve. Write it in words the proposer would agree with. **A straw man makes this file worthless.**

## Why it was rejected
Specific reasons. "It feels too complex" is not a reason. "It adds N steps to every task, and the problem it solves occurred 0 times in the last M rounds" is.

## Precedent
Who tried it and what happened, with a link if there is one.

## When to reconsider
A specific, observable condition. If you cannot fill this in, the rejection is **permanent**, not conditional. Say so.
```

## Current records

Mechanisms deliberately not adopted when this setup was built, with the reasons, are in the section "What we deliberately do not do" in [`../../docs/DESIGN_RATIONALE.md`](../../docs/DESIGN_RATIONALE.md).

**Read that section before proposing any of them again.** From then on, each retired mechanism gets a new file here.
