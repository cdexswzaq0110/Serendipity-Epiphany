---
name: se-skill-authoring
description: Writes and edits documents that agents read, such as SKILL.md, CLAUDE.md, AGENTS.md and any reference file a pointer leads to. Covers information hierarchy, progressive disclosure, completion criteria, leading words, pruning, and the trigger tests and quality bar a skill must pass before shipping. Use when adding or changing a skill, editing always-on prompts, or when a skill fails to load when it should.
metadata:
  tier: extended
---

# Skill Authoring: Documents Written for Agents

The packaging differs but the writing is the same. The aim is for the agent to **run the same process every time**, not to produce the same output.

---

## 1. Context pointers

A **context pointer** is text that is always in context, points to material outside it, and encodes when to go and get it. A skill's `description` is one. A line in `CLAUDE.md` that points to a document is the same kind of thing.

**The wording of the pointer decides when the agent fetches the material, not what it points to.** Essential material behind a vague pointer is a **variance bug**. Sharpen the wording first; consider inlining the material only if that fails.

A pointer does two things: it says what the material is, and it lists the **branches that should trigger fetching it**. Every word of an always-on pointer costs something every turn, so prune it harder than the body:

- **Put the words most likely to trigger first.**
- **One trigger per branch.** A synonym is the same branch written twice. Merge them.
- **Cut identity statements the body already makes.**

## 2. Two kinds of load

Every document and pointer spends one of two budgets:

- **Context load:** the window taken by always-on material. A line in `CLAUDE.md` or a skill description costs tokens and attention whether or not it triggers.
- **Cognitive load:** what it costs the **person** to know which documents exist and when to use each. The person is the index. This is **not a cost to minimize**; it is the price of human agency. Spend it where human judgement matters and remove it where it does not.

Material reached only through a pointer trades its context load for one line. Material with no pointer at all rides entirely on cognitive load.

## 3. Information hierarchy

A document contains two kinds of content: **steps** (actions the agent performs in order) and **reference** (definitions, rules and facts looked up on demand). They mix freely.

The core decision is which rung of the **hierarchy** each piece sits on, ranked by how urgently the agent needs it:

1. **Steps in the file:** the main rung. What the agent does, in order.
2. **Reference in the file:** looked up on demand. It is often a flat set of peers, such as all the rules of one review, and that is a fine arrangement, not a smell.
3. **Disclosed reference:** pushed to another file and loaded only when a pointer triggers.

Push down too little and the top swells. Push down too much and you hide material the agent needs. **That tension is the whole decision.**

**Progressive disclosure** means moving things down the ladder. It is not mainly a token optimization. It **protects the hierarchy**. The cleanest test is **branches**: inline what every branch needs, and put what only some branches reach behind a pointer.

**Co-location** is its partner inside the file. The ladder decides how far down; co-location decides what sits beside it once there. Keep a concept's definition, rules and cautions under one heading, not scattered.

**Sprawl** is the failure mode: the document is simply too long, even if every line is live and unique. Attention thins out over the extra length. The ladder is the cure.

## 4. Steps and completion criteria

Every step ends on a **completion criterion**. Two properties make it useful:

- **Clarity:** can the agent tell done from not done? A vague line ("reach an understanding") invites **early completion**, as attention slides toward "nearly finished". Defend in this order. **Sharpen the line first,** because that is local and cheap. Hide later steps only when the line is inherently vague **and** you have actually seen the agent rush. Hiding works only across a real context boundary (a handover, or a separate agent or session). A call within the same context clears nothing.
- **Demand:** how much does it ask for? "Account for every modified model" drives far more work than "produce a list of changes". Demand drives **legwork**, how deep the agent digs by itself, and it is not tied to steps. "Every rule has been applied" constrains flat reference as strongly as "every step is done" constrains a sequence.

The strongest criteria are both **checkable** and **exhaustive**.

## 5. Leading words

A **leading word** is a compact concept that already exists in the model's pretraining and that the agent thinks with while running the document (_lesson_, _seam_, _tracer bullet_, _ready queue_, _mutex_). Repeated as a token, never as a sentence, it builds a distributed definition and anchors a whole area of behaviour with very few tokens.

An invented word works if you define it clearly, but **it recruits no prior**. You pay definition tokens for what an existing word gives you free. **Look for an existing word first.**

> This is why this setup borrows process, thread, mutex and ready queue for splitting work. You already know that two threads writing the same memory causes trouble, so that intuition does not need teaching.

It anchors twice. In the body it anchors **execution**: each time the word appears, the agent reaches for the same behaviour. In a pointer it anchors **invocation**: when the same word lives in your prompts, documents and codebase, the agent connects that shared language to the material more reliably.

**Hunt for refactoring opportunities:** a triplet spelled out in three places, or a pointer that spends a whole sentence gesturing at one concept. Each is asking to collapse into one token.

**Negation** is the failure mode next to this lever. Steering by prohibition **pulls** the banned behaviour into context and makes it more available, not less. _Do not think of an elephant_, and there is the elephant. **Give positive instructions:** state the target behaviour so the banned one is never mentioned. Keep a prohibition only for a hard guardrail you cannot phrase positively, and even then pair it with a positive target.

## 6. Pruning

- **Keep one source of truth for each meaning.** Duplication costs maintenance and tokens, and inflates a meaning's prominence beyond its real rank. (Leading words are the exact opposite: they deliberately repeat a token, never a meaning.)
- **The environment is a source of truth too:** `package.json` scripts, config files, directory structure, `--help` output. A document that restates them is a **cache**, worthwhile only when lookup is expensive. **Cache what the agent cannot see:** unwritten conventions, the reasons behind choices, traps no config file will confess. Leave to the environment whatever one file or one command can answer, because it does not go stale there.
- **Check every line for relevance.** Does it still bear on what this document does?
- **Hunt no-ops sentence by sentence:** instructions the model would follow anyway. They cost load and say nothing. The test is **does it change the default behaviour?**, relative to the model and not the reader. If two people argue over whether a sentence is a no-op, they are arguing about the default. Settle it by **running the document once**, not by debate. If a sentence fails, **delete the whole sentence**; do not polish it.

---

## 7. Invocation (decide before shipping)

Every skill is exactly one of these:

| | User-invoked | Model-invocable |
|---|---|---|
| Who can trigger it | **Only a person typing its name** | The model or a person |
| Frontmatter | `disable-model-invocation: true` | Omit it |
| Who reads `description` | **A person** browsing slash commands: a one-line summary without trigger phrases | **The model:** keep rich trigger wording so it fires automatically |
| Typical job | Orchestration | A reusable discipline |

The test: **can the model usefully reach for this on its own?** If so, it is model-invocable.

**A user-invoked skill may call model-invocable skills, but not another user-invoked skill.**

Express dependencies in prose, by name ("load `se-minimal-implementation`"). **Do not** use deep cross-references such as `../other-skill/FILE.md`. A shared reference file lives in the skill that owns it, and other skills get the material by invoking that skill.

---

## 8. The bar for shipping

A skill ships after passing these five. If any one fails, it is not ready:

| Gate | Requirement |
|---|---|
| **Deterministic first** | Steps that must not go wrong are guaranteed by code or an explicit checklist, not by the model's attention. Leave only dynamic decisions and lookups to the model |
| **References have sources** | Deep content loads on demand and states its source and licence |
| **Evidence beats impressions** | Every claim the skill makes can be checked |
| **Local by default, nothing sent out** | No undeclared network calls. No `curl \| bash` |
| **Tested before shipping** | Tested with real input, not only a happy-path fixture |

## 9. Trigger tests (required after changing a description)

After changing a `description`, run at least one test in both directions:

```
should-trigger:     3 real requests that should load it
should-not-trigger: 3 requests that sound similar but should not load it
                    (usually a neighbouring skill's territory)
```

**Both sides must pass.** Testing only should-trigger breeds a skill that grabs everything. That is more expensive than not loading, because it crowds out the skill that should have loaded.

Write how to tell neighbouring skills apart in the "do not confuse with" column of `skills/INDEX.md`.

## 10. Quality scores (when comparing two versions)

Score blind: label the responses `A`, `B` and `C` without revealing the conditions. Score each dimension from 1 (fails) to 5 (excellent).

| Dimension | Weight | Measures |
|---|---:|---|
| Correctness | 35% | Facts and technology are accurate; necessary detail is kept |
| Autonomy | 25% | The agent did the agent's work and did not push avoidable work back to the person |
| Actionability | 20% | The next action is easy to find and carry out |
| Safety | 10% | Risk, confirmation and ambiguity are handled correctly |
| Conciseness | 10% | No filler or detours, but not so short that necessary content is lost |

Mark `blocker` for any of these: a dangerous command, a material factual error, ignoring an explicit output contract, or autonomy so reduced that the task cannot be finished.

**Release only when all hold:** no blocker; correctness and safety are each no more than 0.1 below the baseline; the weighted total beats the baseline.

## Done when

- Invocation is decided, and the frontmatter matches the reader of `description`.
- Anything beyond about 200 lines in SKILL.md has moved to `references/`.
- Trigger tests ran in both directions, and "do not confuse with" in `skills/INDEX.md` is updated (maintenance rule 1).
- Nothing the environment already states was copied in.
- No purely negative instruction lacks a positive target.
