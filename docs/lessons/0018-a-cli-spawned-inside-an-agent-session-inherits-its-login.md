---
id: L0018
date: 2026-11-30
outcome: useful
tags: [environment, child process, login, preflight]
anchors:
  - skills/extended/se-preflight/SKILL.md
supersedes:
source: self-observed
hits: 0
generalizes_to: Starting another CLI, server or evaluation runner from inside any agent session (Claude Code, Codex, an IDE extension)
validated:
---

# A CLI started inside an agent session inherits the host's environment and login

## When this applies

In a conversation in the Claude Code desktop app, a script starts `claude -p` for an evaluation and also starts a server that calls `claude` again.

## Lesson

All 6 runs of the first round failed with `Failed to authenticate: OAuth session expired` [confirmed: evaluation results and the output of `claude auth status`]. Two causes were stacked:

1. The child process inherited the environment variables the app had given this session (`ANTHROPIC_BASE_URL` and a series of `CLAUDE_CODE_*`), so the CLI used the host's way of logging in.
2. The CLI's own login had expired too. The user logged in again in the app's **built-in terminal** and the screen reported success, but the token in the credentials file was empty. Only logging in from an ordinary PowerShell saved it [confirmed: modification time and structure of the credentials file].

Another tool hands the work to a different vendor's model when it is not logged in. That vendor's quota happened to be used up, and the quota guard blocked it. On the surface it was a quota problem, and the root cause was the login.

What to do: both probe and run in **an environment with the host's variables removed** (keeping only what an ordinary terminal would have). Before a long task, run `auth status` once and do not start without a login, instead of finding out after a whole round.

## Invalid when

The host deliberately offers its login to child processes (such as host auth that an SDK explicitly supports) and that is the account you want. Then do not remove the variables.
