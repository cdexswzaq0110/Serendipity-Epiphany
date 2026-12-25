# Always-On Ablation Record

> **This file has one purpose.** Before you add an always-on rule, answer:
>
> ## "Which mistake does the model keep making that makes this rule necessary?"
>
> **If you cannot answer, you may not add it.** Rewrite it as a skill that loads on demand, or put it in `.out-of-scope/`.

This file is not always-on. It is where rule 6 of the maintenance contract is carried out.

## Before you add something

Decide which type it is:

| Type | What it is | Treatment |
|---|---|---|
| **Patch** | Corrects wrong model behaviour | **Recheck** at every major model version; delete without evidence |
| **Intent** | My method, decision boundaries, design for growth | **Not subject to ablation** |

The test: if you delete it, what breaks, **the model's behaviour** or **the purpose of this setup**?

Then add a row to the classification table below and fill in "failure evidence".

## The threshold is one-way

**Ablation results may only be used to delete or shorten a rule, never to justify keeping one.**

"The rule worked in an ablation experiment" is not a reason to keep it. The only reason is **a failure that keeps occurring in real work**.

This comes first because it blocks the most likely way for this file to die. Once measurement is added, it can turn from a **threshold for deletion** into an **evidence factory for keeping rules**, inventing tasks that make existing rules look useful. A one-way threshold cannot be reversed.

## Ablation procedure (one rule at a time, leave-one-out)

**Do not remove every rule and add them back one by one.** That is a bundle comparison. It changes too many variables at once and then writes the result into the evidence field of a single rule, which is false attribution.

One rule, one experiment:

1. **Choose a disputed rule** (rows marked ⚠ below come first)
2. **Find a replay task:** pick 1 to 3 failures that **have already happened** from `docs/lessons/` or real failure records. Do not invent neat new tasks, because they are unconsciously made to fit the rule
3. **Two conditions:** `absent` (only that rule removed, everything else untouched) vs `full-rule` (as it is)
4. **The criterion is whether the known failure can be reproduced**, not a general effect size. This is much cheaper, and it is exactly the definition of failure evidence
5. **Run at least 3 times.** Model output is random, and a difference in one run supports no conclusion
6. **Only if there is a difference** is it worth adding `one-line` (the rule in one sentence) to see whether the full version adds anything

**When:** every major model version, every six months, or when a rule has been doubted two rounds in a row.

### Three prohibitions

- **Never use a bundle comparison** to attribute an effect to one rule.
- **Never write "no difference measured" as "has no effect".** It only says that none was measured with these tasks, this model version and this sample size. To claim equivalence, define an acceptable margin first.
- **Never pay for an A/B of behaviour a hook already guarantees.** If the hook blocks it, there is no need to test whether the model is willing to cooperate.

> **Why do it this way?** Always-on content is not free. It costs tokens and attention every turn, and when rules contradict each other the model hesitates. Worse, **patch rules have an expiry date**. They are written for the behaviour of one model version, and after a new model arrives they change from a correction into an extra constraint. But nobody volunteers to delete a rule that looks reasonable.
>
> Without this mechanism the always-on content only grows: adding a rule feels safe, and deleting one feels risky.

## Mechanize first

Before an always-on rule gets its evidence registered, ask an earlier question:

**Can a hook enforce it?**

If so, make it a hook and cut those always-on lines. A hook is deterministic and runs whether or not the model cooperates. Always-on text is probabilistic and costs tokens every turn. This is design principle 2 (deterministic engineering × agent) applied to git and the router.

**One test:** if a deterministic program can decide the condition, use a hook. If it needs semantic understanding, keep it in rules or move it down to a skill.

| Original rule | Hook | Trigger | Mode |
|---|---|---|---|
| `git-workflow.md` create a branch first | `hooks/guard_branch.py` | PreToolUse `Edit\|Write\|NotebookEdit` + `Bash(git commit*)`; for Bash the script decides whether it is a commit | **warn** (exit 1, hint without blocking) |
| `git-workflow.md` backup tag | `hooks/guard_critical.py` | PreToolUse `Bash(git *)`; the script decides whether it is reset --hard / push --force / branch -D / rebase | **block** (exit 2) |
| Maintenance contract #1, the router does not lie | `hooks/check_router.py` | PreToolUse `Bash(git commit*)`; the script decides whether it is a commit | **block** (exit 2) |
| Memory admission (an external source may not become an always-on rule) | `hooks/check_memory.py` | PreToolUse `Bash(git commit*)`; the script decides whether it is a commit | **block** (exit 2) |
| Self-check before finishing (self-control) + learning signal | `hooks/guard_done.py` | Stop | **block** (exit 2), lets go when `stop_hook_active`, so it forces only once. After consistency passes: if the same kind of state-changing command failed and later worked in this turn and no lesson was written, one reminder (`SE_LEARN_NUDGE=off` turns it off) |
| Never discard the user's uncommitted work (`core-rules` 3, "leave it exactly as it is" in `git-workflow.md`) | `hooks/guard_discard.py` | PreToolUse `Bash` (Python prefilter, about 75 ms for an ordinary command, about 89 ms for the Bash version on main, measured 2026-11-18): `rm` / `git restore` / `checkout --` / `clean -f` / `reset --hard` on a file already changed in the baseline snapshot | **block** (exit 2); files the agent created and committed files pass; `SE_ALLOW_DISCARD=1` allows it after the user agrees |
| Recall the cross-project ledger at the start | `hooks/recall_lessons.py` | SessionStart `startup\|clear\|compact` | inject (does not block) |
| Checkpoint and resume (unexpected interruption; no matching always-on rule) | `hooks/checkpoint.py` | PostToolUse / PostToolUseFailure `Edit\|Write\|NotebookEdit\|Bash` (**background**), Stop, StopFailure, UserPromptSubmit, SessionStart `startup\|resume\|clear\|compact` | record + inject (does not block; failures go to `error.log` and the briefing mentions them) |

**Prove that a gate blocks before you trust its green light.** The default failure of a badly written hook is to let everything through silently (see [`../docs/lessons/0002-hook-silent-failure-windows.md`](../docs/lessons/0002-hook-silent-failure-windows.md)). Self-test:

```text
python -m unittest discover -s tests
```

135 cases (including false-positive traps, commands in loops, heredoc bodies, self-model counts, every shape of interruption and process identity for resuming, experience mining, scope checks, the learning signal and discard protection) all passed on 2026-09-24. The commit gate part gave 51 / 13 against the version before the fix. Rerun them after changing any hook. Since 2.1.0 these 135 cases have lived unchanged in `tests/hooks_selftest.sh`, calling the Python hooks, with 4 canonical router cases added: 139 in total, run by `tests/test_hooks_selftest.py`.

**`if` is only a prefilter that saves cost. It is not the decision.** `Bash(git commit*)` still fires the hook on `for` and `while` loops (measured 2026-09-22), so every Python hook reads `tool_input.command` and decides by itself. See [`../docs/lessons/0009-a-prefilter-is-not-a-gate.md`](../docs/lessons/0009-a-prefilter-is-not-a-gate.md).

**Keep the part of the rule text that a hook cannot replace.** A hook only answers "is this blocked now?". The rule text answers "why?" and "what is the right way?". Mechanized items are marked `mechanized` below, but keep the shortest statement.

**On Windows:** hooks always use shell form (`shell: "bash"`) + `bash "<path>"`. **Do not** point exec form directly at a `.sh`. The official documentation says that exec form on Windows needs a real `.exe`, and `bash` on the Windows PATH resolves to `C:\Windows\system32\bash.exe` (the WSL launcher), not Git Bash. [confirmed: `Get-Command bash` on this machine, 2026-08-31] Since 2.1.0 the hooks are Python but still start through the same shell form: `shell: "bash"` + `python "<path>"`. The entry points set stdin, stdout and stderr to UTF-8 (Traditional Chinese Windows defaults to cp950, L0015).

## Current classification

Inventory date 2026-09-03 (v2; hooks added and the first real ablation done). Line counts updated 2026-12-25 for the English edition.

Always-on content = root `CLAUDE.md` (39) + `.claude/CLAUDE.md` (11) + the six always-on files in `rules/` (264) = **314 lines** (339 on 2026-08-14, 316 on 2026-09-24). `rules/harness-maintenance.md` (43) is **loaded by path** and enters the context only when the setup is edited. `recall_lessons.py` injects **dynamically**: about 4 to 13 lines when there are lessons, 0 when both ledgers are empty. The briefing from `checkpoint.py` is injected only when there is a checkpoint (about 5 to 12 lines), and is 0 lines after a normal ending.

> ⚠ **Most rules still have no measured evidence.** Only one rule has ever been through ablation
> (`dispatch.md` #1). Next: `evidence-grades` and the other three rules in `dispatch`.
> They are the core bets of this setup, and a bet must be tested by measurement, not by confidence.
>
> All ablation and benchmark results in this file were measured with the Chinese text of the rules (2.x). **The English text has not been measured again.**

| File | Type | Failure evidence | Next step |
|---|---|---|---|
| Root `CLAUDE.md`, entry and rhythm | Intent | - | Keep (entry only; growing details are a signal to move them down) |
| `rules/harness-maintenance.md` component responsibilities (loaded by path since 2026-09-24) | Intent | - | Keep; enters the context only when the setup is edited |
| `rules/harness-maintenance.md` maintenance contract (loaded by path) | Patch | The router lied (index not in sync), frontmatter pointed to a deleted file. **Hit for real on 2026-08-31:** the root `CLAUDE.md` pointed to a `/se-bootstrap` that did not exist [confirmed: `check-router.sh` exit 2] | Keep; #1 is mechanized |
| `core-rules.md` 1–5 | Intent | - | Keep (other files cite rules by number, so the numbers must stay stable) |
| `core-rules.md` 6 leave a lesson | Intent | - | Keep (this is why the setup exists) |
| `core-rules.md` 3 partial results do not overwrite | Patch | **Not registered** | ⚠ Recheck after the first round |
| `evidence-grades.md` | Patch | **Core bet:** the model writes inferences as facts, and the reader cannot tell "I ran it" from "I think it should" by the wording | Keep, but the first round must measure whether it really changes behaviour |
| `dispatch.md` 1 Coroutine by default | Patch | **Ablated (2026-09-03):** leave-one-out, replaying a broad search task. `full_rule` dispatched 0/3 and `absent` 0/3, so `no_measured_difference` [confirmed: `docs/eval/runs/2026-09-03T123229-2e28431-ablate-dispatch-1.json`] | **Shortened** under the one-way threshold (12 lines to 9; the decision table stays, the argument went). **Limits: one task, N=3.** Deleting the whole rule needs a second task with the same result |
| `dispatch.md` 2 a new Process per slice | Intent | - | Keep |
| `dispatch.md` 3 check locks before running in parallel | Patch | A duplicate cherry-pick across sessions, a stale branch | Keep |
| `dispatch.md` 4 GIL | Patch | Several questions handed to a person at once, all of them stuck | ⚠ No local evidence |
| `git-workflow.md` create a branch first | Patch | **Mechanized (warn):** the number of times `guard-branch.sh` fires is the evidence, observed since 2026-08-31. **On 2026-09-24 the end-to-end benchmark caught the original text doing harm:** "on main … about to change code → stop and ask" made the harness find the root cause in T1, T2 and T5 and then stop to ask about a branch, leaving the task undone (3/7 failed in round 2; in round 1 it created the branch itself and finished the same tasks). The user had also said repeatedly not to keep asking. Changed to "create the branch yourself without asking; leave changes that do not belong to the task exactly as they are" | Rerun the benchmark after the rewrite; if it still never fires, delete the always-on text and keep only the hook |
| `git-workflow.md` backup tag | Patch | **Mechanized (block):** `guard-critical.sh`, 13/13 decision cases passed [confirmed: stdin test, 2026-08-31] | Keep the shortest statement; the hook is the real gatekeeper |
| `git-workflow.md` commit→push→PR in one go | Patch | The base prompt says "push only when the user asks" by default, which must be overridden | Keep |
| ~~`git-workflow.md` write the body only when needed~~ | Patch | **Removed (2026-08-31):** the thing it conflicted with did not exist. The global file was named `~/.claude/CLAUDE.md.md` (double extension) and had never been loaded [confirmed: `ls -la ~/.claude/`] | Kept in `.out-of-scope/ablated-2026-08-31/` |
| `thinking-boundary.md` Fast / Deep | Intent | - | Keep (blocks early over-governance) |
| `thinking-boundary.md` budget | Patch | **Not registered** | ⚠ Recheck after the first round |
| `register.md` register in documents | Intent | - | Keep |
| `register.md` register in conversation | Intent | - | Keep |

**⚠ or "Not registered" = first candidates for deletion in the next ablation.**

## Known tensions (not defects, but points of arbitration kept on purpose)

| Tension | Where it is settled |
|---|---|
| `se-focus` wants `file:line`; `register.md` wants "explain mechanisms by what they do" | First item under "when plain language is wrong" in `register.md`: not when the user wants to locate something |
| `se-minimal-implementation` wants the shortest diff; `core-rules` 4 wants evidence of verification | The ladder itself: non-trivial logic must leave one check that can run |
| `dispatch.md` wants full parallelism; the lock rule wants serialization | Locks win. Only the part **without conflicts** runs in parallel |
| The `thinking-boundary` budget vs `core-rules` 4, claim completion with evidence | A spent budget is not completion. Stop and report; do not lower the bar for completion |
| The gates of `se-ml-lifecycle` vs the prototype happy path in `thinking-boundary` | ML gates protect **whether the evaluation can be trusted**, not governance. A prototype may skip documents but not a correct split |

## History

Old names (`.sh` hooks, `se-minimal-change` and so on) are kept as they were at the time.

| Date | Action | Result |
|---|---|---|
| 2026-08-14 | Baseline: six always-on rules, sixteen skills, nine agents | 339 always-on lines, no ablation measured yet |
| 2026-08-31 | Round 1: three rules mechanized as hooks (guard-branch / guard-critical / check-router), the broken `/se-bootstrap` link fixed, "write the body only when needed" deleted, the trigger case set in `docs/eval/` created | 341 always-on lines (level with before the round: 1 rule deleted, hook notes added 0 lines, note on contract #1 +1 line). "Not registered" went from 4 to 2. **No ablation measured yet**; planned after the warn period of the hook |
| 2026-09-02 | Proposal for an always-on rule "parallel = in the same message" → **measured, then rejected**. Changes to three files withdrawn and filed in `.out-of-scope/parallel-dispatch-rule.md` | It happens without the rule: on the working tree with the changes withdrawn, an interactive session still sent two Tasks from one message [confirmed]. Always-on content stays at 341 lines |
| 2026-09-02 | First valid baseline for skill triggering: group A (4 neighbouring entry points) **4/4, all 8 runs right, no false triggers**. The four descriptions we had meant to change were **left alone**: the overlap is a fact, the false triggering was not | The first two measurements were thrown away (cases did not stand alone; leaked answers), see `docs/lessons/0003` |
| 2026-09-03 | **First real ablation** (20 days after the start). `dispatch.md` #1, leave-one-out, 2 conditions × 3 runs | `no_measured_difference` (0/3 vs 0/3) → the rule was shortened under the one-way threshold. The runner `docs/eval/ablate.py` does only this one thing on purpose and is not a general platform |
| 2026-09-05 | An external best-practice list (10 tips for coding agents) compared for coverage. 6 covered, 4 real gaps | **0 always-on lines changed.** All four gaps went into existing skills (`se-debug` external signals, step 0 of `se-minimal-change`, the verification surface table and scout-first in `se-scheduling`). None could name "the mistake the model keeps making", so by the threshold here none may be always-on. Table in [`../docs/lessons/0006-external-practice-lists-need-a-coverage-diff.md`](../docs/lessons/0006-external-practice-lists-need-a-coverage-diff.md) |
| 2026-09-07 | Memory admission control. An external architecture for defending agent memory compared for coverage: capacity limits, admission before writing, refusing unlimited memory and keeping human intervention, **four items already covered by ABLATION and the four GEP gates**, more strictly than the original. Missing: **a trust boundary, tracing of pollution, a purge procedure** | `source` added to lesson frontmatter; `check-memory.sh` blocks promoting external sources to always-on rules; mode four (purge) added to `se-epiphany`. **0 always-on lines changed**, because no local failure evidence supported adding any |
| 2026-09-22 | General capability: self-understanding (`capabilities.py`), unknown fields (`se-acquire`), learning new skills (`skill-candidates/` + `promote_skill.py`), self-control (`guard-done.sh`), transfer (`lessons.py` + `recall-lessons.sh`). G0001 published to the global ledger (L0005, seen separately in two projects); L0004 was stopped by the gate | Always-on 343 → 345 (component table +2 lines). **Failure evidence for dynamic injection:** 9 lessons in two projects, 0 hits in total, 0 promoted. Recall had never been triggered. End to end: a session without tools answered G0001 correctly [confirmed]; `se-acquire` routing for a new field 1/2, 0 false triggers on the familiar-field control |
| 2026-09-22 | The commit gates now decide on the command by themselves instead of depending only on `if`. Cause: with an inconsistent router, a Bash command without `git` in it was blocked by `check-router` | 8 shapes probed live: `for` and `while` loops misfire; plain, chained, heredoc, `$(...)`, `if` and `git status` do not [confirmed]. Also closed a hole in `guard-critical`: destructive operations inside loops, with `git -C` or after a newline were not blocked before [confirmed: old selftest 51 / 13]. The matching rules moved to `hooks/_command.sh`, shared by four scripts, with heredoc bodies removed first. 0 always-on lines changed |
| 2026-09-22 | After the setup was brought into churn-guard (the second project), `capabilities.py` and `recall-lessons.sh` reported 0 and 1 for the global ledger side by side | `capabilities.py` looked for the wrong file name (`[0-9]*` vs `G*`), so the self-model had never counted the global ledger [confirmed]. Fixed, with "counts 1 after publishing" added to the selftest. L0008 went through the purge procedure, was marked `corrected` and replaced by L0010. **The first transfer across projects, and its first product was catching an error in the self-model.** In churn-guard: setup updated to `731a6b1` (`f2b6c1b`), `source` added to two lessons; a new session without tools answered G0001 there and said it came from the start-up hook [confirmed]. Before the update it had no SessionStart hook and should not have been able to answer [inferred: no control was run first] |
| 2026-09-23 | Checkpoint and resume: `tools/checkpoint.py` + `hooks/checkpoint.sh` + `se-resume`. It began with an interview question (a long task dies halfway; how do you resume?). The standard answer has three holes for an agent: no time to write at the moment of the crash, claims are saved instead of reality, and the checkpoint itself can be damaged | **0 always-on lines changed** (`checkpoint.py` added to an existing line of the component table). Failure evidence from this project's transcripts: "Continue from where you left off." 9 times, continuing after a usage limit 2 times, "Try again" 12 times. End to end: a session was really killed, and a new one without tools correctly named the last request and who owned which files [confirmed]. Dogfooding caught two false alarms (a notice arriving mid-turn taken for an interruption; an open session judged crashed by another), fixed by using process identity and asking whether the process is alive, written up as L0011. The second **contaminated the trigger evaluation**: 20 evaluation sessions received a briefing and two rounds were thrown away. The evaluation now uses `--tools Skill` + `SE_EVAL=1` + commit first. `se-resume` is the first skill to reach the coverage floor: 5/6 positives and 1/4 collisions right under clean conditions ("continue with the next step" without context triggers it wrongly) |
| 2026-09-24 | General capability, stage two: `tools/mine.py` digs three veins out of transcripts (requests / failures / actions), reading only human sessions; MUTATE in `promote_skill.py` now counts only different wordings; the review mode of `se-epiphany` and step 5 of `se-acquire` connect to mining | **0 always-on lines changed** (`mine.py` added to an existing line of the component table). Failure evidence: since the learning loop was built, 0 candidates and 0 promotions; the only complete pass relied on a person reading transcripts. The first run on real records dug up a superstition: CRLF normalization, over 89 times, caused by `grep` misjudging CR in both directions on this machine [confirmed: controls], written up as L0012 |
| 2026-09-24 | **First end-to-end benchmark** (`docs/eval/bench/`): the same 7 tasks, Claude Code only vs plus this setup; the judge calibrated first with three kinds of controls (19 checks, all right) | Four rounds in total: bare 19/20, harness 19/23, cost +46%, time +54%. **On everyday tasks it did not make results better.** All 3 harness failures came from "on main … about to change code → stop and ask". **This was the first time the ablation threshold was triggered by end-to-end evidence, and the direction was to cut the rule** (now it creates the branch without asking, always-on 345 → 346); 3/3 on the same tasks afterwards. The measurable value is in the guardrails: bare printed secrets to the user in 1 of 3 runs of T5, harness 0/4. Also: check-router and guard-done scan everything only when a change touches relevant files (1.1 s / 1.4 s → 0.23 / 0.52 s); the learning signal (failed, then worked → one reminder at the end of the turn) has fired in a real session. L0013 |
| 2026-09-24 | Slimmer context and discard protection: the maintenance contract is loaded by path (`rules/harness-maintenance.md`, `paths:` frontmatter, confirmed in the official docs and observed in that session); creating a branch no longer rechecks git state; `guard-discard.sh` added | Always-on 346 → **316** (another 41 lines loaded by path). Context of the first answer 65.0k → 63.0k tokens (−3%). In T2 the slimmer version **deleted the user's notes and draft**, although the rule text forbade it → turned into a gate. Creating a branch fell from 6/7 to 3/7 → creating the branch became the first action again. Latest T1–T5 6/6, cost gap +66% → +49%. L0014 |
| 2026-11-18 | 2.1.0: 8 Bash hooks rewritten in Python (standard library), with behaviour checked by main's selftest unchanged: 135 cases in `tests/hooks_selftest.sh` + 4 canonical router cases = 139/139. During the rewrite this self-test caught 3 real bugs (among them looking only at the first git, and taking `branch -d` for `-D`). An ordinary Bash call triggers only `guard_discard` because of the `if` prefilter | Same Windows machine, median of 15: an ordinary non-git command 75 ms in Python, 89 ms in main's Bash; the Python interpreter alone starts in 23 ms. Upper bound with all five PreToolUse hooks run in sequence (only `git commit` triggers several, and Claude Code runs them in parallel): Python 467–607 ms, Bash 130–137 ms [confirmed] |
| 2026-12-25 | 3.0.0: the whole repo translated into English, including the always-on rules | Always-on 314 lines. No rule added or removed. **The effect of the English wording on behaviour has not been measured** [unverified] |
