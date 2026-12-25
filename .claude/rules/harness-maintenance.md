---
paths:
  - ".claude/**"
  - "skills/**"
  - "scripts/**"
  - "docs/lessons/**"
  - "docs/eval/**"
  - ".claude-plugin/**"
  - "templates/**"
  - "AGENTS.md"
---

# Component Responsibilities and Maintenance Rules

> **Loads only when you change this setup itself** (when files under `.claude/`, `docs/lessons/`, `docs/eval/` and similar are read).
> It takes no context during ordinary coding. The end-to-end benchmark of 2026-09-24 found that every project using this setup was carrying it on every turn, at about 1.4k tokens.

## Component responsibilities

- Root `CLAUDE.md`: the **always-on** entry point. Only what this is, how to start, the default rhythm and routing links. Link to details; do not paraphrase them.
- `rules/`: **always-on** rules. Conditional details move to `references/` in the matching skill. For the ablation record see [ABLATION.md](../ABLATION.md).
- `skills/`: a **library of Coroutines** loaded on demand; routing in [`skills/INDEX.md`](../skills/INDEX.md). This is a synced copy. The only source is `skills/` in the repo root (nine core skills + `extended/`). Build it with `scripts/sync_skills.py`, then run `install --layout flat`. **Anything edited directly in `.claude/skills/` disappears at the next sync.**
- `ROLE_MODEL.md`: ten SDLC roles, four levels of abstraction and three translation gates. Roles decide "who owns correctness at which level", independently of execution units.
- `agents/`: **Thread and Process templates**, used only when you need a separate context, a permission boundary, parallelism or a second opinion. For dispatch rules see [EXECUTION_MODEL.md](../EXECUTION_MODEL.md).
- `templates/`: templates for documents and deliverables. **Take what you need; you are not forced to fill them in.**
- `../docs/lessons/`: the lesson ledger, the setup's long-term memory, maintained by `se-epiphany`.
- `tools/`: **tools for self-understanding and learning:** `capabilities.py` (a self-model of capabilities, generated from source), `lessons.py` (the cross-project ledger), `promote_skill.py` (the promotion gate for candidate skills), `checkpoint.py` (resuming from checkpoints; the journal is in `.git/serendipity/` and not version-controlled) and `mine.py` (finds repetition in transcripts, the first step of the learning loop).
- `skill-candidates/`: candidate skills acquired through `se-acquire`. They **do not load automatically**, and move into `skills/` only after passing the promotion gate.
- `hooks/`: **deterministic gates** using only the Python 3.11 standard library. Rules whose condition can be programmed go here, and they run whether or not the model cooperates. See "Mechanize first" in [ABLATION.md](../ABLATION.md) for the list.
- `.out-of-scope/`: mechanisms that were considered and rejected, with reasons. Read the matching file before proposing one again.
- `../.claude-plugin/plugin.json`: the **distribution surface**. `claude --plugin-dir <repo>` installs it with skills, agents and hooks. **It cannot carry `rules/`,** because the always-on part belongs to the project.
- `../AGENTS.md`: a pointer for agents other than Claude Code. It holds only pointers and three constraints that hold across tools, with no repeated content.

## Maintenance rules (invariants to re-establish whenever this setup changes)

1. **The router does not lie.** When you add, rename or delete a skill, or change its purpose, update `skills/INDEX.md` at the same time. An index that omits a new skill or points to a deleted one is a defect, not an oversight. **`hooks/check_router.py` enforces this before `git commit`** in three directions: a directory missing from the index, an index entry for a deleted skill, and an always-on file pointing to a skill that does not exist.
2. **Frontmatter matches reality.** A skill's `description` may not cite a retired template or file name.
3. **Large skills are layered.** When SKILL.md passes about 200 lines, split it into `references/` (progressive disclosure) instead of loading it whole.
4. **Sources are traceable.** When adding a third-party or community skill, record its source, licence and update method in `skills/INDEX.md`.
5. **Rejections are recorded.** When retiring or rejecting a mechanism, leave a file in `.out-of-scope/` (concept, reason, precedent). Read it before proposing it again.
6. **The always-on part needs evidence.** Adding any always-on content (root `CLAUDE.md`, `.claude/CLAUDE.md`, or a `rules/*.md` without `paths:`) requires a new row in the table of [ABLATION.md](../ABLATION.md) with its failure evidence. Without evidence it should not be always-on; write it as a skill that loads on demand.
7. **Do not mix up invocation.** Every skill is either user-invoked (`disable-model-invocation: true`, with a description written for people) or model-invocable (its description keeps trigger wording for the model). A user-invoked skill may call model-invocable ones but **not another user-invoked skill**.
8. **Changing a skill means running trigger tests.** After changing a description, run the cases in [`../docs/eval/trigger-cases.md`](../../docs/eval/trigger-cases.md). Confirm that it loads when it should and not when it should not, and record the hit rate in that file's run log. For the criteria and how to write cases, see sections 8 and 9 of `skills/se-skill-authoring/SKILL.md`.
