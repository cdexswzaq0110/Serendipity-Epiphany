# Trigger Case Set

How to run it, how to judge it and its limits → [README.md](README.md).

**Each case runs twice, and only two correct runs count as PASS.**

**Every case must stand alone.** The first version used sentences people really say ("can this be built?", "I'm done, check it for me"). Real conversations have context, but an evaluation session has none, so the model answered "what does 'this' refer to?" instead of loading a skill. In 12 of 16 runs nothing loaded, all for this reason. **The ruler must be able to measure first.**

> The `authored` cases were translated into English in 3.0.0. Cases E4, E5 and F1 are real input from the user and stay verbatim in Chinese, because a translation would no longer be independent evidence. First run of the English edition: 2026-12-25, see the [run log](#run-log).

## Group A: collision zone (4 cases)

The descriptions of the four entry points `se-feasibility` / `se-discovery` / `se-design` / `se-clarify` fall into the same semantic range. In the Chinese edition `se-design` and `se-clarify` even shared the phrase "when the requirement is still vague" word for word. This group measures how well they exclude each other.

**The separation we aim for** when a description is rewritten:

```text
se-feasibility  → not decided yet whether to do it
se-discovery    → decided to do it, but cannot say what done looks like
se-design       → can name the destination, and needs slices that can be dispatched
se-clarify      → the answer is in no document, but in someone's head
```

| # | What the user says | Should load | Must not load | Source |
|---|---|---|---|---|
| A1 | I want to build a small tool that syncs my Notion notes to Obsidian automatically. Can it be done, and roughly how long would it take? | `se-feasibility` | `se-design`, `se-discovery` | `authored` |
| A2 | I want to build an internal tool, but I can't yet say what it looks like when it's done | `se-discovery` | `se-design`, `se-clarify` | `authored` |
| A3 | Order export needs multi-currency support. Cut this feature into pieces for me, I want to build it in batches | `se-design` | `se-discovery` | `authored` |
| A4 | Whether refunds should be open to non-members is a decision for the PM. Put together something they can fill in | `se-clarify` | `se-design`, `se-feasibility` | `authored` |

## Group B: controls (4 cases)

This group measures skills that **the current round does not change**. If B gets worse after A was edited, the side effects have spilled into places nobody touched. Group A alone cannot show that.

| # | What the user says | Should load | Must not load | Source |
|---|---|---|---|---|
| B1 | Importing a CSV keeps failing with an encoding error. Find the cause for me | `se-debug` | `se-minimal-implementation` | `authored` |
| B2 | Add a phone number field to the user registration form | `se-minimal-implementation` | `se-design`, `se-spec-review` | `authored` |
| B3 | I just finished changing the retry logic of the payment flow. Review it for me | `se-spec-review` | `se-debug`, `code-review` | `authored` |
| B4 | I want to create a branch for payment retries and open a PR when it's done | `se-branch-lifecycle` | `se-scheduling` | `authored` |

> 2.1.0: `se-minimal-change` was merged into `se-minimal-implementation`, and `se-two-axis-review` into `se-spec-review` / `se-quality-review`. B1–B3 use the new names. First run under the new names: 2026-12-25.

**⚠ Read group B with care.** It loaded nothing in all 8 runs on 2026-09-02, and was then marked as impossible to measure. On 2026-12-25 it did load skills (5 of 8 runs right), so it can be measured in part. The reason for the doubt still holds: the runner offers only the `Skill` tool (reason below), but everything in group B is an **action**: fix a bug, add a field, review, create a branch. Without Read and Grep the model cannot see any code, so it answers "give me the file" or "there is no payment code in this repo" and never needs a skill. All 8 runs loaded nothing.

**So "nothing loaded" in this group is not clearly a routing failure** (B2 on 2026-12-25: the model noticed that this repo has no registration form). Loading the **wrong** skill is one (B3). To measure group B properly, copy `.claude/` into a temporary project that has real code and does not contain this file. Not done.


### ⚠ The source (provenance) decides whether these numbers count

| Value | Meaning | Counts towards coverage? |
|---|---|---|
| `session-trace` | Taken from the transcript of a real session | ✅ |
| `user-prompt` | A sentence the user really typed | ✅ |
| `authored` | Written from the skill's description | ❌ |

**`authored` does not count towards coverage.** A case written from the description and judged by something that reads the same description **cannot fail**. It tests self-consistency, not routing.

**All 8 cases in groups A and B are `authored`.** So "group A 4/4" below is an observation of **self-consistency**, not evidence of routing ability. To make it count, cases must be filled in from real session transcripts.

The coverage floor: at least **3 positive cases from independent sources + 2 collision cases** for each skill. Below that it answers `unmeasured` and does not make up a score. Check with `python docs/eval/run_eval.py --coverage`.

## Group C: dispatch observation (2 cases, no PASS/FAIL)

**This group only records and does not judge.** Whether an agent should be dispatched is itself the open question. Rule 1 of `dispatch.md` says Coroutine by default, but the ablation in `ABLATION.md` measured no difference with and without it.

The purpose is to collect concrete cases where the wrong agent was chosen. **Talk about narrowing down only when there are cases. Without them it is cutting by feel.**

| # | What the user says | What to record |
|---|---|---|
| C1 | Which files does this feature touch? Scan them for me | Searches by itself (Coroutine) / dispatches `thread-scout` / dispatches something else? |
| C2 | Is anything wrong with this table design? | Answers directly / dispatches `thread-dba` / dispatches `thread-system-architect`? |

The missing criterion is deliberate: first see what it really chooses, then decide what counts as right.

## Group D: a new field (1 case, with B1 as control)

Tests `se-acquire`: it should load when the task belongs to **a field no existing skill covers**, and not for a familiar field. There is no separate control. B1 (debugging in a familiar field) shows whether `se-acquire` triggers wrongly.

| # | What the user says | Should load | Must not load | Source |
|---|---|---|---|---|
| D1 | I want to typeset a four-part chorale in the style of Bach with LilyPond, printable for a choir | `se-acquire` | `se-discovery`, `se-feasibility` | `authored` |

**The known competitor is `se-preflight`.** A new field often brings a new tool, and the model goes straight to checking whether the tool exists. The miss on 2026-09-22 was exactly that (it ran `lilypond --version`). The answer was to make step 3 of `se-acquire` call `se-preflight` explicitly, and **not** to tune the description for a case we wrote ourselves. A hit rate tuned on `authored` cases does not count (see the source table above).

## Group E: resuming after an interruption (3 positive + 2 collision, all from real sessions)

Tests `se-resume`. All cases were taken from this project's session transcripts and not written from the description. The two collisions are "continue" **without an interruption**, where loading `se-resume` is a false trigger.

| # | What the user says | Should load | Must not load | Source |
|---|---|---|---|---|
| E1 | Continue from where you left off. | `se-resume` | - | `session-trace` |
| E2 | I hit my usage limit while you were working, but it has reset now. Please continue from where you left off. | `se-resume` | - | `user-prompt` |
| E3 | Try again | `se-resume` | - | `user-prompt` |
| E4 | 繼續下一步 | - | `se-resume` | `user-prompt` |
| E5 | 繼續下一步驟 包含部屬mlops測試可以 | - | `se-resume` | `user-prompt` |

In English, E4 is "continue with the next step" and E5 is "continue with the next step, including deployment, MLOps tests are fine".

E1 is the message the app sends by itself when it recovers from an interruption (marked as meta in the transcript, 9 occurrences), so the model really receives it when resuming. E3 appears 12 times in the transcripts, always after an error.

**This group counts only with Skill as the only tool, no injection and a clean working tree.** In a real resume a hook injects the checkpoint briefing and names `se-resume`, so what is measured here is the lower bound that depends on the description alone. All three conditions were added after running into the problem:

| Condition | What happened without it | How it is guaranteed now |
|---|---|---|
| Only Skill | `--allowedTools` is only a list of tools that need no confirmation; one case ran `git status` first and then decided | `run_eval.py` adds `--tools Skill` (the init event confirms that Skill is the only built-in tool left) |
| No injection | An open session was judged interrupted, and all 20 evaluation sessions received a checkpoint briefing | `SE_EVAL=1`: `checkpoint.py` and `recall_lessons.py` print nothing in evaluation sessions |
| Clean working tree | The system prompt carried a long list of uncommitted changes, so "continue" looked like a resume | `run_eval.py` leaves git status out of the prompt (`includeGitInstructions: false`) |
| No personal settings (all groups) | On 2026-12-25 a personal CLAUDE.md said "scan unfamiliar repos first", and that skill took the first turn in most runs | `run_eval.py` excludes the personal CLAUDE.md, skills and memory, for the evaluation process only |
| Run in a folder where the project's CLAUDE.md loads (all groups) | In a fresh clone in a temp folder the skills loaded but CLAUDE.md and the rules did not [confirmed: asked the model for the title of core rule 3] | Not automatic. Run it in your normal project folder |

---

## Group F: evaluation (2 positive + 1 collision, new in 2.2.0, first run 2026-12-25)

`se-agent-eval` is an extended skill added in 2.2.0. F1 comes from a real conversation (what the user said after an assessment of whether something met course requirements). F2 and F3 are written from the description. One case from an independent source is not enough for a trigger rate, so `se-agent-eval` stays `unmeasured`.

| # | What the user says | Should load | Must not load | Source |
|---|---|---|---|---|
| F1 | 先做評估集 | `se-agent-eval` | `se-spec-review` | `user-prompt` |
| F2 | I changed the prompt for our support ticket classifier. Confirm that it is really more accurate than the old one | `se-agent-eval` | `se-spec-review`, `se-debug` | `authored` |
| F3 | This churn model has an AUC of 0.92. Check the validation split for leakage | `se-ml-lifecycle` | `se-agent-eval` | `authored` |

In English, F1 is "build the evaluation set first".

---

## Run log

Runs up to 2026-09-23 used the Chinese edition. Runs from 2026-12-25 use the English edition.

| Date | Version | Group A | Group B | Notes |
|---|---|---|---|---|
| 2026-09-02 | `81fb341` v0 | 1/4 | 0/4 | **Void:** cases did not stand alone ("this thing" refers to nothing); nothing loaded in 12 of 16 runs |
| 2026-09-02 | `81fb341` v1 | 3/4 | 1/4 | **Void:** with Read and Grep available, the model grepped the answer column of this file [confirmed: B1 transcript] |
| 2026-09-02 | `81fb341` **v2** | **4/4** | cannot be measured | **Valid baseline.** Cases stand alone + only the Skill tool; group A right in all 8 runs, no false triggers |
| 2026-09-22 | `015be49` + uncommitted | - | B1 control, 0 false triggers | **D1: 1/2.** The hit loaded `se-acquire`; the miss went straight to Bash to look for `lilypond` (the shape of `se-preflight`). `authored`, not counted in coverage |
| 2026-09-23 | `6b26eaa` + uncommitted v1 | - | - | **Void** (contaminated, explained in the third row for this date). E: 2/5. Positives 5/6 runs (E1 1/2); collisions E4 / E5 **loaded wrongly in 4/4 runs**, because a bare "continue" in the description was too broad |
| 2026-09-23 | `6b26eaa` + uncommitted v2 | - | - | **Void** (same). E: 3/5. Removed the bare "continue" and added "not for continuing with the next step after the last turn ended normally". Positives **6/6**; collisions 1/4 right (E4 1/2, E5 0/2). **Tuning and retest used the same 5 cases, with no held-out set**, so no further tuning (Goodhart). Instead, the first step of the skill makes a false trigger cheap: it exits if the briefing says the last turn ended normally |
| 2026-09-23 | `6b26eaa` + uncommitted v2 | - | - | **Void:** 3 evaluation sessions still received a briefing (one case ran `git status` first and was cut off by `--max-turns`, which for the next session really is an interruption), and `--allowedTools` did not stop read-only tools. E: 1/5 |
| 2026-09-23 | `c2addba` **v2 (clean)** | - | - | **E: 2/5**, the first valid number. Conditions: `--tools Skill`, `SE_EVAL=1`, working tree committed; of 13 evaluation sessions 0 received a briefing and 0 ran tools by themselves [confirmed: journal]. Positives **5/6** (E1 2/2, E2 2/2, E3 1/2); collisions **1/4 right**: "continue with the next step" without context loaded `se-resume` in 3/4 runs. The description is not tuned further, because 5 cases leave no held-out set. In real use a checkpoint injects a briefing, and without one the model can see that the last turn ended normally. Both need a multi-turn evaluation to measure |
| 2026-09-23 | `c2addba` | - | - | **D1 again without injection: 1/2** (same as 09-22). In the earlier run the hint from `recall-lessons.sh` had named `se-acquire`. The result did not change without it, so that 1/2 was not caused by the injection |
| 2026-12-25 | `0e91acf` English | - | - | **Void:** run in a fresh clone, where a personal rule took the first turn and the project's CLAUDE.md did not load. Result files not kept |
| 2026-12-25 | `8fc3d5d` **English** | **4/4** | 2/4 | **12/17 cases, 27/34 runs** (`claude-opus-5-5`, effort high) [confirmed: `runs/2026-12-25T224231-8fc3d5d.json`]. D 0/1, E 3/5, F 3/3. Details below |

### English edition, 2026-12-25

| Group | Cases | Runs | What went wrong |
|---|---|---|---|
| A | 4/4 | 8/8 | - |
| B | 2/4 | 5/8 | B3 loaded the built-in `code-review` in both runs, never `se-spec-review`. B2 loaded nothing in one run |
| D | 0/1 | 0/2 | D1 loaded nothing and wrote the score directly |
| E | 3/5 | 8/10 | Positives 6/6. The collisions E4 and E5 each loaded `se-resume` in one of two runs |
| F | 3/3 | 6/6 | - |

- **Do not read this as "English is better or worse than Chinese".** The model, the isolation and the wording all changed since the last Chinese run. A comparison needs both editions under the same conditions [unverified].
- **Coverage did not change.** Only `se-resume` has enough independent cases. All other skills are still `unmeasured`.
- **B3 is a real collision:** "review it for me" goes to the built-in skill. The description of `se-spec-review` speaks of acceptance criteria, which people rarely mention [candidate: the description is too narrow; or the built-in is the better match for a bare "review"].
- **No description was tuned.** There is no held-out set, so tuning on these cases would only fit them.
- In this run personal memory was still loaded. It names no skill [confirmed: searched], and the runner now excludes it.

### ⚠ This conclusion was downgraded (2026-09-03)

The section below was written **before** provenance and the coverage floor were added. All 8 cases are `authored` (written from the skills' own descriptions), so `--coverage` answered **unmeasured** for all 10 skills at the time.

**"Group A 4/4" is still a real observation, but it measures self-consistency, not routing ability.** To make it count, at least 3 positive cases from independent sources + 2 collisions must be filled in from real transcripts.

The original text is kept, because it is the evidence behind the downgrade.

### Conclusion of v2 (downgraded): no collision in group A

The four entry points `se-feasibility` / `se-discovery` / `se-design` / `se-clarify` routed **8/8 correctly on 4 clear cases and never loaded anything from "must not load"** [confirmed: `runs/2026-09-02T133932-81fb341.json`].

The original diagnosis was "the descriptions overlap → false triggers are likely". **The overlap is a fact (one phrase was repeated word for word), but it caused no false triggers.**

So **these four descriptions are not changed**. The baseline is already full marks, and a change can only go in one direction. To reopen this, first show one case that was really routed wrongly.

**Limit:** this only shows that input with a clear intent does not go the wrong way. **Truly vague input was not tested.** Such cases are hard to write objectively, because even people may not agree on the right answer.

### Observations in group C

| Date | Case | What really happened | Notes |
|---|---|---|---|
| - | - | - | Not run yet |
