# Worked Example: Agora's Evaluation Set (2026-11-30)

Source: <https://github.com/cdexswzaq0110/Agora/tree/main/eval>. This page only summarizes the structure and what was measured. The repository is authoritative for details.

## Tasks

There are 12 tasks, all using only the Python standard library: 4 bug fixes (pagination, RAG chunking, LLM retry, mixed Chinese and English tokenization), 6 features (BM25, LLM classification without a framework, evaluation metrics, TTL cache, CSV export, rate limiting) and 2 projects (knowledge base Q&A, ticket routing).

```text
tasks/<id>/
  task.json     id, size, kind, time_limit_min (stop condition), verify (check command given to the agent)
  request.md    The request: given unchanged to every group, with interfaces spelled out (file names, functions, input and output)
  repo/         The environment: starting code, copied to a system temp folder at run time and committed once with git init
  solution/     The reference solution: proves the task can be solved
  hidden/       The grader: test_hidden_<id>.py, invisible to the agent
```

## Groups

| Group | Method | Purpose |
|---|---|---|
| `claude` | `claude -p` directly (may edit and run pytest) | Baseline |
| `fast` | Agora small-change mode | Under test |
| `deliver` | Agora full workflow (fully automatic) | Under test |
| `oracle` | Applies the reference solution | Grader's upper bound, must be 100% |
| `nop` | Changes nothing | Grader's lower bound, must be 0% |

## What was measured

- **The self-check caught a mistake in a task.** One expected value was calculated wrongly (refusal accuracy written as 0.5 when it is 4/6). The reference solution failed the hidden test at once. This only works because the grader is measured first.
- **"Claimed done but failed" really happens.** In demo mode on the BM25 task, both groups ran only the visible tests, which passed from the start, and claimed completion. Every hidden test failed.
- **Real trial run (n = 1 task).** Both groups passed the pagination task. Claude Code alone took 18 seconds and 1 call. Agora small-change mode took 100 seconds, 2 calls and about 2.6 times the input tokens. Nothing can be concluded from n = 1. It shows only that the process runs on a real model and can be measured.
- **The environment can waste a whole round.** All 6 runs of the first trial returned agent_error. The CLI login had expired, and child processes started from inside an agent session had inherited the host's environment variables (see L0018 and `se-preflight`). The runner now checks the login before starting and clears host variables when launching child processes.
