---
name: se-agent-eval
description: Designs evaluations for an LLM feature or coding agent, turning "looks fine" into a number you can rerun. Each task is a request, an environment, a stop condition and a grader. Grades with hidden tests the agent cannot see, validates the grader with a reference solution and a do-nothing run, repeats k times against a baseline, and reports pass@1, pass^k and "claimed done but failed". Use before claiming a prompt, agent workflow or model is better or how accurate it is, when comparing two approaches, when building a test set or regression gate for an AI feature, or when about to conclude from a single run.
metadata:
  tier: extended
---

# Agent Eval

**One run that looks fine is not an evaluation.** This skill answers "how do we know it is really better?". For model scores and data splits (split, leakage, metric), use `se-ml-lifecycle`. The trigger-rate measurements for this setup itself are in `docs/eval/`.

## Steps

1. **Write the question first.** For example: "Given the same request, is A more reliable than B? By how much, and at what cost?" A number with nothing to compare it to means little. Have at least one baseline: the simplest method, the previous version, or the model used directly.
2. **Every task has four parts.** The request (given unchanged to every group), the environment (starting code or data, with versions), the stop condition (a limit on time or calls; going over counts as a timeout) and the grader. Make the grader a program whenever possible, using tests or exact comparison. If only an LLM can judge it, see step 6.
3. **The agent cannot see the grader.** Keep hidden tests outside the agent's working directory, and copy them in only after it finishes. Test only behaviour the request states. Anything the request leaves unclear cannot be tested.
4. **Validate the grader before the agent.** Every task has a reference solution. The starting state must fail and the reference solution must pass. Then run two fake groups: apply the reference solution (must score 100%) and do nothing (must score 0%). If either is off, every later number is measuring the grader.
5. **Repeat each group k times.** pass@1 is the average success rate. pass@k is the share of tasks with at least one success in k runs. **pass^k is the share of tasks where all k runs succeed**, which is reliability, the number to watch before going live. Record time, calls and tokens too.
6. **When an LLM is the judge,** write its prompt as separate questions that can each be decided. Calibrate it on a small human-labelled set first and record the agreement rate. Pairwise comparison beats absolute scores. Do not let a model judge itself.
7. **Measure "claimed done but failed":** the share of runs where the agent says it is finished and the grader disagrees. This directly measures whether it verifies before claiming completion.
8. **Analyse errors before changing prompts.** Sort the failures into kinds: misunderstood request, wrong split, environment, grader error and so on. Fix the largest kind, then compare before and after on the same evaluation. Keep the tasks used for tuning apart from the tasks in the final report, or the numbers will be inflated.

## Output

A rerunnable report: the task list, pass@1, pass@k and pass^k for each group, time and cost, failure kinds, per-task detail, and the date, model and versions.

## Done when

- The reference solution and do-nothing groups scored as expected.
- There is a baseline, k is at least 2, and every number states its n.
- With few tasks (up to a few dozen), the report says it is a regression baseline and not a claim about accuracy.

## Anti-patterns

- Using one successful example as evidence.
- Using the agent's own tests or conclusions as the grader.
- Comparing before the grader has been validated.
- Reporting only average success, without pass^k or failure kinds.

For a complete example (12 tasks, runner, report format), see `references/worked-example.md`.
