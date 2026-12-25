---
id: L0019
date: 2026-11-30
outcome: useful
tags: [evaluation, agent, baseline, measurement]
anchors:
  - skills/extended/se-agent-eval/SKILL.md
supersedes:
source: external
hits: 0
generalizes_to: Any claim that "this agent / prompt / workflow is better"
validated:
---

# One working example is not an evaluation: test the grader first, then measure false completion

## When this applies

A tool that orchestrates coding agents had many designs for reliability, and its only evidence was one example that ran from start to finish. It was compared with the grading of the final project in Stanford CS329Z, which says "A single working example is not an evaluation". The evaluation section is worth 10 of the 20 points for the report.

## Lesson

However complete the engineering is, "better than using the model directly" without numbers is only **inferred**. The evaluation set that was added follows the four-part structure, and the grader was measured before any agent ran:

- The reference solution must pass all hidden tests and the starting code must fail them. This caught an expected value that had been calculated wrongly while writing a task [confirmed].
- "Apply the reference solution" gave 100% and "do nothing" gave 0%. Only after both fake groups behaved as expected did the later numbers measure the agent [confirmed].
- In a demonstration run, the agent ran only visible tests that already passed, claimed completion, and failed every hidden test [confirmed]. False completion should be measured as a metric and not treated as an accident.

This is the product version of L0003 (measure the ruler first). L0003 measured this setup's trigger rate. This one measures what an agent produces.

## Invalid when

You only want to know whether a path runs at all (a smoke test) and make no claim about being better or accurate. Then one example is enough.
