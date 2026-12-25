# Dispatch Rules

The full execution model, pools and synchronization primitives are in [`../EXECUTION_MODEL.md`](../EXECUTION_MODEL.md). This file keeps only the four rules that **hold for every dispatch and differ from the model's default behaviour**.

## 1. The default is a Coroutine

If you need a method, **load the skill and keep working in the same context**. Isolation has a start-up cost, so pay it only when it really buys something:

| What it buys | Use |
|---|---|
| No isolation; "splitting the work just looks more professional" | Coroutine |
| Keeping a messy context apart, a read-only second opinion, broad fan-out | **Thread** |
| A clean context, writing to the working tree, crossing a slice boundary | **Process** |

## 2. One Process per slice, and a new Process for the next one

- **Explore, plan, slice: all in one Process, without interruption or compaction.** Each of these steps is the premise of the next. Swapping halfway makes the slices rest on summarized reasoning.
- **Between slices: cut off.** The implementation details of one slice are noise for the next.
- Processes continue from **written output** (a plan file, tests, commits, handover text), not from conversation summaries.
- When planning approaches about 120k tokens, write down the conclusions and start a new Process. Do not push on.

## 3. Check for locks before running in parallel

Ready Queue = the Processes whose `Depends on` are all complete. **Dispatch everything that can run in parallel at once, using all the parallelism the platform allows. Do not hold back.**

But first confirm there is no shared lock. Each of these may have only one holder at a time:

Writes to the same file or module · schema · migration · lockfile · git writes on the same branch · production data or runtime · single hardware such as a GPU · the full test suite

**Before any git write, check that another session has not moved the ref:** `git branch --show-current`, `git log --oneline -3`, `git status`.

**STOP and ask** on any of these warnings: unrecognized changes in **a file you are about to write** (leave unrecognized changes elsewhere as they are and continue), a commit with the same subject but a different SHA, a branch tip that differs from what you last saw, an untracked backup tag or sibling branch, or HEAD pointing to a commit you do not recognize.

A write conflict **is not a dependency**. State the range in conflict and let the scheduler serialize it. Do not chain it with `Depends on`.

## 4. The GIL: ask for one decision at a time

A person's decision is a global lock.

- Look up **facts** yourself when the codebase, documents or tools can confirm them. Do not throw them back as questions.
- Give people only **decisions**, one at a time, with a recommendation, a reason and the main cost.
- When there are several gaps, ask only about those where a wrong guess means redoing the work (at most 3). State your other assumptions and carry on.
- A person must decide when: a requirement has several readings with different observable results; the change would alter approved scope or a public interface; or it involves an irreversible action or how much security risk to accept.
