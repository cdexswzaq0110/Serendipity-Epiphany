# Skill Trigger Evaluation

This is where rule 8 of the maintenance contract is carried out (changing a skill means running the trigger test).

Rule 6 has [`.claude/ABLATION.md`](../../.claude/ABLATION.md). Rule 8 had nothing: the cases were buried under `se-skill-authoring`, could not be rerun and could not be compared. This directory fills that gap.

> **Measured with the Chinese edition.** All results recorded here come from 2.x, when the skills, rules and cases were in Chinese. The descriptions and most cases were rewritten in English in 3.0.0 and **have not been measured again** [unverified].

## Why it exists

**Changing a description changes routing, and without a ruler you can only go by feel.** "This wording is clearer" is the most dangerous judgement after an edit. Clear is for people, triggering is for the model, and the two do not have to agree.

The case set **stops obvious regressions**. It does not prove improvement. There are few cases, run by hand, without statistical significance. Do not use it to claim an effect.

## How to run it

```bash
python docs/eval/run_eval.py
```

Each case opens its own headless session (`claude -p`). The runner extracts the real `Skill` calls, compares them with "should load / should not load", and writes the result to `runs/<time>-<sha>.json`.

**Required: the `claude` CLI, installed and logged in.** If the model never answers (no login, expired login, usage limit), the program stops instead of counting a FAIL:

```bash
npm install -g @anthropic-ai/claude-code
claude auth login
```

Common options: `--list` (only show the parsed cases) · `--runs 1` (quick version) · `--only A` (only the collision group).

**Each case runs twice, and only two correct runs count as PASS.** This is not statistical significance. It only rules out a single random miss.

### Why there is a program

The original plan deliberately had no evaluation framework and stayed manual. **It changed because the manual version was never run.** Typing cases into 16 clean sessions cost so much that "build the ruler first" stayed the next step forever, which is exactly how the first round of `ABLATION.md` kept not happening.

`lessons/0001` had predicted it in its conditions for becoming invalid: if a mechanism can one day measure the effect automatically, it should replace the manual procedure.

The manual procedure still works as a fallback: open a clean session, type in the cases one by one, and record what really loaded.

## Verdicts

| Result | Condition |
|---|---|
| **PASS** | What should load did load, **and** nothing in the "must not load" column loaded |
| **FAIL** | Anything else. Write down what really loaded; that is the useful information |

"No skill loaded at all" is also a FAIL in groups A and B, where every case should hit some skill.

## Parallel dispatch probe

```bash
python docs/eval/run_eval.py --dispatch
```

Runs one real two-axis review and checks whether the two reviewer threads were dispatched together in **the same message**. Three outcomes:

| Verdict | Condition |
|---|---|
| **PASS** | Both dispatches appear in the same message |
| **FAIL** | The environment does batch tool calls, but these two were split |
| **INCONCLUSIVE** | The largest batch of tool calls in any message was 1, so parallelism cannot be measured here |

**The third outcome is not an escape hatch. It is the instrument checking itself.** Headless `claude -p` did not batch any tool calls when this was measured (not even `Read` or `Grep`), so there it always answers INCONCLUSIVE, and that is the truth. **A test with only two outcomes reports "cannot be measured" as "broken".** That mistake really happened once; see [`../lessons/0003`](../lessons/0003-eval-harness-pitfalls.md).

In an interactive session, parallel dispatch was measured and works [confirmed: 2026-09-02]. Measuring it needs another method, which this probe does not cover.

## When it must run

- You change the `description` of any skill (maintenance contract #8)
- You add or delete a skill
- After ablating an always-on rule, because less always-on content should not make routing worse

## Limits (stated first, so that nobody uses this as evidence later)

- Few cases, run by hand, no statistical significance
- The cases are written by us and lean towards our expectations. **Use sentences people really said, not neat new ones**
- The same hit rate does not mean that nothing regressed, only that these cases did not catch it
