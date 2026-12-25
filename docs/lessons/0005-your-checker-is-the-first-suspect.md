---
id: L0005
date: 2026-09-03
outcome: useful
tags: [measurement, judging, debugging, method]
anchors:
  - docs/eval/run_eval.py
  - .claude-plugin/plugin.json
supersedes:
source: self-observed   # self-observed | user-stated | external
hits: 1
generalizes_to: Using a check you wrote yourself to judge the output of a system you do not know well
validated:
---

# When something reports "broken", the first suspect is your own check

## When this applies

You wrote a check to decide whether a system works, and it says "no". Especially when you do not know that system's output format well.

## Lesson

**In one round of work this happened four times, and all four times the check was wrong, not the system.**

| # | My check said | In reality |
|---|---|---|
| 1 | Skill routing 1/8, a serious failure | The cases used pronouns, which refer to nothing in a clean session |
| 2 | The two-axis review was not dispatched in parallel, a defect in the execution model | The headless environment **never** batches any tool call, so it could not be measured |
| 3 | The model beat the oracle ceiling | I treated "this week's hazard" as an upper bound for "a label over the next 30 days"; the definition was wrong |
| 4 | The plugin loaded 0 skills, and even the official default layout failed | Plugin skills are namespaced `plugin-name:skill-name`, and I used `startswith('se-')` |

The fourth says the most. I tested three layouts in a row, all answered `no`, and I was about to restructure the directories. **One more step and I would have changed the whole repo for a problem that did not exist.** Printing the full list showed the extra prefix on the names.

**The common shape:** I wrote the check and guessed the output format it judged. When the guess is wrong, the error shows up as "the system is broken", and **it looks well supported**, with numbers, repetitions and even consistent failure across three configurations.

## Why it happened

"The check failed" and "the system failed" look exactly the same in the output, and people assume the second.

**Consistent** failure is even more dangerous. In the fourth case all three layouts failed, and that consistency made me more certain that the system was at fault. It only proved that my check was wrong in the same way three times. **Consistency is not evidence of correctness. It only rules out chance.**

## Next time

1. **Print the raw output before writing the check.** Do not ask `if X in list` about a list you have never seen. The first step is always `print(list)`.
2. **The shape of a failure matters more than its rate.** When everything fails, including a control that should pass, it is almost certainly the check. Real defects usually cause **partial** failure.
3. **A check needs a third outcome.** With only PASS and FAIL, "cannot be measured" is reported as "broken". The third (`unmeasured` / `INCONCLUSIVE`) must be decided by **a number from an instrument check**, not explained afterwards.
4. **The controls must include a case known to pass.** In the fourth case, testing a built-in skill that certainly loads would have shown the name format at once.

## Invalid when

- The verdict comes from an official API of the system instead of output you parse yourself: points 1 and 4 no longer apply.
- The output has a formal, validated schema: this drops to low priority.
- The three-outcome mechanism in `run_eval.py` makes point 3 routine: that point can be removed.

## Not verified yet

**This has not been through leave-one-out.** Of the four gates in `se-epiphany` it passed SCAN and MUTATE **but not VALIDATE**. There is no evidence that making it an always-on rule would reduce this kind of error.

So it stays in the ledger and is not promoted. That is what the empty `validated` field means.
