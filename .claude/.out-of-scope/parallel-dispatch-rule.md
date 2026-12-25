# Always-On Rule: "Parallel Means Several Dispatches in One Message"

- **Proposed**: 2026-09-02
- **Rejected**: 2026-09-02
- **Status**: rejected (withdrawn after measurement)

## Concept

`EXECUTION_MODEL.md` and rule 3 in `rules/dispatch.md` both ask to "dispatch everything that can run in parallel at once, using all available parallelism", but **nothing says what the mechanism for parallelism is**.

The proposal: add one sentence to rule 3 in `dispatch.md`, saying that parallelism means putting several dispatches in the same message and that sending them separately is serialization. Also remove the unconditional escape "dispatch one after another when parallelism is insufficient" from Phase 3 of `se-two-axis-review`.

What triggered it: in a measured two-axis review, `thread-reviewer-spec` and `thread-reviewer-standards` were sent in **different assistant messages**, which was judged a violation of "use all available parallelism".

## Why it was rejected

**Two independent reasons, and either would be enough.**

### 1. The original observation could not measure it

In headless `claude -p`, across three runs and 99 assistant messages, **every message contained exactly 1 tool call**. The largest batch was always 1, not only for `Task` but for `Read`, `Grep` and `Bash` too [confirmed: `max_batch` from `docs/eval/run_eval.py --parse-only` on three transcripts].

That environment does not batch any tool calls. The system under test contributed nothing to the observation "no parallelism".

After the change, a new measurement showed **no difference in behaviour at all** [confirmed]. That is direct evidence that the rule had no effect, found even before the instrument check.

### 2. It happens without the rule

On 2026-09-02, on a working tree where **all three changes had already been withdrawn** (`dispatch.md` was back to its original form), an interactive session sent two `Task` calls in the same message, and both reviewer threads started at the same time [confirmed: that conversation is the instance].

**The behaviour is right without the rule.** By the test in `ABLATION.md`, always-on text that changes no behaviour only costs tokens every turn.

### Also: removing the escape would make the document lie

"Dispatch one after another when parallelism is insufficient" in Phase 3 of `se-two-axis-review` is an **accurate description** of a headless environment. Without it, the document would demand something that environment cannot do.

## Precedent

Pitfall 4 in `docs/lessons/0003`, from the same round, records the whole story: a report of a "defect in the execution model" and changes to three files, all resting on a measurement that could not measure it.

## When to reconsider

Only when all three hold **at the same time**:

1. The headless CLI (or whatever measurement environment exists then) supports several tool calls in one message. Otherwise it still cannot be measured.
2. In an environment that can measure it, there is an instance where work **should have run in parallel but was serialized**.
3. The instance **keeps occurring** and was not a single event.

Until there is a concrete instance of the second, the rejection is permanent.
