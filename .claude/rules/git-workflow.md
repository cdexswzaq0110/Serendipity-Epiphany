# Git Workflow

Only constraints that **hold for every git operation and differ from the model's default behaviour**. Commit message details, pre-PR checks, PR body structure, worktrees and recovery from tangled history are in [`../skills/se-branch-lifecycle/SKILL.md`](../skills/se-branch-lifecycle/SKILL.md), which loads when you commit or open a PR.

Checking refs when several sessions run in parallel, and the list of warnings, are in rule 3 of [`dispatch.md`](dispatch.md). They are not repeated here.

## Iron rule: branch first, then change code

- The **first action** when changing code: if the system prompt shows you are on main or master, run `git checkout -b <type>/<description>`. The git state at the start is already in the system prompt, so you need not run `git branch` or `git status` first. Creating a branch is reversible and has a sensible default, so **do not stop to ask** (rule 4 in `dispatch.md`). Check again only after the session has been running a while, or before other git writes (rule 3).
- If the working tree has uncommitted changes that are not part of this task, **leave them as they are**. Do not commit, stash or revert them, and commit only files you changed. Stop to confirm only when existing work would be overwritten or discarded.
- Do not use `git stash` as a substitute for a workflow. Name branches `<type>/<short-description>`. `hooks/guard_branch.py` checks this (currently in warn mode: it reminds but does not block).

## Backup tag before a critical section

Before `reset --hard`, `push --force`, `branch -D` or `rebase`:

```bash
git tag -a backup/<branch>-<YYYY-MM-DD> -m 'safety snapshot, tip <oid>'
```

To recover: `git reset --hard backup/<branch>-<YYYY-MM-DD>`. **`hooks/guard_critical.py` enforces this.** If HEAD has no matching `backup/*` tag, all four operations are blocked.

## Commit, push and PR are one continuous operation

When the user says "commit", "submit", "PR this", "push it" or indicates that this piece of work is done, by default go **straight through** `git commit`, `git push -u origin <branch>` and `gh pr create`. **Do not insert "should I push?" or "should I open a PR?" in between.**

Clear exceptions: the user asks for only a commit or only a push, a merge into a shared branch, or a destructive operation.

## Commit message

Run `git log --oneline -10` first and match the project's existing style.

## Code and documents stay in sync

Implementing code and updating its documents belong to **the same task and the same PR**. "We'll update the docs later" is not accepted.

One test: **if this change makes a filled-in document inaccurate, update it too.** A template nobody has filled in does not need filling for this reason. If the change overturns a term in `CONTEXT.md`, update it in the same PR. It is shared memory, and stale is more expensive than absent.
