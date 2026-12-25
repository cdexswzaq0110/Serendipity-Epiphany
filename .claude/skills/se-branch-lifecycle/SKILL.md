---
name: se-branch-lifecycle
description: Covers the life of a branch. Opens an isolated branch or worktree at the start, then goes through commit, push, PR or merge and cleans up at the end. Includes commit message conventions, pre-PR checks, PR body structure and recovery strategies for tangled history. Use when starting work that needs isolation, when wrapping up and committing, when opening a PR, or when git history is a mess and needs rescuing.
metadata:
  tier: extended
---

# Branch Lifecycle

The always-on rules (branch first, backup tag before destructive operations, commit, push and PR in one go) are in [`../../rules/git-workflow.md`](../../rules/git-workflow.md). They are not repeated here.

## Start

At the start of a session the system prompt already shows the branch and uncommitted changes, so read that. Check again only after the session has been running for a while:

```bash
git branch --show-current && git status --short
```

If you are on main, **create a branch yourself before changing anything**. Do not stop to ask; it is reversible and has a sensible default. Leave uncommitted changes that are not part of this task as they are, and commit only files you changed. Stop to confirm only when existing work would be overwritten or discarded.

Branch names: `<type>/<short-description>` (`feat`, `fix`, `chore`, `refactor`, `docs`).

### When to use a worktree

When several slices must run **truly at the same time**, give each session its own worktree so they do not fight over one checkout.

```bash
git worktree add ../<repo>-<slice> -b feat/<slice>
```

For a single slice, or sessions that run one after another, you do not need one. An extra directory is one more copy to keep in sync.

When finished: `git worktree remove ../<repo>-<slice>`. **Do not leave orphan worktrees.** They are a kind of resource leak.

## Commit

### Two standing constraints

1. Run `git log --oneline -10` first and match the project's existing style.
2. **Write a body only when needed.** The diff is already the single source of truth for what changed.

### Subject

```
<type>(<scope>): <one imperative sentence, no full stop>
```

- One commit does one thing. If it does two, split it.
- Use the imperative: `add rate limiting`, not `added` or `adds`.
- Keep it under 50 characters. If it does not fit, the commit is too big.

### Body (only when needed)

Write one when the **why** is not obvious, when there is a counter-intuitive trade-off, or when the change would confuse a reader.

```
<Why it changes: the problem or motivation>

<If there is a trade-off: what was chosen and what was given up>

<If it affects others: what callers need to know>
```

**Do not** restate what the diff does. That is the diff's job.

## Checks before a PR

Run all five before opening a PR:

```bash
git log --oneline <base>..HEAD     # 1. Is the commit history clean?
git diff <base>...HEAD --stat      # 2. Is the scope what you expected?
<the project's test command>       # 3. Did the tests really run (not "should pass")?
<the project's lint/type command>  # 4. Static checks
git status --short                 # 5. Is any file missing that should be included?
```

Item 3 applies core rule 4: **a check that was not actually run must not be described as passed.**

## The PR body: four sections

```markdown
## What this PR does
<One to three sentences. Readers should understand it without opening the diff.>

## Why
<The problem or pain this solves. Link the issue or spec.>

## How to verify
<Steps or commands a reviewer can follow, with the expected result.>

## Known limits
<What was not done, what is left for later, where `DEBT:` markers are. If none, write "None".>
```

The fourth section is skipped most often and saves the most back-and-forth. **What a reviewer most wants to know is whether you know what you did not do.**

## Recovering tangled history

**Create a backup tag before touching anything** (`rules/git-workflow.md`).

| Symptom | What to do |
|---|---|
| Wrong commit message, not pushed | `git commit --amend` |
| Wrong commit message, pushed, and only you use the branch | Amend, then `push --force-with-lease` (**not `--force`**) |
| One commit should be two | `git reset HEAD~1`, then `add -p` and commit in parts |
| Several commits need reordering or editing | Backup tag first, then rebase |
| The branch is far behind its base | Prefer `merge base`. Rebase only if nobody depends on the history |
| Same subject with different SHAs across sessions | **Stop.** This is a race condition. Ask a person; do not cherry-pick on your own |
| A branch was deleted by mistake | Find the SHA with `git reflog`, then `git branch <name> <sha>` |

**`--force-with-lease` is always better than `--force`.** The first refuses when someone else has moved the remote; the second overwrites them.

## Finish

When the user says this piece of work is done, go straight through:

```bash
git commit
git push -u origin <branch>
gh pr create
```

**Do not stop to ask "should I push?" or "should I open a PR?".**

Clear exceptions: the user asks for only a commit or only a push, a merge into a shared branch, or a destructive operation.

After the PR is open, use `se-epiphany` to decide whether there is a lesson.

## Done when

- The work was completed on a branch other than main.
- All five checks were **actually run**, and the results reported truthfully.
- The PR body has all four sections, including known limits.
- Worktrees used for this work were removed.
- Every destructive operation had a backup tag first.
