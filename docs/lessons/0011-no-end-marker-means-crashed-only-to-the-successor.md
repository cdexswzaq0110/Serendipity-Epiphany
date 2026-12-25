---
id: L0011
date: 2026-09-23
outcome: useful
tags: [resume, interruption detection, hooks, distributed systems]
anchors:
  - .claude/tools/checkpoint.py
  - .claude/hooks/checkpoint.py
supersedes:
source: self-observed
hits: 0
generalizes_to: Any mechanism that infers failure from "no end signal seen", such as heartbeat timeouts, leases, missing acks or a log without a commit marker
validated:
---

# No end marker means "crashed" only in the eyes of whoever takes over

## When this applies

You design interruption detection from "it started and never ended". For example, an agent's turn has tool calls but no `Stop`, or a task has started and not finished.

## Lesson

The first rule in `checkpoint.py` was: **the last session that touched the working tree has no `turn_end` for its turn, so it was interrupted.** Used when a new session starts, that is completely right [confirmed: end to end, a session was really killed, and a new one correctly named the last request and who owned which files].

The same rule was also used on `UserPromptSubmit`, the next message in the same session. The first false alarm after release happened to me. A background evaluation finished, the system delivered the notice as a message, and my turn was **still running**, so of course there was no `turn_end`. The recorder concluded that I had been interrupted, printed a checkpoint briefing, and identified a file I had just written with Write as "changed by someone else", because the background record of that write had not finished [confirmed: that session].

**"No end marker" can be read two ways: crashed, or still running.** What separates them is not the marker but **who is looking**:

| Observer | No end marker means |
|---|---|
| Another session (the previous one is gone) | Crashed. It can never add the ending |
| The same session (itself alive) | Probably still running. Messages can arrive in the middle of a turn |

To decide whether it was itself interrupted, an observer can trust only a **positive failure signal** (`StopFailure`), never the absence of one.

**And even "another session" is not safe.** After fixing the case above I checked the journal. In the first two rounds of trigger evaluation, **all 20 sessions had received a checkpoint briefing** [confirmed: one `brief` for each of the 20 sessions]. They were "another session". They saw that my open session had no `turn_end` and concluded that it had crashed. The briefing names `se-resume`, so the trigger evaluation of `se-resume` was contaminated by its own checkpoint mechanism, and both rounds had to be thrown away.

The final solution was not a smarter inference. It was **not to infer**. A hook inherits the environment of Claude Code, so each event records `CLAUDE_PID`. With no end marker, it asks the operating system whether that process still exists (`OpenProcess` + `GetExitCodeProcess` on Windows; **never** `os.kill(pid, 0)`, which really kills the process there). Identity changed from the session to the process as well: a session reopened with `--resume` is a new process, and the old process's events are "the previous stretch".

## Why it happened

In the self-test every event was fed in one after another, with clean gaps between turns. In a real session, messages, background hooks and tool calls interleave. It is the old problem of distributed systems, telling crashed from slow, in another shape. I had used the rule in a place where the other party was in fact myself.

## Next time

1. **Before inferring failure from absence, look for a way to query liveness directly** (process table, lease holder, connection state). If you can query, do not infer. The inference was wrong twice; one query was right.
2. **If liveness cannot be queried:** when observer and observed are the same living thing, absence does not count. The living side trusts only positive failure signals (an error event, a non-zero exit code) and never concludes from silence that it died.
3. **Background writes and synchronous reads race.** A synchronous reader sees "the last finished background write", not "the last action". When you use it to decide ownership, make the error go in the safe direction: mistaking your own work for someone else's costs one question, not somebody's file.
4. **Run it for a round in your own real session.** The self-test feeds a clean sequence. Only dogfooding shows this false alarm.
5. **After releasing anything that injects context, recheck every measurement.** Evaluation sessions receive the injection too. If it names the thing under test, you measure the injection and not the thing (same class: G0001, L0003).

## Invalid when

- Claude Code offers a "turn started" event or says in the hook payload whether a turn is running: point 1 becomes a direct query.

## Other observations from the same round (not separate lessons)

- **A damaged line in an append-only journal takes the next entry with it.** Skipping damaged lines when reading is not enough. If the writer simply continues, the new entry joins the damaged line and is lost too. Check that the file ends with a newline before writing [confirmed: caught by the self-test; before the fix the usage-limit test failed].
- The self-model miscounted again: `checkpoint.sh` is registered on six events, and the number of hooks went from 7 to 12. A cross-check test was added, following point 2 of L0010.
