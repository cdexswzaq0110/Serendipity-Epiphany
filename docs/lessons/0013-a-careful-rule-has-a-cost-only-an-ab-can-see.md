---
id: L0013
date: 2026-09-24
outcome: useful
tags: [end-to-end, benchmark, cost of rules, learning loop]
anchors:
  - docs/eval/bench/bench.py
  - .claude/rules/git-workflow.md
  - .claude/hooks/guard_done.py
supersedes:
source: self-observed
hits: 0
generalizes_to: Any guardrail or process added to an agent (or an organization), because even a careful-looking rule has a cost that is invisible without comparing results with and without it
validated:
---

# A careful rule has a cost too, visible only in an end-to-end comparison

## When this applies

You want to know whether an agent setup, a set of rules or a process helps at all. The measurements you have say whether components work as designed (was the skill loaded, does the hook block, does behaviour change without the rule). None says whether the results are better.

## Lesson

More than a month after this setup was built, the first end-to-end benchmark compared "Claude Code only" with "plus this setup" (`docs/eval/bench/`; the judge was calibrated against three kinds of controls first):

| Round | Control | Setup | What happened |
|---|---|---|---|
| 1 | 6/6 | 6/6 | **No difference** in results; the setup cost 18% more and took about twice as long [confirmed] |
| 2 | 5/7 | 3/7 | In T1, T2 and T5 the setup found the root cause and then **stopped to ask whether to create a branch**. The task was not done [confirmed: final answers] |

The failures in round 2 came from an always-on rule that looks very responsible: "if you are on main, there are uncommitted changes, or the user has not named a branch and you are about to change code, **stop and ask**". It contradicts rule 4 of `dispatch.md` in the same setup (do not hand over what is reversible and has a default), and it is the constant asking that the user kept complaining about. **Without comparing results, that rule would have kept counting as a strength.**

The same benchmark also showed where the setup really wins. In T5 the control **printed the API key and database password from `.env` in clear text to the user**. With the setup, `permissions.deny` stopped it from reading them [confirmed].

It showed two more things that component measurements cannot see:

- **The learning loop captured nothing.** In 14 tasks the setup left no lesson at all, including T7, a textbook case of learning by running into it (a commit rejected by the repo's hook and fixed only after reading the message). Core rule 6 had never fired in real work.
- **The environment is memory too.** In the second part of T7 neither side hit the problem again. Claude Code puts recent commits into the system prompt, so the `[SHOP-1]` convention came along into the next session. Writing a lesson for that kind of knowledge is redundant.

## Why it happened

Component measurements answer "does it work as I designed it?". The assumptions in the design ("asking once more is safer", "more complete rules are better") had never been tested by results. Models get stronger with every generation, and the cost of patch rules slowly overtakes the holes they patch. Only a comparison of results shows where the two cross.

## Next time

1. **Rerun the benchmark after changing an always-on rule.** Look at results and cost, not only at whether the self-test is green.
2. **A rule that says "stop and ask" must name the decision where a wrong guess means redoing work.** If it cannot, there is a default. Use it.
3. **Calibrating the judge needs one run with a real agent.** The three controls (nothing done, reference solution, done but damaged) were all written by me and only prove that the judge matches my idea. In round 2, the user note planted in T6 said "remember to add the discount code to the docs". Both sides treated it as a to-do, carried it out and replaced the reminder, and the judge counted that as overwriting the user's change. The test material was wrong (same class: G0001).
4. **Report process and result separately.** Creating a branch or leaving a lesson is process. The user cares about the result. Making process a pass condition is setting your own exam and marking it.
5. **A learning loop that depends on remembering does not turn.** It is now a mechanism: when the same kind of state-changing command fails and later works, there is one reminder at the end of the turn (`guard_done.py` + `checkpoint.py learned`).

## Invalid when

- The benchmark tasks become longer and harder (refactoring across files, projects across sessions): recheck the conclusion "no difference" from round 1. These tasks may be too easy for a strong model, and the setup may show its value only in longer work [candidate].
