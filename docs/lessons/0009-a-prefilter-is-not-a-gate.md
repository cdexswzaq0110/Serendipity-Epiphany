---
id: L0009
date: 2026-09-22
outcome: useful
tags: [hooks, gate, prefilter, judging]
anchors:
  - .claude/hooks/check_router.py
  - .claude/hooks/guard_critical.py
  - .claude/settings.json
supersedes:
source: self-observed
hits: 0
generalizes_to: Any gate where an upstream filter decides whether to run and a downstream script decides the verdict, such as a hook's if, a CI path filter or webhook event selection
validated:
---

# A prefilter is not a gate

## When this applies

You write a gate, and the platform offers a field that filters when it runs: `if` in a Claude Code hook, `paths:` in CI, event types for a webhook. It is natural to put the condition in that field and let the script only do the check.

## Lesson

**Three commit gates (`check-router`, `check-memory`, `guard-branch`) did not read the command at all.** Whether they ran depended entirely on `if: "Bash(git commit*)"`. The result: a Bash command without `git` in it was blocked.

A live probe, with the router deliberately inconsistent, sent 8 shapes of commands that clearly had nothing to do with a commit: [confirmed: 2026-09-22, that session]

| Shape | Blocked? |
|---|---|
| `for` loop, `while` loop | **Blocked** |
| Plain command, `;` or `&&` chains, heredoc, `$(...)`, `if`, `git status` | Allowed |

`if` still fires on shapes it cannot take apart. **The exact cause is inside the harness and cannot be seen** [unknown: checked the hook settings and probed 8 shapes; next would be the Claude Code documentation or source for parsing `if`]. The fix does not depend on the cause.

**The hole in the other direction was worse.** `guard-critical` had long read the command itself (its comment even said "does not depend entirely on if"), but the only command positions it knew were the beginning and after `&&`, `;` or `|`. So without a backup tag it **let all of these through** [confirmed: the same new self-test against the old version, 51 / 13]:

- `for b in x; do git branch -D $b; done`
- `git -C repo reset --hard HEAD`
- `git rebase main` after a newline

And this is the critical section gate.

**Closing that hole opened another in the opposite direction.** After `do` and newlines were added as command positions, the first thing the new version blocked was my own commit describing the fix. The commit message in the heredoc contained `; do git branch -D`, which was taken for a destructive command [confirmed: that session; the version before the fix would not have blocked it]. A heredoc body is data, not a command, and must be removed before matching. The rules were therefore moved into `hooks/_command.sh`, shared by four gates (now `hooks/hooklib.py`).

## Why it happened

The filter field uses the same syntax as permission rules, so it looks like a decision. Its job is **to save cost**, so that not every Bash call spawns a shell. A cost-saving component is built to run too often rather than too rarely, so its errors go towards **firing too much**.

Putting the decision on it inherits that direction of error. A decision you write yourself misses **the shapes you did not think of**: inside loops, with global options, after a newline. Both holes have one root: nobody treated "what can a command look like?" as an input space that needs testing.

## Next time

1. **Use the filter field only as a prefilter.** Always decide again in the script, from `tool_input`.
2. **Command positions must include control structures:** the beginning, after `&&`, `;`, `|`, newline, `(`, and `do`, `then` or `else`. Global options may follow `git` too (`-C <dir>`, `-c k=v`).
3. **The self-test needs different shapes in the same bad state.** With an inconsistent state, anything that is not a commit must pass, and a commit inside a loop must still be blocked. Testing only `git commit -m x` shows neither hole.
4. **Run a new self-test against the old version first and see it turn red.** Here the old version gave 51 / 13. Without that step you cannot prove that the cases catch anything.
5. **After widening a match, rerun it on the most common real input.** The most common Bash call in this repo writes a commit message through a heredoc, and those messages often describe git operations. The self-test contained only short artificial commands and could not catch this regression. A real commit did.

## Invalid when

- `if` in Claude Code matches each segment of a compound command exactly and documents its direction of error: point 1 still holds (a prefilter is a prefilter), but the fact that loops misfire no longer does.
- Hooks read a structured shell AST instead of matching a regex on a JSON string: that replaces point 2.

## Known remainder

A description **inside quotes** such as `-m "...; git reset --hard ..."` is still wrongly blocked by `guard-critical` (as it was before). It was left alone: a false block costs one extra backup tag, and a miss costs something you cannot recover. This gate errs towards blocking on purpose.
