---
id: L0016
date: 2026-11-18
outcome: useful
tags: [git, branch, baseline, integration]
anchors:
  - .claude/rules/git-workflow.md
  - docs/design/2026-11-18-v2.1-integration/01-plan.md
supersedes:
source: self-observed
hits: 0
generalizes_to: Starting a long piece of work in any repo that others also push to, because the default branch of a local clone shows only the time of the last pull, not the present
validated:
---

# Branch from the remote's default branch, not from the local copy

## When this applies

You are about to make a large change in a repo. There is already a local clone, `git status` is clean and `main` looks normal, so you branch straight from it.

## Lesson

2.0.0 (`feat/skills-bundle`) was branched from `main` in a local clone that had stopped at PR #5 (`9db0475`). On GitHub, `main` had been merged up to PR #15, 26 commits later: memory admission, resuming from checkpoints, discard protection, the end-to-end benchmark, and the removal of a rule the benchmark had shown to be harmful [confirmed: `git log 9db0475..origin/main`].

**The design discussion, GPT's proposal and the red team for 2.0.0 all rested on that old baseline**, so:

- two skills had already changed on main, and 2.0.0 rewrote them from the old version;
- the always-on content of 2.0.0 brought the harmful rule back;
- the PR could not be merged when it was pushed, and another round of integration was needed (2.1.0).

A clean `git status` proves nothing about this. It compares only the working tree with the local HEAD, and does not say how far the remote has moved.

## Why it happened

The check at the start looked only at local state (branch and working tree). No step asked whether the baseline was current. A clone that is rarely used can fall weeks behind without any warning.

## Next time

1. The first step of a long piece of work: `git fetch origin`, then `git switch -c <branch> origin/<default branch>`. **Do not branch from the local default branch.**
2. Before designing for or researching a repo, compare `git rev-parse origin/<default branch>` with the local version. If it is behind, pull before reading.
3. Fetch again before pushing and look at `git log HEAD..origin/<default branch>`. If there are new commits, integrate them before opening the PR.

## Invalid when

- Only you push to the repo, and only from this machine. Then the local copy is current and this can be skipped.
- The default branch is not called `main` (for Serendipity-Epiphany-Codex it was `feature/agent-execution`). Find the real one with `git remote show origin`.
