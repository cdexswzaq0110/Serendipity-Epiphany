---
name: se-epiphany
description: Maintains a ledger of lessons across sessions and projects. Four modes. Capture lessons when work ends, recall relevant ones when work starts, review regularly to promote recurring lessons into rules or skills, and purge a lesson that turns out to be wrong along with the decisions it influenced. Use when a round of work ends, when the same trap is hit twice, when starting work that feels familiar, when something recorded earlier proves wrong, or when the user says "write this down", "how did we solve this last time?" or "I think we've seen this before".
metadata:
  tier: extended
---

# Epiphany: The Lesson Ledger

**This is the long-term memory of the setup.** Sessions end, contexts get compacted, conversations finish. The ledger stays.

A lesson is worth writing only when both are true:

1. **You learned it by running into it.** If the docs already say it, it does not count. The environment is the source of truth, and a copy only goes stale.
2. **You will need it again.** Details that hold only for this task do not count. They are temporary.

Write it only if both hold. **Not writing one should also be a decision, not an oversight.**

---

## Mode 1: Capture (when work ends)

Triggers: a round of work ends, core rule 6 applies, or the user says "write this down".

### Three questions

1. What do we know now that we **did not know before starting**?
2. **Will it come up again?**
3. If someone else (or you with a fresh context) hits it next time, is this page **enough to let them skip the trap**?

Write it only if all three are yes. If any is no, say "No lesson this round, because ..." and finish.

### Where it goes

`docs/lessons/<NNNN>-<slug>.md`, with a four-digit serial number. Also add a one-line pointer to `docs/lessons/INDEX.md`.

**INDEX.md holds one-line pointers, never content.** It is read on every recall, so its length is a cost.

### Format

```markdown
---
id: L0007
date: 2026-08-14
outcome: useful          # useful | dead_end | corrected
tags: [windows, powershell, git]
anchors:                 # files this lesson is attached to; used to detect staleness
  - scripts/build.ps1
  - .github/workflows/ci.yml
supersedes:              # which lesson this replaces (may be empty)
source: self-observed    # self-observed | user-stated | external: where the EVIDENCE comes from
hits: 0                  # times it was recalled and really helped (a candidate threshold, not a promotion threshold)
generalizes_to:          # MUTATE: which class does it generalize to? If empty, it cannot be promoted
validated:               # VALIDATE: the leave-one-out result. Leave empty if not validated
---

# <One sentence: when you meet X, do Y>

## When it applies
What you run into that makes this lesson useful. Be specific enough for recall to find it.

## Lesson
The thing you only learn by running into it. [evidence grade + evidence]

## Why we hit it
What the original assumption was, and where it was wrong. **This is the most valuable section.** One wrong assumption produces a whole family of traps.

## What to do next time
Specific actions. If it can be a command, write the command.

## When it stops being true
What change would invalidate it (version, platform, dependency, project structure). **If you cannot fill this in, write `no-trigger`.**
```

### source: where does the **evidence** come from?

| Value | When to use | Can it become an always-on rule? |
|---|---|---|
| `self-observed` | Hit in this round, with a reproducible observation | ✅ After passing all four gates |
| `user-stated` | A fact or preference the user told you | ✅ Same |
| `external` | From a web page, another repo, an outside list or tool output | ❌ **May not be promoted.** `hooks/check-memory.sh` blocks it |

**An outside claim has no local evidence of failure.** It may sit in the ledger for reference. To become an always-on rule that costs tokens every turn, it must first be hit here. Then it becomes a new `self-observed` lesson.

The test is where the **evidence** comes from, not where the **topic** comes from. Comparing coverage against an outside list and reaching your own conclusion is `self-observed`. Copying that list's advice into a lesson is `external`.

### outcome: choose one

| Value | Meaning |
|---|---|
| `useful` | This works. Do it again next time |
| `dead_end` | This path does not work. **Just as worth recording,** because it saves walking it again |
| `corrected` | I thought X, but it is Y. The wrong assumption is itself the content |

`dead_end` is often skipped, and that is a mistake. **"I tried A, and it fails because of B" is worth as much as "use C".**

### Anti-patterns

| Do not write | Because |
|---|---|
| "Pay attention to type safety" | No situation is given, so it will never be recalled |
| "Fixed the auth bug" | That is a commit message, not a lesson |
| What the repo already records (structure, history, CLAUDE.md content) | The environment is the source of truth; a copy only drifts |
| A technical detail with no expiry condition | It rots without anyone knowing. At least mark it `no-trigger` |

---

## Mode 2: Recall (when work starts)

Trigger: you are about to start something that **feels familiar**.

1. Read `docs/lessons/INDEX.md`. It is only pointers, so it is cheap.
2. Match keywords from the task against `tags` and situations. Open **at most 3** lessons.
3. If one matches and really helps, add 1 to its `hits`.

### Staleness check

Before relying on a lesson, look at its `anchors`:

```bash
git log --oneline -1 -- <anchor>          # when the anchor last changed
```

If an anchor changed after the lesson's `date`, mark it **"code has changed, needs re-verification"** when you cite it. Do not treat it as a confirmed fact.

This follows directly from `evidence-grades`: **a stale lesson is a candidate, not confirmed.**

### Do not load everything

Recall does not mean reading the ledger. Take at most 3. A growing ledger must not make every start more expensive, which is why the index and the lessons are separate.

---

## Mode 3: Review (regularly, or at 20 lessons)

Triggers: the user says "review", the ledger passes 20 lessons, or a new major model version arrives.

**Mine first.** The ledger holds only lessons somebody noticed, and repetition itself often goes unnoticed.

```bash
python .claude/tools/mine.py
```

Look at the failure and action veins. Errors hit repeatedly are lesson candidates. For something an agent keeps doing by hand, **first check the belief behind it**. If the belief is false, it is superstition. (L0012: a hundred CRLF normalizations, caused by a checker that raised false alarms.) Write a lesson that stops it.

Then do four things in order:

### 1. Deduplicate

Merge lessons with the same situation into one. The new one `supersedes` the old ones, which move to `docs/lessons/archive/`.

### 2. Mark stale lessons

Run the anchor check on all of them. If an anchor file was deleted or heavily changed, mark the lesson `stale` and decide: re-verify, rewrite or archive.

### 3. Promote (**the most important step of this mode**)

**`hits >= 3` is the threshold for being a candidate, not for promotion.** A count only proves that it happened again. It does not prove the rule helps. **Counting recalls is not causal validation.** Promoted on counts alone, the ledger is just memory search under another name.

Promotion passes four gates, in order, with none skipped:

| Gate | Asks | If it fails |
|---|---|---|
| **1 SCAN** | Does the lesson point to a **specific failure** (a file, a command, a reproducible observation)? | It is an impression, not a lesson. Leave it in the ledger |
| **2 VALIDATE** | **If you remove this one line and change nothing else, does the failure come back?** | Anything unvalidated stays "to be validated" and may not be promoted |
| **3 MUTATE** | Which **class** does it generalize to? If it holds only for this instance, a lesson is enough | Promote the class, not the instance |
| **4 SOLIDIFY** | Is there a **check that runs** and can guard it? | Without a check it stays a lesson, or becomes a skill |

For how to do each gate, see [`references/promotion-gates.md`](references/promotion-gates.md).

After all four gates, decide what it becomes:

| Shape of the lesson | Becomes | Must pass |
|---|---|---|
| Holds in every piece of work and differs from the model's default behaviour | An always-on rule in `rules/` | **All four gates,** and the failure-evidence column in [ABLATION.md](../../ABLATION.md) holds the VALIDATE result, not the lesson itself |
| A reusable method or checklist | A new skill, or part of an existing one | The trigger tests in `se-skill-authoring` |
| An irreversible technical trade-off | An ADR | The three-condition gate |
| Project vocabulary | `CONTEXT.md` | None |
| A fact about the environment (command, path, version) | The project's `CLAUDE.md` | Whether the environment is already the source of truth |

**Do not delete the original lesson after promotion.** Change it to `outcome: promoted` and note where it went. It is the failure evidence behind that rule. Deleting it deletes the evidence in ABLATION.

> This path closes the loop of the whole setup:
> **serendipity (you run into it) → epiphany (you write a lesson) → wisdom (it becomes an always-on rule).**
> A ledger with no path to promotion is only a diary. An always-on rule with no ledger has no evidence.

### 4. Demote

The reverse also holds. If an ablation shows an always-on rule has no lesson or failure evidence behind it, move it back to a skill or delete it.

---

## Mode 4: Purge (a lesson turns out to be wrong)

**Stale is not the same as polluted.** If the world changed, it is stale; use mode 3 and mark it. If **it was wrong from the start**, it is polluted; use this mode.

The difference is danger. A broken cache throws an error and execution stops. Bad memory does not stop anything. The agent keeps making decisions on a false premise **without knowing it**. Broken things make noise; dirty things do not.

Three steps. **Trace** what it affected before touching anything. **Roll back and compensate:** do not erase what is irreversible; add a compensating action and leave a trail. **Recalibrate:** mark it `corrected` but keep the text, because the wrong assumption is the content.

The full procedure is in [`references/purge.md`](references/purge.md).

## Boundaries

- Read and write only `docs/lessons/` and the promotion targets. Do not change code.
- Promoting to an always-on rule **must** add a row to the ABLATION table at the same time, or it breaks maintenance rule 6.
- Write at most **one** lesson per round. Two usually means one does not qualify, or that it was really two rounds.
- A lesson is not a TODO. To-dos go to the issue tracker. The ledger holds only what **has been learned**.

## Done when

**Capture:** the file is written, INDEX has its line, and outcome and expiry condition are filled in (or marked `no-trigger`).
**Recall:** at most 3 lessons were checked, and stale ones are marked for re-verification.
**Review:** deduplication, staleness and promotion were all done, and promoted items are recorded in ABLATION.
**Purge:** everything the wrong lesson affected was traced, then reverted, compensated or marked unverified.
