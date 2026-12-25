---
id: L0001
date: 2026-08-14
outcome: useful
tags: [configuration, ablation, prompt]
anchors:
  - .claude/ABLATION.md
  - .claude/rules/
supersedes:
source: self-observed   # self-observed | user-stated | external
hits: 0
---

# Always-on rules only grow unless a mechanism removes them

## When this applies

You are about to add an always-on rule to `rules/`, or to bring a setup into a new project or machine.

## Lesson

**Without a mechanism, the always-on content only grows.** [inferred: in this setup's own classification table, 4 of 19 always-on items were marked "not registered", which means even I could not say why they existed]

It grows quietly, too. Each rule makes sense on its own, and only the total causes trouble.

## Why it happened

The original assumption was "more rules are safer; they are only a few lines".

Two things were wrong:

1. **Always-on content is not free.** It costs tokens and attention every turn, and it narrows the solution space. When rules contradict each other, the model hesitates.
2. **A patch rule has an expiry date.** It was written to fix the behaviour of one model version. After a new model arrives it changes from a correction into an extra constraint, but **nobody volunteers to delete a rule that looks reasonable**.

The second point is the key. Adding a rule feels safe and deleting one feels risky, so the layers build up until you must dig through several to find what is still alive.

## Next time

**Every always-on rule must be able to name the mistake the model kept making that made it necessary. If it cannot, it may not be added.**

Treat two kinds differently:

- **Patch** (fixes wrong model behaviour): recheck at every major model version, and delete without evidence
- **Intent** (my own method, decision boundaries): not subject to ablation

One test: if you delete it, what breaks, **the model's behaviour** or **the purpose of this setup**?

Ablation procedure as written at the time (every major model version or every six months):

1. Temporarily keep only `core-rules.md` in `rules/`
2. Run the three tasks you do most often
3. Record only the same kind of failure when it **keeps occurring** (one-off mistakes do not count)
4. Add back one line at a time and register the evidence in `.claude/ABLATION.md`
5. Whatever was not added back is gone

**Do not delete by feel.** Deleting by feel keeps what looks nicest, not what is most useful.

> Update: the procedure was later replaced by leave-one-out, one rule at a time. Removing everything at once changes too many variables. The current procedure is in `.claude/ABLATION.md`.

## Invalid when

- After a major model update this must be run again, because ablation conclusions are tied to a model version.
- If a mechanism can one day measure the effect of always-on content automatically (an automatic A/B run of the eval), it should replace this manual procedure.
- If `.claude/ABLATION.md` is deleted or restructured, the procedure this points to must be rewritten.
