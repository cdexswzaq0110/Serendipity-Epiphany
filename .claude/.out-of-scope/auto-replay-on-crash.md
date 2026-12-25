# Automatic Replay / Restart After an Interruption

- **Proposed**: 2026-09-23
- **Rejected**: 2026-09-23
- **Status**: conditionally rejected

## Concept

After an agent is interrupted, the system wakes it up by itself and replays the unfinished steps from the checkpoint, without a person. Durable execution in Temporal and replay from a LangGraph checkpointer have this shape.

## Why not

1. **The precondition for replay does not hold.** Temporal and LangGraph can replay because workflow code is deterministic and the parts with side effects are isolated as retryable activities. Every step of an agent is a model decision, and the same input does not guarantee the same action. Replaying tool calls with side effects means pushing twice, opening a second PR or sending a message again.
2. **Automatic restart is long autonomous execution without supervision,** already rejected as the first item in `general-capability-rejected.md`, for the same reason: it conflicts with "a person's decision is a global lock".
3. **Restoring the working tree automatically would destroy someone's work.** Files changed after the checkpoint may be the user's. Rolling the tree back violates rule 3 in `core-rules`. The checkpoint's objects stay in the git object store and can be recovered by hand when needed (`git checkout <tree> -- <path>`), never automatically.

## What we use instead

`tools/checkpoint.py` + `hooks/checkpoint.py` + `skills/extended/se-resume`. Checkpoints are written automatically. The model does the resuming, but it gets the facts first: which changes are its own, which verification is no longer valid, and which side effects already happened.

## When to reconsider

- Every step of some kind of long task can be written as a **deterministic, re-entrant** command (batch data processing, for example) and a person has already made all the decisions. That kind can become a script that resumes by itself (see "Checkpoints inside long-running scripts" in `se-resume`), with no agent involved.
- Automatic restart: the same condition as the first item in `general-capability-rejected.md`.
