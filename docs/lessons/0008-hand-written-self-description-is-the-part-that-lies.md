---
id: L0008
date: 2026-09-22
outcome: corrected
tags: [self-model, generation, consistency, general capability]
anchors:
  - .claude/tools/capabilities.py
  - docs/DESIGN_RATIONALE.md
supersedes:
source: self-observed
hits: 0
generalizes_to: In any system's description of itself, the hand-written part is the part that drifts from reality
validated:
---

# In a self-description, the hand-written part is the part that lies

## When this applies

You want a system to describe itself: a capability list, "what we support" in a README, a self-model, a health report. Especially when one part can be generated and another "can only be written by hand".

## Lesson

**The design principle of `capabilities.py` was "generated from source, so it cannot lie".** The skill list reads frontmatter, the hooks read settings.json, known gaps read ABLATION.md, and verification reads eval coverage. All of it is generated.

**Only one section is written by hand:** "what this layer structurally cannot do", because those things do not grow out of source code. One item said:

> Run autonomously for a long time without supervision: deliberately not done, see DESIGN_RATIONALE

**DESIGN_RATIONALE did not say that at all.** [confirmed: on 2026-09-22 I read "What we deliberately do not do" in `docs/DESIGN_RATIONALE.md`, and it was not among the nine rows]

The first time the self-model ran, its only error was in its only hand-written section. Not one generated line was wrong.

## Why it happened

When I wrote that item, "we discussed this and decided against it" was confirmed in my head. It had appeared in the conversation, the commit message and the PR description. **But it was not in the document being cited.** I took "I know" for "the document says".

A hand-written description does not drift because its author is careless, but because **the author knows more than the document**. They naturally write a reference that is true in their head and false in the file.

## Next time

1. **Generate whatever can be generated.** Write by hand only what really cannot grow out of source.
2. **If the hand-written part cites another document, check the citation.** "See X" is a claim you can verify: go and find it in X. It is cheap, and it is exactly how this error was found.
3. **When a self-model runs for the first time, read the hand-written part first.** An error in the generated part is obvious (the numbers do not match), while one in the hand-written part looks completely normal.

## Invalid when

- "What this layer structurally cannot do" is also generated from a document: this particular case disappears, but the principle holds.
- The hand-written part gets an automatic citation check (for example, check-router extended to verify "see X"): that replaces point 2.

## Other observations from the same round (not separate lessons)

- Routing to `se-acquire` for a new field: **1/2**. The miss went straight to `lilypond --version`. When the new thing is a tool, `se-preflight` competes for it. I did not tune the description for this case, which I had written myself, because that would be Goodhart. Instead, step 3 of `se-acquire` now calls `se-preflight` explicitly. [confirmed: both transcripts]
- A Bash command without the words `git commit` was blocked by `check-router` (`if: Bash(git commit*)`). Followed up the same day: `for` and `while` loops make `if` misfire. Fixed; see [L0009](0009-a-prefilter-is-not-a-gate.md).

## Not verified yet

Passed SCAN (a concrete wrong citation) and MUTATE (generalized to any self-description) **but not VALIDATE**. It stays in the ledger.

## Why this lesson is wrong (corrected 2026-09-22, replaced by [L0010](0010-a-value-nobody-cross-checked-is-the-one-that-lies.md))

"Not one generated line was wrong" is false. **One generated number had been wrong all along.** `capabilities.py` looked for the global ledger with `[0-9]*.md`, while `lessons.py` writes files named `G0001-*.md`, so it always reported 0 global lessons [confirmed: 0 before the fix, 1 in reality].

Point 3, "an error in the generated part is obvious", is false too. 0 is the wrong number that looks most like a true one. It was caught in churn-guard, where `recall-lessons.sh` said "1 across projects" and `capabilities.py` said "0 global" on the same screen. Two counts, implemented separately, had to stand side by side before the error showed.

What was wrong is the axis. "Hand-written versus generated" does not separate lies from truth. "**Was it checked against an independent source?**" does. The hand-written citation was caught because I checked it against DESIGN_RATIONALE. The generated count was not caught because nobody checked it.

The original text is kept: the wrong classification is itself the content.
