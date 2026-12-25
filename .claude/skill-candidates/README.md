# Candidate Skills

**Claude Code does not load anything here automatically.** It is kept outside `skills/` on purpose.

## Why this layer exists

When `se-acquire` handles a task that **no skill covers**, it writes down the method as a candidate skill. That is the first step in learning a new skill, but only the first.

A method written from a single experience has not been verified. If it went straight into `skills/`, it would start to affect routing without anyone noticing: if its description looks similar enough, the model loads it for unrelated tasks.

That is exactly "generate skills automatically without a verification loop", which one external classification of self-improving projects rates as **half-finished**.

## How to promote it to a real skill

```bash
python .claude/tools/promote_skill.py --list              # status of every candidate
python .claude/tools/promote_skill.py <name> --dry-run    # check only
python .claude/tools/promote_skill.py <name>              # check and promote
```

Four gates, matching the four GEP gates in `se-epiphany`:

| Gate | Requires |
|---|---|
| SCAN | `SKILL.md` exists, `name` matches the directory, and `description` states when to trigger |
| VALIDATE | `validated` in the frontmatter has a value: the method was **really used and worked**, and you can say on which occasion |
| MUTATE | At least **3 positive cases from independent sources** in `evals/trigger-cases.md`. Cases written from the description do not count |
| SOLIDIFY | The name does not collide with an existing skill |

Only when all four pass is it moved into the skills and added to `INDEX.md`. `check_router.py` verifies it once more at `git commit`.

## Format of a candidate

```text
skill-candidates/<name>/
├── SKILL.md                 # same format as a real skill, plus validated in the frontmatter
└── evals/trigger-cases.md   # | # | What the user said | Source |
```

How to write `validated`: `2026-09-22 used this method in <project> to finish <what>, with <verifiable output> as the result`.
If you cannot write it, the method has not really been used yet.
