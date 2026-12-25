# Runbook

How to use the setup. The structure is defined in [WORKFLOW.md](WORKFLOW.md) and the dispatch vocabulary in [EXECUTION_MODEL.md](EXECUTION_MODEL.md). Neither is repeated here.

## Ask one question before starting

**Can you say now what it looks like when it is done?**

| Answer | Take |
|---|---|
| Yes, and it is small | [A: Just do it](#a-just-do-it) |
| Yes, and it is a feature | [B: Plan a round](#b-plan-a-round) |
| **No** | [C: Clear the fog first](#c-clear-the-fog-first) |
| Yes, but unsure whether it is **worth doing** | [D: Gather evidence first](#d-gather-evidence-first) |

---

## A: Just do it

```
branch → climb the minimal implementation ladder → build the smallest thing that works → run it and look → tear down or go on
```

**Only three things may not be skipped:** branch first, write an ADR for a decision you cannot reverse (it must pass the three-condition gate), and decide at the end whether there is a lesson.

Nothing else is needed: no planning, slicing, coverage or documents.

**Signs that you should leave this path:** you no longer remember which decisions you made, or the work will be handed to someone else.

---

## B: Plan a round

`▸` marks a Process boundary.

### ▸ 1 - From exploration to slices (**do not interrupt**)

Load `se-design` and go all the way through.

Two steps are skipped most often, and they decide how smoothly the rest goes:

| Step | Rule |
|---|---|
| **Set the seams** | Reuse before opening new ones. Use the **highest seam where the behaviour can be observed**. Fewer is better (ideally one). **Confirm before writing the first test** |
| **Slice** | Cut vertically through every layer. Four criteria: complete, independently verifiable, **fits in a new Process**, seams settled |

For a change with a large blast radius, such as a shared type, do not force it into one slice. Go expand → migrate in batches → contract.

After slicing, use `se-scheduling` to build the ready queue. **Maximize the initially ready Processes,** create `Depends on` only for real dependencies, and mark write conflicts as locks.

### ▸ 2..N - One piece of work per Process

```
new context → read this slice's plan → climb the ladder → write tests at the agreed seam → run → commit
```

### ▸ Finish

`se-spec-review`, then `se-quality-review` once the spec fully passes, then `se-branch-lifecycle`. Use `se-epiphany` to leave a lesson only if the next round will need it.

**Do not merge the two axes.** Report Standards and Spec separately, without ranking. "Follows every standard but builds the wrong thing" is the most expensive failure, and merging hides it.

---

## C: Clear the fog first

`se-discovery`. **It produces decisions, not deliverables.**

```
▸ 1     name the destination → scan broadly → create decision nodes → link dependencies → gather evidence with a thread pool → stop
▸ 2..N  one Process resolves one node → write the answer → update the map
▸ Clear now? Hand over to se-design
```

**The two easiest mistakes:**

1. Cutting the fog into ticket-sized pieces too early. The test is "can the question be **stated precisely** now?", not whether it can be answered.
2. Resolving several nodes in one Process. State lives in the map, not in the context.

**The urge to start building means you have reached the edge of the map and should hand over.** It is not permission to speed up.

> This is the heaviest workflow. For a feature you can get your hands around, use B.

---

## D: Gather evidence first

`se-feasibility`. **It produces only an assessment, with no specs and no code changes.**

It suits new technology, external dependencies, cost sensitivity, schedule pressure, or when you are not sure it can be done.

The conclusion uses probability bands, with no falsely precise percentages, and explicitly allows "cannot be assessed". The report ends by asking whether to keep the plan, reduce scope, verify more or stop.

---

## When stuck, look here

| Situation | Action |
|---|---|
| The request may be read two ways | Ask only about gaps that would change the output (at most 3). State your other assumptions and carry on |
| An idea should be challenged before investing | `se-clarify` pressure test: converge on the most missing evidence, the first step today, and confidence |
| The answer is with a **person** | `se-clarify` questionnaire. Do not guess |
| Nobody can say what done looks like | `se-discovery`. Do not start building |
| "What should it look like?" cannot be settled by argument | Build a throwaway prototype. Fold the decision back into real code and discard the prototype |
| A slice does not fit in one Process | Cut too coarsely. Cut again |
| You want to write a test somewhere not in the plan | That is a new seam. Confirm it first |
| Planning approaches about 120k tokens | Write down the conclusions and start a new Process |
| **A file you are about to write** has unrecognized changes | **Stop** and ask (race condition). Leave unrecognized changes in other files as they are and continue. If you just recovered from an interruption, run `checkpoint.py resume` first; it can tell which ones the previous stretch left |
| The last stretch was interrupted (usage limit, disconnect, crash), or `[checkpoint]` appears at the start | `se-resume`: compare with reality before resuming. Do not just follow the conversation summary |
| Two Processes wait for each other | Deadlock: split the dependency or merge them |
| A Process never gets to run | Starvation: shrink its write scope |
| Third attempt at the same bug | Stop changing code, name the assumption that may be wrong, and **write a lesson** |
| You want to write an ADR | If any of the three conditions is missing, do not |

**Three conditions for an ADR:** hard to reverse ∧ confusing without the background ∧ the result of a real trade-off. An ADR is valuable because it is rare.

## Do not do these

| Anti-pattern | Instead |
|---|---|
| One Process from planning through implementation | Break at the boundary; a new Process for each slice |
| Sending a Thread to look professional | No isolation needed means a Coroutine |
| Writing tests without confirming the seam | The seam is an output of planning |
| Cutting horizontally (all the schema first, then the API) | Cut vertically, each slice through every layer |
| Creating `Depends on` from numbering or "might conflict" | That is a lock, not a dependency |
| Grepping once and calling it verified | Run the real command and read the real output |
| Averaging two Workers' contradictory results | Resolve it explicitly, or escalate to the Supervisor |
| Writing an ADR for an obvious choice | If any of the three conditions is missing, do not |
| Preloading the whole skill library for "completeness" | Load only what the current step needs |
| Full planning for a small change | Use A |
| Merging the two review axes into one ranking | Report separately, without ranking |
| Handing a person three decisions at once | The GIL: one at a time |
| Finishing and leaving nothing behind | `se-epiphany` |

## ⚠ Not yet calibrated by measurement

- The size of a slice ("fits in one Process") is an estimate.
- The shape of the budget (subtasks × 2 dispatches + 5 Supervisor consultations) is borrowed and has not been calibrated here.

After your first round, come back and edit this file. It is meant to be rewritten by practice. Write a lesson only when the next round will need it.
