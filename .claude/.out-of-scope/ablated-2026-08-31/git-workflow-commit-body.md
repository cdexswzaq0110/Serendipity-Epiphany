# `git-workflow.md`: "Write a Body When It Helps, Not Always"

- **Added**: 2026-08-14 (with the baseline)
- **Removed**: 2026-08-31
- **Status**: ablated (can be restored)

## Original text

```markdown
## Two standing constraints on commit messages

1. Before writing, run `git log --oneline -10` and match the project's existing style.
2. **Write a body when it helps, not always.** The diff is already the single source of truth for WHAT.
```

The first stays. The second was removed.

## Which problem it solved

The reason recorded in `ABLATION.md` was that **it conflicted with the WHY/WHAT/IMPACT requirement in the global `~/.claude/CLAUDE.md`**. The global file asked for a structured body on every commit, and this rule overrode it with "when it helps". The disposition column said "delete once the global file is in sync".

## Why it was removed

**The thing it conflicted with did not exist.**

The global instruction file was actually named `~/.claude/CLAUDE.md.md`, with the extension twice. Claude Code loads `~/.claude/CLAUDE.md`, so those 666 lines had never entered the context of any session. [confirmed: on 2026-08-31 `ls -la ~/.claude/` showed only `CLAUDE.md.md`, and the CLAUDE.md content injected into that session was only the project's three files]

An always-on rule existed only to override another rule, and that rule had never been in effect. It was pure context cost.

## When to restore it

**The condition is clear**: `~/.claude/CLAUDE.md.md` is renamed to `~/.claude/CLAUDE.md` (or another global instruction file is created) **and** that file requires a commit body.

Read this file first, then decide whether to restore the rule or change the global file.
