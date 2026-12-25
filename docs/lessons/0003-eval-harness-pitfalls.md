---
id: L0003
date: 2026-09-02
outcome: useful
tags: [eval, measurement, skill, method]
anchors:
  - docs/eval/
  - docs/eval/run_eval.py
  - .claude/skills/INDEX.md
supersedes:
source: self-observed   # self-observed | user-stated | external
hits: 0
---

# Measure the ruler first: the first number from an eval usually measures the tool, not the system

## When this applies

You build any evaluation of model behaviour (skill triggering, routing, a prompt A/B) and get your first number.

## Lesson

**The first version of the eval gave 1/8 and the third gave 4/4, and not one line of what was being tested had changed in between.** The whole difference was in the ruler.

Four traps, each of which produces a number that looks as if the system were broken:

1. **Cases that do not stand alone.** The cases were written as things people really say ("can this be built?", "I'm done, check it for me"). Real conversations have context, but each evaluation session starts from zero. The model answered "what does 'this' refer to?" instead of loading a skill. In 12 of 16 runs nothing was loaded. **A pronoun has nothing to refer to in a clean session.**
2. **Leaked answers.** The case set lives in the repo being tested. With Read and Grep available, the model ran `grep csv`, found `trigger-cases.md` and saw the "should load" column. [confirmed: that grep is in the B1 transcript]
3. **Tool restrictions change behaviour.** Taking away Read and Grep stopped the leak, but **action cases** (fix a bug, add a field, review) lost what they needed to run. The model could only answer "give me the file" and never needed a skill. The FAIL measured the missing tools, not the routing.
4. **The environment cannot show the behaviour at all.** We wanted to know whether two subagents are dispatched in parallel. But headless `claude -p` **sends one tool call per message throughout**: across three runs and 99 assistant messages the largest batch was always 1, including Read, Grep and Bash [confirmed]. The system under test contributed nothing to the observation "no parallelism".

The second and third are **two ends of the same trade-off** and cannot both be solved inside one repo. To have both, the evaluation fixture must be separate from the setup being tested.

For the fourth we later got a control: **the same thing worked at once in an interactive session**, with two `Task` calls in one message and both threads starting together [confirmed: 2026-09-02]. So it was not "it cannot do it" but "it cannot be measured in that environment". The difference decides whether to change the setup or the instrument.

The fourth trap had already cost something. Based on that observation, a report of a "defect in the execution model" was written and three files were changed, all resting on a measurement that could not measure it. **A wrong measurement does not give you no conclusion. It gives you a wrong one that looks well supported.**

## Why it happened

The principle "build the ruler before changing what it measures" states only the order. It does not say that **the ruler needs acceptance criteria too**.

The first ruler was designed around how to judge PASS and FAIL. Nobody asked whether the design would produce FAILs by itself. The first number, 1/8, looked like a serious routing failure, and if we had believed it we would have gone on to "repair" something that was not broken.

## Next time

When the first numbers arrive, **look at the shape of the failures before the ratio**.

- Many cases fail in **the same way** (nothing loaded at all, for example): almost certainly the ruler, not the system. A real routing error is **loading the wrong one**, not collective silence.
- Every case must stand alone: the sentence says what it is about, without earlier context.
- Keep evaluation data where the system under test **cannot read it**, or turn off its search tools.
- Design action cases and judgement cases separately. The first need something real to act on; the second do not.
- Take tools away only when testing a decision. When testing behaviour, do not.
- **Check the instrument at the same time as measuring.** Before measuring X, ask whether this environment can show X at all, by measuring something more basic in the same transcript. Here that is the largest tool batch in one message. If it is 1, parallelism cannot be measured here.
- **A test needs more than PASS and FAIL.** With only two outcomes, "cannot be measured" is reported as "broken". The third is INCONCLUSIVE, and it must be decided by the instrument check, not explained by a person afterwards.

## Invalid when

- With a truly isolated fixture (the setup copied into a temporary project without the case set), the trade-off in points 2 and 3 disappears and half of this should be rewritten.
- If Claude Code offers an official way to evaluate skill triggering, the hand-made details here are replaced.
- If the case set is changed to deliberately vague input to test boundaries, the first point (cases must stand alone) needs rewording, because the vagueness is then intended.
- If the headless CLI later supports several tool calls in one message, recheck point 4 and the INCONCLUSIVE branch of `run_eval.py --dispatch`. Only then could the same observation count as a defect.
