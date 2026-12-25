---
name: se-context-language
description: Builds and maintains a project's shared language (CONTEXT.md), a reference of domain terms, relationships and resolved ambiguities, so people and agents use the same names. Use when an agent keeps using the wrong noun, when one concept has three names in different files, when a newcomer or a fresh context takes a long time to understand the talk, or when the user asks "what do we call this?".
metadata:
  tier: extended
---

# Context Language

**`CONTEXT.md` is this project's shared memory.** Every session, every agent and every person reads the same definitions.

## Why it is worth it

An agent dropped into a project has to guess the jargon as it goes, so it uses 20 words for something one word would cover:

- **Before:** "There is a problem when a lesson inside a section of a course is made 'real' (that is, given a place in the file system)."
- **After:** "There is a problem with the materialization cascade."

The saving is more than tokens:

- Variables, functions and files get **consistent names** from the same set of terms.
- The codebase is therefore **easier to navigate**, for people and agents alike.
- The agent **spends fewer tokens thinking**, because it has a tighter language to think in.
- Requirements and code use the same nouns, so **translating between L1 and L3 costs as little as possible** (`rules/register.md`).

## Format

`CONTEXT.md` sits in the project root. It has four short sections.

```markdown
# <Project> Shared Language

## Language

**<Term>**:
<A one-sentence definition in domain language, not implementation detail.>
_Avoid_: <old names this term replaces>

## Relationships

- An **A** holds many **B**
- A **B** carries only one **C** at a time
- **D** is a kind of **B** (with condition X added)

## Flagged ambiguities

- "<term>" used to mean both <meaning 1> and <meaning 2>. Resolved: <the ruling>

## Out of scope

- <terms deliberately left undefined, and why>
```

## How it grows

**Do not write it all at once.** In a first draft of 30 terms, 25 are guesses.

It grows at three moments:

| When | Action |
|---|---|
| **Names collide** | One thing has two names. Decide on the spot, put the winner in Language and the loser in _Avoid_ |
| **An explanation takes more than two sentences** | If a concept needs three sentences every time, it deserves a name |
| **An ambiguity surfaces** | One word means different things in two places. Split it into two terms and record what happened in Flagged ambiguities |

Add one to three terms at a time. **If you cannot write a definition, the concept itself is not clear yet.** That is a design problem, not a documentation problem.

## Choosing terms

1. **Use the words the domain already uses.** Call it what the business calls it. Do not invent an engineering term and then teach it to them.
2. **One concept, one term.** Synonyms are not richness. They are three people each understanding half.
3. **Prefer terms that will name code.** A glossary pays off in `class MaterializationCascade`.
4. **Borrow an existing concept** (a known technical term or metaphor) before inventing a word. A model has no prior for an invented word, so you pay definition tokens for something another word gives you free.
5. **Do not define general engineering words.** `cache`, `queue` and `retry` do not need your project to define them.

## Maintenance

- **If a change makes a term inaccurate, update it in the same PR.** Stale shared memory is more expensive than none, because every reader's assumptions go wrong together.
- When a term is retired, move it to the _Avoid_ line instead of deleting it. Old commits, issues and conversations still use it.
- Scan the file during each `se-epiphany` review. Is any term unused? Is any new jargon missing?

## Boundaries

- This skill only **builds and maintains** the glossary.
- Reading `CONTEXT.md` to learn the terms does not need this skill. One line in a prompt is enough.
- The glossary holds no requirements, architecture decisions or to-dos. Those live in specs, ADRs and the issue tracker.
- It is not a list of abbreviations. `k8s` = `Kubernetes` is not worth a row.

## Done when

- `CONTEXT.md` exists in the project root, and the project's `CLAUDE.md` points to it.
- Every term has a one-sentence definition, with replaced names under _Avoid_.
- Every ambiguity that caused a misunderstanding has a ruling in Flagged ambiguities.
- New or decided terms reached the code that uses them in the same PR.
