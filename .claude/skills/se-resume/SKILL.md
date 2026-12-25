---
name: se-resume
description: Resumes work after an interruption such as a usage limit, lost connection, crash or manual stop. Checks reality against the checkpoint before continuing. Which uncommitted changes came from the last stretch, which were made by others since, which verification is no longer valid, and which steps with side effects already happened. Also covers leaving resumable checkpoints when starting long work. Use when the previous stretch was cut off, when the user says "continue where we stopped", "it just disconnected", "my usage reset" or "try again", when a [checkpoint] notice appears at the start, or before starting work too long to finish in one go. "Continue with the next step" after a turn that ended normally is not a resume and does not need this.
metadata:
  tier: extended
---

# Resume

**Resuming is not "follow the notes from last time". It is "check reality first, then decide where to continue".**

Every claim left by the last stretch (a conversation summary, "tests pass", "step 3 is done") drops to **inferred** after an interruption. The two most common states at that moment are "done but not recorded" and "recorded but not done".

---

## Where checkpoints come from

`hooks/checkpoint.py` writes them automatically, so you do not need to remember (`tools/checkpoint.py` does the work):

| Event | What is recorded |
|---|---|
| After every Edit, Write or Bash | A fingerprint of the whole working tree, HEAD and branch (in the background, so it does not slow work) |
| A turn ends normally or with an API error | `turn_end` or `turn_failed` (with the reason, such as `rate_limit`) |
| The user sends a message | The original text, which later answers "what were we doing?" |

**How an interruption is detected:** did the last *other* process that touched the working tree end its turn normally? With no end marker, it checks whether that Claude Code process (`CLAUDE_PID`) is still alive. If it is, the work is **concurrent**, not interrupted. For the caller's own process it trusts only a positive failure signal (`turn_failed`), and never concludes from "has not ended yet" that it crashed (`docs/lessons/0011`).

When there is a checkpoint, a new session (including `--resume`) prints a `[checkpoint]` briefing. After an API error such as a usage limit, the next message in the same session also gets one reminder.

The journal is `.git/serendipity/journal.jsonl`. It is not version-controlled, and each worktree has its own.

## Resume in five steps (the order matters)

```bash
python .claude/tools/checkpoint.py resume
```

**Read the first line first.** If it says the previous stretch ended normally and there is nothing to resume, this skill stops here. Do what the user originally asked. "Continue" after a turn that ended normally just means go on.

### 1. Deal with any git operation in progress

If the briefing shows `Git operation in progress` (rebase, merge, cherry-pick and so on), **do nothing else before that**. If you start new work on a half-finished rebase, every later commit sits on an uncertain state. Read `git status` carefully, then choose `--continue` or `--abort`. (`--abort` is a destructive operation, so create a backup tag first.)

### 2. Claim: which changes came from the last stretch?

| The briefing says | Meaning | Do |
|---|---|---|
| "The working tree is identical to the checkpoint" | All uncommitted changes existed before the last action of the previous stretch | You may take over **without asking**. This is the evidence that exempts you from the third warning in `dispatch.md` |
| "Files changed after the checkpoint" | Someone (the user or another session) changed them after the interruption | **Treat them under the third warning in `dispatch.md`: STOP and confirm.** Do not overwrite |
| "HEAD moved after the checkpoint" | Someone committed, switched branches or reset | Run `git log --oneline -5` to see who, then continue |

**"Left by the last stretch" does not mean "edited by the agent".** Files written by other programs in the same period are counted too. The briefing tells you when, not who.

### 3. Rerun invalid verification first

For every item marked `working tree changed, treat as unverified`, **rerun it before writing anything new**. A green result from before the interruption holds only for the tree at that time. If you build on a broken state, you will not know which layer broke when something next fails.

### 4. Continue from the first step that does not hold in reality

`resume` runs `--done-when` for each step:

| Briefing | Meaning |
|---|---|
| `✓ holds in reality` | Done. Skip it |
| `✓ holds in reality (completion not recorded; may have been cut off right after)` | **The most dangerous window:** the side effect happened but was not recorded. Skip it; do not repeat it |
| `✗ does not hold (recorded as done, but not true in reality)` | The record says done and reality disagrees. Reality wins, so redo it |
| `← resume here` | The point to continue from |

**Before repeating a step with side effects, check whether it already happened:**

| Action | Has it happened? |
|---|---|
| commit | `git log --oneline -5`, and whether `git status` is clean |
| push | `git fetch -q && git rev-parse HEAD origin/<branch>` shows the same SHA twice |
| Open a PR | `gh pr list --head <branch> --state all` |
| Merge a PR | `gh pr view <n> --json state` |
| Delete a remote branch | `git ls-remote --heads origin <branch>` is empty |
| tag | `git tag -l <name>`; on the remote, `git ls-remote --tags origin <name>` |
| Write to an external system (API, database, message) | Use an idempotency key, or look before writing. **If you cannot tell, ask a person; do not resend** |

### 5. Do not ask again about settled decisions

`Decided` in the briefing lists answers the user gave before the interruption. **Do not ask again.** Nothing loses trust faster when resuming than being asked a question you already answered.

---

## Leave checkpoints when starting long work

The hook records the working tree, but there are three things it cannot see. You write those:

```bash
# Steps and completion conditions. A condition must be checkable by a command, not "feels done"
python .claude/tools/checkpoint.py step add S1 "Payment retry logic" --done-when "pytest tests/test_retry.py -q"
python .claude/tools/checkpoint.py step add S2 "Push to remote" --done-when 'test "$(git rev-parse HEAD)" = "$(git rev-parse @{u})"'
python .claude/tools/checkpoint.py step done S1

# Verification. The evidence is tied to the current tree fingerprint and expires when the tree changes
python .claude/tools/checkpoint.py verify -- python -m unittest discover -s tests

# Decisions the user made. Record them as soon as you have the answer
python .claude/tools/checkpoint.py decide "Can non-members get a refund?" "No"

# The whole stretch is finished (after merging)
python .claude/tools/checkpoint.py close
```

**When steps are worth writing:** the work will take more than one turn, or includes side effects (push, PR, deploy, sending a message). For a small change finished in one turn, what the hook records is enough.

## Checkpoints inside long-running scripts

A long script being interrupted (training, batch jobs, evaluation) is a different matter from an agent being interrupted. The script must be able to resume by itself:

1. **Save each unit as it finishes.** Do not compute everything and write once at the end.
2. **Skip outputs that already exist** on a rerun (`if out.exists(): continue`).
3. **Write a temporary file, then rename it atomically** (Python `os.replace`). If the write is cut off, the old complete output is still there (core rule 3).
4. **Record the seed and settings,** so both halves belong to the same experiment.

## Boundaries

- Checkpoints live only in `.git/`. **Do not write the briefing into the repo.** It is temporary state, not documentation.
- `[checkpoint] No record` does not mean nothing was interrupted. The hook may not be installed or may not have run, or the repo may have just been cloned.
- If the briefing says the recorder had errors, the checkpoint may be incomplete. Lower every other judgement by one grade.
- A planned handover (deliberately switching sessions) uses `templates/HANDOFF.md`. This skill is for interruptions **nobody planned**.

## Done when

- Any git operation in progress was dealt with.
- Files others changed after the checkpoint were confirmed and not overwritten.
- Invalid verification was rerun and its results reported.
- Work continued from the first step that did not hold in reality, and reality was checked before repeating any side effect.
- No settled decision was asked again.
