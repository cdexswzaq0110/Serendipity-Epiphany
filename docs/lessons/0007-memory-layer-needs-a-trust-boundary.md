---
id: L0007
date: 2026-09-07
outcome: useful
tags: [memory, trust boundary, pollution, mechanism]
anchors:
  - .claude/hooks/check_memory.py
  - .claude/skills/se-epiphany/SKILL.md
  - docs/lessons/INDEX.md
supersedes:
source: self-observed
hits: 0
generalizes_to: Any store that later decisions read automatically needs a source label and admission control
validated:
---

# Memory is configuration, so outside content needs a boundary, not only judgement in the moment

## When this applies

Something is about to be written to `docs/lessons/`, `CONTEXT.md` or anywhere else that will be recalled automatically later, and its content does not come entirely from your own observation.

## Lesson

**In an agent system, long-term memory is not data. It is configuration.** Once a lesson is recalled it changes every later decision, just as if a line of an always-on rule had changed. The only difference is that it is loaded dynamically.

So damaged memory and a damaged cache are two different things:

| | Bad cache | **Dirty memory** |
|---|---|---|
| Symptom | Raises an error, execution stops | **None.** Decisions continue on a wrong premise |
| Noticed | At once | Possibly never |
| Repair | Clear it, restart | Trace → roll back / compensate → recalibrate |

**A broken thing makes noise. A dirty one does not.**

### Local evidence: one external write without a gate

`cda8caa` digested an outside list of 10 tips for coding agents into the memory layer and produced L0006. It was handled well: compared item by item, only 4 went into skills, and nothing changed in the always-on content.

**But no mechanism guarded any of it.** It worked because the judgement at the time was right, not because something stood in the way. In another session, or with a more persuasive list, the result could have been different.

**Whatever depends on judgement will fail one day when the judgement is poor.**

## Why it happened

`ABLATION.md` had always controlled **quantity** (always-on content may not grow, and needs failure evidence). Nobody controlled the **source**.

The two can come apart. A claim from an outside article, dressed up as "a lesson I learned", could pass the whole promotion procedure and become always-on. It would get through "is there failure evidence?" because that field can be filled with someone else's failure.

## Next time

1. **Label every lesson with a `source`:** `self-observed` / `user-stated` / `external`. The test is where the **evidence** comes from, not the topic. Comparing an outside list and reaching your own conclusion is `self-observed`. Copying someone's advice is `external`.
2. **`external` may not become an always-on rule.** An outside claim has no local evidence of failure. To become always-on it must first happen here, and then it is a new `self-observed` lesson.
3. **Make this a hook, not prose.** `check_memory.py` blocks before `git commit` and runs whether or not the model cooperates. If a condition can be written as code, it should not be only a reminder.
4. **Use git history for provenance, not another field.** We considered `used_in:` to record each recall, but it depends on someone adding to it by hand, and one omission makes it incomplete. **An incomplete provenance record is more dangerous than none,** because you believe you have checked.

## Invalid when

- `docs/lessons/` moves to an external system (a vector store, a knowledge graph): the frontmatter check in `check_memory.py` no longer works, and admission control must move to the write interface.
- One day a claim from outside really does happen here: it changes from `external` to a new `self-observed` lesson, and point 2 should explain how the two connect.
- The **framework** here (memory pollution versus an ordinary bug, three steps of purging) comes from an outside source. If a better one replaces it, `references/purge.md` must be rewritten, but the local evidence in points 1 to 3 is not affected.

## Not verified yet

**No leave-one-out.** Of the four gates in `se-epiphany` it passed SCAN (`cda8caa` is a concrete instance) and MUTATE (generalized to any store that is read automatically) **but not VALIDATE**. There is no evidence that the hook reduces pollution, because no real pollution has happened here yet.

So it stays in the ledger, the mechanism lives in a hook and a skill, and it adds **0 lines of always-on content**. That is what the empty `validated` means.
