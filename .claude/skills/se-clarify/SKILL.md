---
name: se-clarify
description: Clarifies requirements and ideas until they can be acted on, before any investment. Three modes. Decision tree interview asks the whole frontier each round until no branch is left unexplored. Pressure test runs a formed plan through fixed angles and forces it down to the most missing piece of evidence. Questionnaire turns decisions into a document for whoever has the answers. Use when a requirement is still vague, when a plan's premises need testing first, when a request can be read two ways, or when the answer is in someone's head rather than any document.
metadata:
  tier: extended
---

# Clarify

**The most common failure is misunderstanding, not incompetence.** You think the other side knows what you want, until the thing is built and it turns out they understood something else from the start.

There are three modes. Decide which one applies before you begin:

| Situation | Mode |
|---|---|
| The requirement is vague and needs thinking through together | **Decision tree** |
| The idea is formed and should be challenged before investing | **Pressure test** |
| The answer is with **someone else**, not with you or in a file | **Questionnaire** |

---

## Mode 1: Decision tree

Picture the whole decision space as a tree, where each decision opens the ones that hang below it.

**Work in rounds.**

**The frontier** is every decision whose prerequisites are settled: the questions you can ask **now**, without guessing an answer you have not heard yet.

**Ask the whole frontier in one round.** Number each question and give your recommended answer. Then **wait for the user** before the next round.

```
❓ **Q1** - **<question title>**: <the question; may run to several paragraphs or include options>

➡️ <your recommended answer, with one sentence on why and what it costs>
```

Each round of answers **reshapes the tree**. Settled decisions push the frontier outward and unlock questions they were blocking. Recalculate the frontier and ask the next round.

**If a question depends on one not yet answered this round, it belongs in the next round.**

### You look up facts; the user makes decisions

**Finding facts is your job, never the user's.**

If a frontier question needs a fact from the environment (the file system, tools, versions, existing code), **look it up or send a read-only agent**. Do not ask the user something you can find out.

**Do not let that block you.** An investigation in progress is an unsettled prerequisite, so only questions that depend on it wait. **Ask the rest of the frontier now.**

### Conversation rules

- Treat each decision separately, with a recommendation, a reason and the main cost.
- If the user asks something or does not understand, **pause the question and explain first**. You may suggest options at the end, but not in an option picker, because that covers up the explanation.
- You may explain several terms at once, offer several options and allow multiple choices.
- If the user is completely unfamiliar with the topic, explain from zero and recommend a plan. **Do not hand the technical research back to them.**

### When it ends

**When the frontier is empty:** every branch of the tree was visited and nothing was silently assumed.

**Do not start acting until the user confirms that you agree.**

---

## Mode 2: Pressure test

The subject is an idea, plan, technology choice or business judgement that is **already formed**. The goal is not to kill it. It is to **find the most missing piece of evidence before investing**.

### Five angles

Cover all five in one pass, one or two sentences each. No essays:

| Angle | Ask |
|---|---|
| **Premises** | What must be true for this to work? Which assumption, if it falls, brings everything down? |
| **Counter-examples** | What would make it fail? Has anyone tried the same thing and failed? |
| **Cost** | What does it really cost, in money, time, maintenance, mental load and lost opportunity? |
| **Alternatives** | Would something smaller buy 80% of the value? What happens if nothing is done? |
| **Reversibility** | If it is wrong, can you go back, and at what cost? |

### Force a conclusion

After the five angles you **must** converge on three lines. "For your reference" is not an ending:

```
Most missing evidence: <one sentence, specific enough to go and check>
First step today: <something that takes two minutes>
Confidence: <high / medium / low>, because <one sentence>
```

A pressure test without these three lines did not happen.

### Grading gaps (when a request can be read two ways)

When a request has several readings, sort the gaps into three levels:

| Level | Definition | Action |
|---|---|---|
| **A** | A wrong guess means redoing the work | **Ask** (at most 3) |
| **B** | A wrong guess means a change, but not starting over | State the assumption and continue |
| **C** | A wrong guess does not matter | Decide it yourself, without mentioning it |

**Ask only level A, at most three.** State your other assumptions and carry on. A person's attention is the scarcest resource, so take as little of it as possible.

---

## Mode 3: Questionnaire

The answer is with **a specific person**, such as a domain expert, a client or a colleague on another team. If you guess, the guess gets written down as fact, and that costs more than having no answer.

### First question the mailing, not the topic

Ask yourself or the user the following, because the answers decide what the questionnaire looks like:

1. **Who will fill it in?** Do they speak L1 or L3 language? (`rules/register.md`)
2. **What do you need back?** Be as specific as "once I have it, I can do X".
3. **How will they fill it in?** Alone, or in a meeting with you?
4. **What if they never reply?** This decides whether to include defaults and a deadline.

### Output

A Markdown questionnaire that can be filled in as soon as it is sent:

```markdown
# <Topic>: a few things I need you to confirm

> Background: <two or three sentences in the reader's language>
> I need these answers so that I can: <do what>
> Takes about: <N> minutes

## 1. <Question title>

<The question, in words the reader understands>

- [ ] Option A - <one consequence>
- [ ] Option B - <one consequence>
- [ ] Other: ________

_If you are not sure_: <the default assumption, and what follows from it>

---

## My assumptions (I will go with these if I do not hear back)

| Item | Assumption | Cost if wrong |
|---|---|---|
```

### Boundaries

- **A questionnaire collects answers. It does not obtain approval.** An answer is not agreement to the scope; get approval explicitly and separately.
- Every question says "if you are not sure, here is what I will do", so no reply never means no progress.
- When answers come back, put them in the spec or plan with **who answered and when** (core rule 2).

---

## Never, in any mode

- Do not ask extra questions to look thorough. **Every question must be able to change the output.** If it cannot, delete it.
- Do not dress up a fact you could look up as a question.
- Do not start implementing before the user confirms the agreement.
- In the pressure test, do not put more than three decisions to a person at once.
