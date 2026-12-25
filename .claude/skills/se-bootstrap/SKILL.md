---
name: se-bootstrap
description: Brings this harness into a new project. Sets up version control, copies the configuration, asks the questions for each phase, produces that project's own CLAUDE.md and CONTEXT.md, then runs a scripted check that nothing was missed. Use when enabling this setup in a new project, when .claude/ was just copied and the next step is unclear, or when the user asks "how do I start a new project" or says "bootstrap this".
metadata:
  tier: extended
---

# Bootstrap

**This skill does one thing: it takes a new project from "a lot of files were copied" to "the configuration really works".**

The full explanation is in [`templates/_meta/new_project_bootstrap.md`](../../../templates/_meta/new_project_bootstrap.md). This is the executable order.

## Phase 0: Version control first (the irreversible one)

```bash
cd <new project>
git init -b main
printf '.claude/settings.local.json\n' > .gitignore
git add -A && git commit -m "chore: bootstrap"
```

**Finish this before copying any file.** On 2026-09-02, the first time this setup was brought into a real project, there was no `git init` yet. A tool destroyed a file, and it had to be rewritten from scratch (`docs/lessons/0004`).

⚠ **Check the parent directories.** If the new project sits inside a directory that is already a git repo (for example, when the home directory is under version control), `git status` responds, but that is the **parent's** version control. The check script in Phase 5 catches this.

## Phase 1: Four basic questions

```
1. What is the project called?
2. In one sentence, what problem does it solve?
3. What are the main language and framework?
4. Is this a prototype to test an idea, or is it heading for production?
```

Question 4 decides the depth of everything after it. **If unsure, choose prototype.** Holding a prototype to production standards is the most common waste.

## Phase 2: Seven clarifying questions

Core problem, core features (3-5), technical constraints, user experience, scale, time and resources, success criteria.

**For questions nobody can answer, use the decision tree mode of `se-clarify`. Do not fill in a guess.**

## Phase 3: Preflight

Run `se-preflight`: which CLIs, MCP servers and API keys this machine has, and how much the platform can run in parallel. **Finish it before writing the first line of code.**

## Phase 4: Produce three files

1. **The project's `CLAUDE.md`,** containing only what **cannot be found in the environment**. Do not copy scripts that `package.json` already lists.
2. **`CONTEXT.md`,** from `templates/CONTEXT.md`. Start with only three to five terms. At this point you are guessing more than you know.
3. **`docs/lessons/INDEX.md`,** an empty index waiting for the first lesson.

## Phase 5: Scripted acceptance

**Do not check by eye:**

```bash
bash templates/_meta/bootstrap_check.sh <path to the new project>
```

It runs eight checks and exits 1 if any fails. **Checkboxes depend on someone remembering; a script does not forget.** This list was once seven checkboxes, and the first real use missed the most important one, version control.

Two items the script cannot judge, so a person must confirm them:

- The project's `CLAUDE.md` contains only what the environment cannot tell you.
- Templates the new project does not need have been deleted.

## Two ways to install: choose one

| Method | What you get | Suits |
|---|---|---|
| **Copy `.claude/`** | Everything: always-on rules, skills, agents, hooks | Projects that want the full discipline |
| **Install as a plugin** (`claude --plugin-dir <repo>`) | Skills, agents and hooks, **without the always-on rules** | Projects that want the capabilities but not the standing constraints |

**A plugin cannot carry `rules/`,** because rules belong to the project. If you want the always-on discipline, copy the files.

## Done when

- `bootstrap_check.sh` passes all eight checks.
- The actual-commands table in the project's `CLAUDE.md` lists only what the environment cannot tell you.
- `CONTEXT.md` has three to five terms that will really be used.
- An ablation was run after the first round (see `.claude/ABLATION.md`). Some inherited rules compensate for a model weakness that no longer exists.
