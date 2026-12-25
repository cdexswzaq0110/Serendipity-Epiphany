# Three Rejected Paths to General Capability

- **Proposed**: 2026-09-22
- **Rejected**: 2026-09-22
- **Status**: conditionally rejected

## Concept

The goal was to give this setup four properties from the definition of general intelligence: self-direction and self-control, self-understanding, learning new skills, and handling situations it was never taught. Three paths looked most direct, and all three were rejected in favour of another: **generality comes from transferring what was learned, not from piling up abilities.**

## The three rejected paths and why

### 1. Long autonomous execution without supervision

**Concept**: a resident loop that takes a goal and runs until it is done, with no human confirmation each round. `/autopilot` and `/autoresearch` in oh-my-claudecode have this shape.

**Why not**: it conflicts directly with "a person's decision is a global lock". This setup holds that a decision a person must make **has to** go to a person, one at a time. A loop that never stops either decides for them or blocks at the first decision, and both break that belief.

**What we use instead**: `guard_done.py`. It does only the self-control half: **it does not let work end in a broken state**, and it forces only one more pass. It does not decide what to do for anyone. It only prevents stopping halfway.

### 2. Generating and loading a skill without verification

**Concept**: on a new kind of task, write a skill automatically and put it into `skills/` at once. Dynamic skill generation in Hermes has this shape.

**Why not**: an external classification of self-improving projects rates this path as **half-finished**: an attached knowledge base with no verification loop. A method written from one experience and routed immediately starts to affect unrelated tasks without anyone noticing.

**What we use instead**: `skill-candidates/` + `promote_skill.py`. A candidate is never loaded automatically. To be promoted it must have been really used (`validated`) and have 3 trigger cases from independent sources, which means the need appeared **at least three times** in real work.

### 3. Changing the model itself (fine-tuning, an RL training loop)

**Concept**: train the model on successful trajectories to make the model itself stronger. The RL path in Hermes (Opus as teacher → synthetic trajectories → GRPO → distill into a small model) has this shape.

**Why not**: this is a configuration layer, and it is **structurally impossible here**. It can only change what the model reads, not what the model is. The same external classification also rates it as half-finished: offline, driven by hand, and not "smarter through use".

## Precedent

The path we took (transfer) has local evidence. In the inventory of 2026-09-22, Serendipity had 7 lessons and churn-guard 2, with **0 references between them**. The 9 lessons had 0 `hits` in total and 0 promotions. Every project was learning from zero.

## When to reconsider

- **The first**: if some kind of task keeps failing because it needs confirmation round by round, **even though a person has clearly made every decision in advance**. Then consider an autonomous stretch with an explicit stop condition and a budget limit.
- **The second**: rejected permanently. "Load without verification" is incompatible with this setup's discipline of evidence.
- **The third**: if this setup stops being purely configuration (for example, if it ships a trainable component), assess it again.
