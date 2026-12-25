---
name: se-preflight
description: Runs a preflight check before relying on any external capability. Keeps each capability as an ordered list of preferred and fallback backends, probes them by really using them instead of only checking that a command exists, and reports which path is in use and how to fix what is broken. Use before depending on an external CLI, MCP server, browser, API or any quota-limited resource, when a tool suddenly stops working, or the first time this workflow runs on a new machine.
metadata:
  tier: extended
---

# Preflight

External capabilities get replaced, blocked and expired. This skill turns "switch to another way in" into reordering a list, instead of rewriting a workflow.

## Core design

**Every capability is an ordered list of backends.**

```
Capability: cross-model review
  Preferred ▸ codex CLI
  Fallback  ▸ the platform's own subagent
  Fallback  ▸ degraded (same model, different context, marked [degraded])
```

Switching backends means changing the order. Callers do not need to know what changed, but they **must be told which path is in use now**.

## Three hard rules

### 1. Probing means really running it, not checking that the command exists

`which codex` returning 0 does not mean `codex` works. It may be logged out, out of quota, too old, or in the wrong environment (logged in on Windows while you are in WSL).

**A probe is one minimal real operation,** such as `codex login status`, `gh auth status` or one `list_tools` call to an MCP server.

### 2. Check everything up front, not as you go

In the framing phase (`se-scheduling` Phase 0), check every capability this round will use. **Finding a missing tool halfway through means redoing the round.**

### 3. Announce a fallback; never switch silently

If the preferred backend fails, use the next one and **say which one and why**.

The most expensive part of a silent fallback is not performance. **You think you have a guarantee that you do not have.** For example, you believe two reviewers are different models when both fell back to the same one.

## Report format

```
Capability            Status  Using now            Note
──────────────────────────────────────────────────────────────
Git                   ✓       git 2.43             -
GitHub                ✓       gh (authenticated)   -
Cross-model review    ⚠       platform subagent    codex not logged in → `codex login`
Browser verification  ✓       built-in browser     -
Web search            ✗       none                 Needs setup; related conclusions marked "unverified"
MCP: <name>           ✓       stdio                -
Parallelism           ✓       limit <N>            -
```

Three states: `✓` available, `⚠` available in degraded form (say what it fell back to and how to fix it), `✗` unavailable (say which conclusions this limits).

## Safe defaults

| Principle | In practice |
|---|---|
| **Do not change the system by default** | Checking and reporting is the default. Installing, writing configuration or changing PATH needs **explicit permission** |
| **Preview first** | If there is a dry run, run it, list what would happen, then ask |
| **Credentials stay on this machine** | Tokens and cookies live locally, readable only by their owner. Do not upload them, write them into the repo or log them |
| **Credentials do not go through chat** | If the user pastes a key into the conversation, tell them to use an environment variable or a local config file. Do not save it to a file and commit it |
| **There is a way to uninstall** | Whatever was installed can be fully removed, including state written outside the repo |

**The user enters API keys and passwords.** Do not fill them in, create accounts or pass verification for them.

## Caching probe results

Do not probe twice in one round. Record the results in the capability table from the framing phase and read them from there.

**Do not** cache across rounds. The environment changes, and what worked last time may not work now. If you really need a cache, write a local file with a timestamp and check its age when reading it.

> This also saves tokens. Rereading a tool's documentation at every start is waste. If you know the shape of a command, call it. Read the full docs only when the interface is unknown, the call failed or the tool was just installed or updated.

## Common capabilities and how to probe them

| Capability | Probe | Common failure |
|---|---|---|
| Git | `git --version` + `git rev-parse --show-toplevel` | Not inside a repo |
| GitHub | `gh auth status` | Not authenticated, token expired |
| Another AI CLI | `<cli> login status`, or a minimal `-p` call | Logged out, quota, wrong environment (Windows or WSL) |
| MCP server | List its tools once | Not running, wrong path in config |
| Browser control | Open a blank tab | Not supported by the platform |
| Containers | `docker info` | The daemon is not running |
| Language runtime | `<runtime> --version` | Too old, version conflicts, PATH order |

**Watch for separate environments.** Windows and WSL are two of them. Logging in on one does not log you in on the other. Probe in the environment **where the work will actually run**.

**Nested execution is another environment.** When you start a CLI or server from inside an agent session such as Claude Code, the child process inherits the host's environment variables (`CLAUDE_CODE_*`, `ANTHROPIC_BASE_URL` and so on). The CLI then uses the host's login and fails. Clear those variables for both the probe and the real run. If you logged in from a terminal built into some app, run `auth status` again from the environment that will do the work, to confirm the login was saved (L0018).

## Done when

- Every capability this round will use was probed with a real operation, not just by checking that a command exists.
- The report shows which backend each capability is using now.
- Every fallback was announced, and every unavailable item says which conclusions it limits.
- Nothing was installed, configured or changed on the system without explicit permission.
