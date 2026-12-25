---
id: L0010
date: 2026-09-22
outcome: useful
tags: [self-model, consistency, cross-check, measurement]
anchors:
  - .claude/tools/capabilities.py
  - .claude/hooks/recall_lessons.py
  - .claude/tools/lessons.py
supersedes: L0008
source: self-observed
hits: 1
generalizes_to: Any system where several places derive the same fact separately, such as a dashboard and a report, a cache and its source, or two scripts counting one directory
validated: 2026-09-23 checkpoint.sh was registered on six events and the self-model counted 12 hooks. A cross-check test from point 2 (hooks = scripts really registered in the settings) caught it, and it was fixed
---

# What lies is not the hand-written part but the part nobody cross-checked

## When this applies

A system describes itself (a capability list, a health check, a status report) and you must decide which parts to trust. Especially when two or more components compute the same fact (a file count, a version, a state) separately.

## Lesson

L0008 said that in a self-description the hand-written part lies and the generated part does not. **That was wrong.**

The global ledger count in `capabilities.py` was generated and had always been wrong. It looked for `[0-9]*.md` while `lessons.py` writes `G0001-*.md`, so it always reported 0 [confirmed: 0 before the fix, 1 in reality].

**It looked right, for two reasons:**

1. **It was verified before the state that would expose it existed.** When `capabilities.py` first ran, the global ledger was empty and 0 was **the right answer**. G0001 was published later (13:26), and nobody ran the comparison again.
2. **0 is the wrong number that looks most like a true one.** It never feels as if the numbers do not match, because a new ledger may well have 0 entries.

**How it was caught:** after the setup was brought into churn-guard, `recall-lessons.sh` said "1 across projects" and `capabilities.py` said "0 global" on the same screen. Two counts **implemented separately** had to stand side by side.

The hand-written error in L0008 was not caught because it was hand-written either, but because I **checked it against DESIGN_RATIONALE**.

## Why it happened

Two places computed the same quantity, with an unwritten format contract between them (global file names begin with `G`). It was known when `lessons.py` was written. `capabilities.py` followed the habit of the project ledger (names begin with a digit). Each passes its own self-test, because each is right in its own world.

## Next time

1. **The axis of trust is "was it checked against an independent source?", not "hand-written or generated?".**
2. **When two places compute the same quantity, either let one read the other or write a test that compares them.** We did the second: after publishing one lesson, the self-test checks that `capabilities.py` counts 1.
3. **Test that the number follows when the state changes, not just one snapshot.** 0 on an empty ledger is right; still 0 after publishing one is wrong. A check run only in the initial state proves nothing about something that grows.
4. **When you see 0, empty or a default, ask one more question:** is there really nothing, or was nothing counted? (Same class: G0001)

## Invalid when

- The global count calls a function in `lessons.py` directly (a single implementation): the concrete case in point 2 disappears, and the principle holds.

## Tracing and compensation (purge procedure)

- The wrong conclusion of L0008 had already gone to irreversible places: the message of commit `70253c1`, the body of PR #8 and the completion report to the user. **They are not rewritten.** This lesson and the correction in L0008 leave the trace.
- L0008 was never promoted to a rule or skill, so ABLATION needs no downgrade.
- Judgements based on the wrong count: step 0 of `se-acquire` reads the self-model, and the D1 routing test of 2026-09-22 read "0 global". Effect [unknown]: step 1 runs `lessons.py list` whatever the count says, but whether the model skipped anything because of the 0 cannot be confirmed.
