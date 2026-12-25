# Design Rationale

**Before changing any rule, read why it exists.**

Deleting a rule without knowing which problem it solves is the easiest mistake to make with this setup. That rule is usually what remains of a very expensive failure.

---

## Ten core beliefs

Every mechanism here grows out of one of these ten.

### 1. Evidence grades are a first-class citizen

The model's most expensive failure is not "I don't know". It is **writing an inference as if it were a fact**.

The reader cannot tell "I ran it" from "I think it should" by the wording, so both are used the same way. By the time anyone notices, three documents have cited the inference.

So every conclusion that someone will base a decision on carries a grade: `confirmed` / `inferred` / `candidate` / `unknown` / `unverified`. And it **may be neither raised nor lowered** without new evidence. Time pressure cannot turn a candidate into a confirmed fact.

→ `rules/evidence-grades.md`

### 2. Deterministic engineering × agent

**Steps that must not go wrong are guaranteed by code or an explicit checklist. Dynamic decisions and gathering material are left to the model.**

A workflow driven only by language has no hard constraints. On a large change it takes shortcuts and reads only some of the files, the locations it reports drift, and a different wording changes the quality.

So whatever **must not be wrong** (choosing files, matching rules, gate decisions) becomes a checklist or a program. Whatever **needs flexibility** (judgement, trade-offs, going deep) stays with the model.

→ The first release bar in `se-skill-authoring`, the gates in `se-ml-lifecycle`

### 3. Always-on content needs failure evidence

Always-on content is not free. It costs tokens and attention every turn, and contradictory rules make the model hesitate. Patch rules also have an expiry date: after a new model arrives they change from a correction into an extra constraint.

Without a mechanism the always-on content only grows, because adding a rule feels safe and deleting one feels risky.

So every always-on rule must be able to name the mistake the model kept making that made it necessary. **If it cannot, rewrite it as a skill that loads on demand.**

→ `.claude/ABLATION.md`, `docs/lessons/0001`

### 4. Climb the minimal implementation ladder first, but never skip five things

The best code is the line nobody wrote. Seven steps: not needed → already there → standard library → native to the platform → installed dependency → one line → smallest thing that works.

But the ladder **starts after you understand the problem and does not replace understanding**. A small diff you do not understand is not a minimal change. It is a second bug dressed as efficiency.

And five things may never be skipped: understanding the problem · validating input at trust boundaries · handling errors that would lose data · security · accessibility.

→ `se-minimal-implementation`

### 5. A finding is a claim to verify, not a command

A problem raised in review is a **claim that needs verification**. The implementer must reproduce it, fix it if it holds, and give reproducible counter-evidence if it does not.

In the other direction, a reviewer may not refuse to withdraw a finding because it is their own.

When neither side has new evidence, stop arguing and hand the disputed point upward. **Do not ask a third model to vote.** A vote is not evidence. What you need is the smallest test that separates the two positions.

→ `se-spec-review`, `se-quality-review`

### 6. The two axes are not merged

A change can pass one axis and fail the other. It can follow every standard and build the wrong thing, or match the spec exactly and break the project's conventions.

**"All standards pass, but the wrong thing was built" is the most expensive failure.** In a merged ranking, 8 small standards issues push 1 fatal spec issue down the list.

So the spec axis and the standards axis run as isolated Threads. Neither sees the other in the first round, they report separately, and there is no ranking across axes.

→ `se-spec-review`, `se-quality-review`

### 7. Shared language before code

An agent dropped into a project has to guess its jargon while working, and uses 20 words for something one word would say.

A `CONTEXT.md` saves more than tokens. Variables and functions are named consistently, the codebase is easier to navigate, and requirement discussions use the same nouns as the code.

→ `se-context-language`, `rules/register.md`

### 8. Borrow existing vocabulary instead of inventing words

Decomposition is named entirely after the operating system concurrency model: Process, Thread, Coroutine, Mutex, Ready Queue, GIL.

The reason is not that it sounds good. These words already carry rich priors from the model's pretraining. **You already know that two threads writing to the same memory at once cause trouble.** That intuition does not need to be taught again. An invented word calls up no prior, and you spend tokens on definitions to buy what others get for free.

It also makes a common mistake easy to see: **a write conflict is a mutex, not a dependency**. Marking it `Depends on` creates a false critical path out of nothing.

→ `.claude/EXECUTION_MODEL.md`

### 9. A person's decision is a global lock

Handing someone three questions at once means all three are stuck.

So look up the **facts** you can find yourself, and hand over only **decisions**. One at a time, with a recommended answer and its cost. With several gaps, ask only about those where a wrong guess means redoing work, and state assumptions for the rest.

→ `rules/dispatch.md` rule 4

### 10. Leave a searchable lesson when it has value across rounds, with a path to promotion

A ledger without a path to promotion is only a diary. Always-on rules without a ledger have no evidence.

```
serendipity (you run into it) → epiphany (written as a lesson) → wisdom (promoted to an always-on rule)
```

A lesson that was recalled and really helped three times or more is not chance but a pattern. It should be promoted to `rules/`, a skill or an ADR, and at that point it is itself the failure evidence ABLATION asks for.

**This is the only structural difference between this setup and an ordinary development setup.**

→ `se-epiphany`

---

## Why these components

| Component | What it solves | What it does not do |
|---|---|---|
| `rules/` (6 always-on, 1 loaded by path) | Constraints that hold for every piece of work and differ from the model's default | No methodology, which would make the always-on content explode |
| `skills/` (26) | A library of methods, loaded on demand | No unchanging hard rules; those belong in always-on content |
| `agents/` (14) | Dispatch templates for when context isolation, a permission boundary or a second opinion is needed | No skill knowledge, because duplicated knowledge drifts |
| `hooks/` (8) | Conditions that a deterministic program can decide | No judgement that needs semantic understanding |
| `docs/lessons/` | Long-term memory across rounds and projects | No to-dos; those go to the issue tracker |
| `.out-of-scope/` | Rejected mechanisms and the reasons | Not a trash bin, but the memory of decisions |

### Why thick skills and a thin runtime

The more always-on content, the more constraints the model processes every turn, and **most of them have nothing to do with the task at hand**.

Loading on demand costs one line of pointer (the skill's description), and you pay the rest only when you use it. So unchanging hard rules are always-on, and everything else moves down.

One test: **must every task follow it, and does it differ from the model's default?** If either is missing, it is a skill.

---

## What we deliberately do not do

Rejections need a record too. Otherwise the same proposal keeps coming back.

| Not done | Why |
|---|---|
| **A requirement traceability chain, hard sign-off gates, Excel trackers** | That is the cost structure of auditable delivery. Fast iteration by individuals and small teams cannot afford it and does not need it. When it is really needed, it is a separate line, not something to squeeze into this one |
| **Many slash commands and output styles** | Scaffolding written for weak models. On a frontier model it narrows the solution space and makes rules compete |
| **A shadow document in the project summarizing every conversation** | Temporary state belongs to the platform's session and task mechanisms. What is worth keeping goes into a lesson, an ADR or test evidence |
| **Wrapping external CLIs in a wrapper layer** | Only route, never reimagine. A wrapper becomes a liability when upstream changes |
| **Installing system dependencies automatically** | By default only check and do not change the system. Changing it needs explicit permission |
| **Letting the two reviewers see each other's work** | Independence in the first round is the whole value of a two-axis review |
| **A third model voting on a dispute** | A vote is not evidence. What you need is the smallest test that separates the two positions |
| **Benchmark numbers that were never run locally** | Written into a document they are taken as confirmed. That breaks belief 1 |
| **Stuffing a knowledge base into skills** | A skill holds a **procedure**; knowledge stays in notes. A procedure is carried out again and again, while knowledge is looked up now and then. Making knowledge always-on is the most expensive choice |
| **Running autonomously for a long time without supervision** | Directly conflicts with "a person's decision is a global lock". Only the self-control half of autonomy is done: `guard_done.py` does not allow leaving a broken state behind, and forces only once. See `.claude/.out-of-scope/general-capability-rejected.md` |
| **Generating and loading a skill without verification** | An external grading of self-evolving projects calls this a half-finished product: a bolted-on knowledge base without a verification loop. Everything goes to `skill-candidates/` first and is promoted only after three occurrences |
| **Changing the model itself (fine-tuning, RL)** | Structurally impossible for a configuration layer. It changes what the model reads, not what the model is |

To propose any of these again, read this section first and leave a new assessment in `.claude/.out-of-scope/`.

---

## General capability: four properties, one claim

The goal is to give this setup four properties found in definitions of general artificial intelligence. **The model itself does not become smarter.** The harness layer provides these properties, with limits and in a way that can be measured.

| Property | Mechanism | How it is verified |
|---|---|---|
| **Self-understanding** | `tools/capabilities.py` **generates** "what I can do, what was verified, what I cannot do" from source | Generated content can be wrong too (L0010: the global ledger count was always 0; the hook count once took one script for six). The self-test compares it with independent sources |
| **Solving situations nobody taught** | `se-acquire`: admit not knowing → transfer → borrow a neighbour's discipline → settle verification before acting | End-to-end probe: a task in a new field was routed to it 1 out of 2 times, with 0 false triggers on the control (measured again on 09-23 without the start-up recall injection, still 1/2) |
| **Learning new skills** | `skill-candidates/` + `tools/promote_skill.py`: candidates never load automatically and are promoted only after three occurrences | The promotion gate stops candidates that were never used or whose cases were written from the description |
| **Self-control** | `hooks/guard_done.py`: may not finish until the self-check passes, but forces only once | Blocks an inconsistent state, and lets go after blocking once |

One more connects them, **transfer**: `tools/lessons.py` maintains a ledger across projects, and `hooks/recall_lessons.py` brings it up when work starts in any project.

**The claim: generality comes from transferring what was learned, not from stacking capabilities.** This is the only path to generality that fits the evidence discipline here. Stacking capabilities requires proving in advance that they help, while transfer is itself a mechanism for collecting evidence.

### Stage two: the mechanisms exist, but the loop is not turning

Measured two days later (2026-09-24), **the mechanism layer was complete and the loop layer had almost no throughput**:

| Loop | Since it was built |
|---|---|
| Learning new skills (candidate → four gates → real skill) | **0 candidates** |
| Learning from experience (lesson recalled, validated, promoted) | 11 lessons; used 2 times, validated 1 time, promoted 0 times |

The only complete pass from "repeated" to "new capability" was `se-resume`, and that time a **person** read the transcripts and noticed "Continue from where you left off." 9 times. The loop lacked its first step: **noticing repetition**.

People learn skills the same way. What is done deliberately often enough is compiled into an automatic procedure (cognitive architectures call this chunking or proceduralization). So stage two does one thing: it mechanizes noticing repetition, and reuses the existing gates for the rest:

```text
transcripts (human sessions only)
   │  tools/mine.py
   ├─ requests: things the user says repeatedly        → routing gaps / trigger cases for a candidate skill (verbatim, session-trace)
   ├─ failures: errors that keep happening             → candidates for a lesson
   └─ actions: things the agent keeps doing by hand    → candidates for automation, or superstitions
   │
   ▼  first verify that the belief behind the repetition is true (a different method, with controls)
   ▼  the four gates of promote_skill.py / the four promotion gates of se-epiphany (reused)
   ▼  a person approves the promotion (GIL)
```

**Mining produces only candidates, not capabilities.** The first run on real records showed why the "verify the belief" step is needed. One of the top entries in the actions vein was `sed -i 's/\r$//'`, over 89 times. The belief behind it, "the Write tool produces CRLF", was false, and it came from `grep` misjudging CR in both directions on this machine (L0012). **Automating a repetition directly means automating a superstition.**

The tool guards only the integrity of the evidence (verbatim words, with the session, human sessions only, the same sentence counted once). Whether three wordings are the same need is a judgement, left to the model or a person.

### Where the five properties stand

As of 2026-09-24:

| Property | Where it is | Evidence | What the next level needs |
|---|---|---|---|
| Self-understanding | The description was checked against independent sources | The self-model was wrong twice (global ledger count, hook count), and both now have a comparison test | **Calibration:** record "claimed done" against later verification and compute its own false alarm rate |
| Untaught situations | A procedure exists; routing works half the time | `se-acquire` D1 1/2 (still 1/2 without injection) | The method it produces really settles into a candidate |
| Learning new skills | Gates exist, **and an entry point was just added** | 0 candidates; mining added in this round | The first skill seeded by mining that passes all four gates and is promoted |
| Self-control | May not finish broken + can continue after an interruption | `guard-done`; `se-resume` passed end to end | Budget and stop conditions enforced by a mechanism, not by self-discipline |
| Transfer | Recalled, sometimes used | G0001 was answered in churn-guard; L0010 passed VALIDATE | Used in a third project **before the mistake is made** |

This table exists **to prevent self-inflation**. Every "where it is" must point to evidence, and every "next level" must be an event that can be measured.

---

## Checkpoint and resume: what the standard answer misses

The interview question: "A long task dies halfway. How do you design resuming from a checkpoint?" The standard answer is to **save the state after each step and continue from the last finished step after a restart**. That holds for deterministic programs. For an LLM agent it has three holes:

| Assumption of the standard answer | Why it fails for an agent | What we do here |
|---|---|---|
| The program saves its state at the end of each step | At the moment of the crash the agent has no time to write anything; relying on it to "remember the handover" means having no checkpoint | **A hook writes automatically** (a write-ahead journal): the fingerprint of the working tree after each tool call, and `turn_end` / `turn_failed` at the end of a turn |
| The saved state is true | "Step 3 is done" is a claim. The most dangerous windows are **done but not recorded** and **recorded but not finished** | **The checkpoint stores fingerprints, not claims.** On resume it is compared with reality (fsck): steps have a `done-when` command, verification is tied to the fingerprint of the working tree, and actions with side effects are checked before they are done |
| The checkpoint itself is written completely | A checkpoint can be cut off halfway too, and the next entry then joins the damaged line and is lost with it (the self-test really caught this) | Append-only JSONL; skip damaged lines when reading, and add the missing newline before writing |

Two more things the standard answer does not mention are especially expensive for an agent: **files someone changed after the interruption** (overwriting them on resume destroys another person's work) and **decisions a person has already made** (asking again after resuming loses their trust). The first is identified by comparing fingerprints, the second is recorded by `checkpoint.py decide`.

Deciding whether there was an interruption: **did the last other process that touched the working tree end its turn normally? Without an end marker, ask whether that process still exists.** "No end seen" alone cannot tell a crash from work in progress. The first version did only that, reported an open session as crashed, injected the notice into every later evaluation session, and two rounds of evaluation had to be thrown away (L0011). Whether a process is alive is a fact you can ask the operating system for, so there is no need to infer it. A session that only talks and changes no files (such as a trigger evaluation) does not count as interrupted, and cannot close someone else's interruption either.

Deliberately not done: **automatic replay**. Replay as in Temporal or LangGraph assumes deterministic workflow code. Each step of an agent is a model decision, and replaying tool calls with side effects means pushing twice or opening a second PR. Resuming always goes back to the model, but reality is put in front of it first. See `.out-of-scope/auto-replay-on-crash.md`.

---

## The two specialist fields

System design and ML are specialist workflows that **trigger only when the problem comes up**. Not every project needs them. They have their own stages and gates because these two fields fail in special ways:

| Field | What is special | Answer |
|---|---|---|
| **System design** | The most common failures are "placing components before any estimate" and "a little about everything, nothing in depth". So numbers come first, and 2 or 3 bottlenecks must be chosen for a deep dive | `se-system-design`, `thread-system-architect` |
| **ML** | The most common failure is "the evaluation design is wrong, but the score looks great". So split and leakage come before models and tuning, and no stage starts before its gate passes | `se-ml-lifecycle`, `process-ml-engineer`, `thread-ml-auditor` |
| **ML interpretability** | The second most common failure is **writing "the model depends on X" as "X causes Y"**, which is belief 1 in the form it takes in ML. So Gate 3F requires measured rank stability and forbids causal wording without a label | `se-ml-lifecycle` Stage 6, `thread-ml-interpreter` |

What they share: **what must not go wrong is guaranteed by a gate or checklist (belief 2), and every conclusion carries an evidence grade (belief 1).**

---

## Maintaining this document

- You add an always-on rule → register the failure evidence in ABLATION. **No** new section here is needed, unless it changes a core belief.
- You reject a mechanism → add a row to "What we deliberately do not do" and leave a file in `.out-of-scope/`.
- Real work disproves a belief → **change it, and write a lesson about how it was disproved**. A disproved belief is not a failure. It is evidence that this setup works.
