---
id: L0006
date: 2026-09-05
outcome: useful
tags: [external source, coverage, always-on content, method]
anchors:
  - .claude/skills/se-debug/SKILL.md
  - .claude/skills/se-minimal-implementation/SKILL.md
  - .claude/skills/se-scheduling/SKILL.md
  - .claude/ABLATION.md
supersedes:
source: self-observed   # self-observed | user-stated | external
hits: 0
generalizes_to: Merging any external list of best practices into a setup that already has its shape
validated:
---

# Compare an external best-practice list for coverage before deciding what to add

## When this applies

You see a well-written external list. Every item is right, and every item makes you think "this belongs in the setup".

**The source this time:** an article on garyhsieh.com with 10 practical tips for coding agents in 2026. The comparison below covers those 10.

## Lesson

**Compare first, then decide. After the comparison, 6 of the 10 were already covered, most of them more strictly than in the original.**

Every item of a good list holds up when you read it, so adding it feels free. But the cost of this setup was never whether something is written down. It is **the tokens and attention that always-on content costs every turn** and **false triggering caused by overlapping entry points**. Merging the whole list without comparing pays both.

### Result of the comparison

| External item | State here | Where |
|---|---|---|
| Research before writing code | **Gap**, now filled | `se-debug`: a step "add external signals" in the three-strikes rule |
| Model routing | Covered | `se-scheduling`: model by difficulty + Supervisor / Worker / Reviewer levels; also fixes that the Reviewer does not change model with difficulty |
| Hand over instead of long sessions | Covered | `templates/HANDOFF.md` (more fields than the original: locks held, stated assumptions, evidence grades) |
| Parallel sessions | Covered, and the **mechanism was measured and rejected** | `rules/dispatch.md` 3, `se-scheduling` Phase 2; see `.out-of-scope/parallel-dispatch-rule.md` |
| Turn repeated workflows into skills | Covered | `se-skill-authoring` + the promotion table in `se-epiphany` (promoted only at 3 `hits`, a stricter bar than "repeated 2 or 3 times") |
| Use a script when it is enough, not an LLM | **Gap**, now filled | A "step 0" in `se-minimal-change` (now part of `se-minimal-implementation`). The always-on version of the principle is "mechanize first" in `ABLATION.md` |
| Verify against the real surface | Principle covered, **the table was a gap**, now filled | `se-scheduling/references/verification-surfaces.md` |
| Never self-verify | Covered | The isolated axes of `se-two-axis-review` (now `se-spec-review` and `se-quality-review`). The original only asks for a different reviewer; this setup also forbids a third model voting |
| Let an agent write the prompt | **Partial gap**, filled narrowly | `se-scheduling` Phase 1. Only for knowledge of the codebase; unclear intent still goes to `se-discovery` or `se-clarify` |
| Save cognitive load for judgement | Covered | `se-focus` + `rules/register.md` + `dispatch.md` 4 (GIL) |

**All four gaps went into skills, and none became always-on.** By `ABLATION.md`, if you cannot name the mistake the model keeps making, it may not be always-on. These four are reusable methods, not patches for wrong model behaviour.

### Two concrete gains

1. **`.out-of-scope/` really saved a round of argument.** "Parallel sessions" looked like something we should obviously add, but `parallel-dispatch-rule.md` already recorded that the rule was measured, changed nothing, and that the behaviour happens without it. Without that record the same proposal would have been made again.
2. **Covered does not mean equally good. Sometimes it is stricter here.** For never self-verify, handover and turning workflows into skills, the local version has a constraint the original lacks. The comparison must separate "covered" from "the original is more complete". Only the second should change anything.

## Next time

With an external list, go item by item through the **responsibility checklist** in `skills/INDEX.md`. Ask first "do we already have this?", then "which layer does it belong to?":

```
Covered                                → change nothing, record it in the table (this lesson)
The original is more complete          → change the existing one, add nothing new
A real gap + a reusable method         → put it in the existing skill that owns the concern, not a new skill
A real gap + holds every single turn   → only then consider always-on, with failure evidence first
```

**Do not create a new skill for a list.** This one spans four concerns: debugging, dispatch, implementation and review. Wrapped as one skill it would compete with four existing entry points at once, which breaks what rules 1 and 8 of the maintenance contract protect.
