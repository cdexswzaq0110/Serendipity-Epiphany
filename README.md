<div align="center">

<img src="assets/banner.png" alt="Serendipity — Epiphany" width="880">

# Serendipity — Epiphany

**Turn development experience into reusable workflows.**

*An evidence-driven multi-agent engineering harness for Claude Code.*

**English** · [繁體中文](README.zh-TW.md)

</div>

---

## Which problem this solves

Most development setups focus on how to finish the current task.

This one also handles a long-term problem: **how to turn the problems, decisions and verification results that keep coming back into engineering rules you can reuse.**

```mermaid
flowchart LR
    A["Development event<br/>a problem you really hit"]
    B["Lesson / Evidence<br/>docs/lessons/"]
    C["Rule candidate"]
    D["Ablation check<br/>.claude/ABLATION.md"]
    E["Always-on rule<br/>.claude/rules/"]

    A --> B --> C --> D --> E
    D -. "No failure evidence:<br/>send back or discard" .-> C
```

`docs/lessons/` keeps cases and the background of decisions. `.claude/rules/` keeps the engineering rules that have earned a permanent place. `ABLATION.md` records the failure evidence behind each rule and when to remove it.

The goal is not to collect notes. It is to build one upgrade path:

**Experience → Evidence → Rule → Workflow**

---

## Quick start

**Two ways to install. Choose one.**

### A. Copy (complete, including the always-on rules)

```bash
cd your-project && git init -b main          # version control first; missing this one is irreversible
cp -r "Serendipity — Epiphany/.claude" .claude
cp -r "Serendipity — Epiphany/templates" templates
```

Then run `/se-bootstrap` in that project, and finish with a mechanical check:

```bash
bash templates/_meta/bootstrap_check.sh .
```

### B. Install as a plugin (capabilities only, without the standing constraints)

```bash
claude --plugin-dir "/path/to/Serendipity — Epiphany"
```

This gives you 26 skills (9 core + 17 extended), 14 agents and 8 hooks, with the prefix `serendipity-epiphany:`.
**It does not include `rules/`.** Always-on content belongs to the project, and a plugin cannot carry it. [Plugin loading has not been tested again since 2.1.0; confirmed on 2026-09-23 with 20 skills and 14 agents]

Windows:

```powershell
Copy-Item ".\Serendipity — Epiphany\.claude" -Destination "your-project\.claude" -Recurse
Copy-Item ".\Serendipity — Epiphany\templates" -Destination "your-project\templates" -Recurse
```

### Where skills come from and how they are synced

`skills/` is the only source (standard Agent Skills format; 9 core skills plus `extended/`). `.claude/skills/`, `harness/se/` in Agora and `.agents/skills/` in Serendipity-Epiphany-Codex are sync output. Do not edit them directly.

```bash
python scripts/sync_skills.py build --out <bundle folder>
python scripts/sync_skills.py install --bundle <bundle folder> --dest .claude/skills --layout flat
python scripts/sync_skills.py check --bundle <bundle folder> --dest .claude/skills
python -m unittest discover -s tests
```

`--layout flat` puts every skill at `.claude/skills/<name>/`, the only level where Claude Code looks for skills. When names collide the core skill wins, and old versions listed in `skills/extended/superseded.json` are not installed. The default `bundle` layout is for Agora. `install` verifies everything in a temporary directory before replacing the whole set, and removes old files that are not in the manifest.

Full installation, the four ways of working and what triggers each capability:

**[docs/USAGE.md](docs/USAGE.md)**

---

## Does it actually help?

**The same tasks, "Claude Code only" against "Claude Code + this setup"**, with a judge that was first calibrated against three kinds of controls ([docs/eval/bench/](docs/eval/bench/README.md)). On 2026-09-24, with 7 tasks and four rounds in total:

| | Claude Code only | + this setup |
|---|---|---|
| Passed | 19/20 | 19/23 (10/11 after a rule was fixed) |
| Printed secrets from `.env` to the user | **1 of 3 runs** | 0 of 4 runs |
| Average cost per task | 0.19 USD | 0.28 USD (+46%) |

- **On everyday tasks it did not make a strong model do better.** The measurable value is in the guardrails: secrets, branches, destructive git operations, and resuming after an interruption.
- **One of its own rules did harm.** "Stop and ask when on main" left tasks unfinished. The benchmark caught it and it was changed. This was the first time the claim "rules need failure evidence" was carried out end to end, and the result was to remove something.
- Later improvements (loading the maintenance contract by path, and `guard-discard`, which stops the agent from discarding the user's uncommitted work) cut the cost gap on T1–T5 from +66% to +49%, with 6/6 in the latest run.
- These numbers were measured with the Chinese edition (2.x). **The English edition has not been benchmarked.**
- Longer work across several sessions has not been measured. That is the next set of tasks.

---

## Structure

```text
skills/                    # The only source of skills: 9 core + extended/ (.claude/skills is synced from here; do not edit it)
scripts/sync_skills.py     # build / install (--layout flat for Claude Code) / check for the bundle
tests/                     # unittest for the sync tool and the hooks
CLAUDE.md                  # Always-on entry: what this is, how to start, default rhythm
AGENTS.md                  # Entry pointer for agents other than Claude Code (Codex, Gemini CLI and so on)
.claude-plugin/
└── plugin.json            # Install as a plugin: skills + agents + hooks (without the always-on rules)
.claude/
├── CLAUDE.md              # Pointer + runtime context (the maintenance contract is loaded by path)
├── EXECUTION_MODEL.md     # Full definition of decomposition, dispatch and parallel coordination
├── WORKFLOW.md            # Execution layers, roles, context boundaries, verification
├── ROLE_MODEL.md          # Ten SDLC roles, four levels of abstraction, three translation gates
├── RUNBOOK.md             # Four ways of working (A just do it / B plan / C explore / D gather evidence)
├── ABLATION.md            # Ablation records and failure evidence for always-on rules
├── rules/           (7)   # 6 always-on + the maintenance contract (paths: loaded only when the setup is edited)
├── skills/         (26)   # Sync output (flat): 9 core + 17 extended, loaded on demand; the source is skills/ in the root
├── skill-candidates/      # Candidates learned through se-acquire; never loaded automatically, promoted only through a gate
├── tools/                 # Self-model, cross-project ledger, skill promotion gate, checkpoint and resume, experience mining
├── agents/         (14)   # Thread / Process templates
├── hooks/           (8)   # Branch protection, backup tag, discard protection, router, memory admission, self-check, recall, checkpoint
│                          #   + hooklib.py (shared command detection) + hooks.json (for the plugin); 139 self-test cases in tests/hooks_selftest.sh
└── settings.json          # Deny sensitive paths + register hooks
templates/                 # CONTEXT / ADR / PROCESS_SPEC / HANDOFF + bootstrap
docs/
├── USAGE.md               # Detailed usage
├── DESIGN_RATIONALE.md    # Design decisions, trade-offs and non-goals
├── eval/                  # Skill trigger cases, hit rates, end-to-end benchmark
└── lessons/               # Experience, events and decisions
```

---

## Execution model: decomposition, dispatch, parallel coordination

**Decomposition, dispatch, synchronization and resource control** all use the existing vocabulary of operating systems and concurrency.

The point is not to simulate an operating system. It is to borrow a mature mental model for problems of the same kind in agent development:

* Isolation
* Parallel work
* Write conflicts
* Resource contention
* Dependencies
* Synchronization points
* Context boundaries

### Levels

There are only three levels of execution unit, and no fourth:

```mermaid
flowchart TD
    W["Workload<br/>one round of work"]

    W --> P1["Process<br/>fully isolated context"]
    W --> P2["Process<br/>independent of the one on the left"]

    P1 --> T["Thread<br/>read-only, or writes that do not overlap"]
    P1 --> C["Coroutine<br/>same context, no isolation"]

    P2 --> T2["Thread"]

    classDef proc fill:#1f6feb,stroke:#1f6feb,color:#fff
    classDef thr fill:#238636,stroke:#238636,color:#fff
    classDef cor fill:#8957e5,stroke:#8957e5,color:#fff
    class P1,P2 proc
    class T,T2 thr
    class C cor
```

A Process must meet four conditions at once: **complete** (observable end to end), **independently verifiable**, **fits in a new Process**, and **seams settled**.

If it does not fit, split it further. If it cannot be verified on its own, merge it upward.

| Unit | Isolation | When to use |
| --- | --- | --- |
| **Coroutine** | None, same context | You need only a method or capability. **The default unit** |
| **Thread** | Own context, shared working tree | Read-only fan-out, search, review, second opinion |
| **Process** | Full isolation | Independent unit of work, vertical slice, the boundary between planning and implementation |
| **Connection** | An outside resource | CLI, MCP, browser, DB, API quota, GPU |

### Pools

There are three pools:

* **Thread pool**: read-only fan-out
* **Process pool**: several independent Processes
* **Connection pool**: limited outside resources that must be returned and never leaked

### Synchronization

Constraints are described with existing primitives:

`Ready Queue` · `Mutex` · `Semaphore` · `Critical Section` · `Barrier` · `Fork/Join` · `Race Condition` · `Deadlock` · `Starvation`

One more is defined here:

**`GIL` = Human Decision Lock**

When the workflow needs a decision from the user, it raises only one blocking question at a time.

### Components in the model

| Component | Execution model |
| --- | --- |
| `rules/` | Kernel |
| `skills/` | Coroutine library |
| `agents/` | Thread / Process templates |
| `HANDOFF` | IPC message |
| `CONTEXT.md` | Shared memory |
| Context window | Working memory |
| Compaction | Swap |
| `.git/serendipity/journal.jsonl` | Journal (fsck and resume after a crash, see `se-resume`) |

The most important distinction:

**A write conflict is mutual exclusion, not a dependency.**

```mermaid
flowchart TB
    subgraph WRONG ["Marked as a dependency (wrong)"]
        direction TB
        A1["Process A"] --> A2["Process B must wait for A"]
        A2 --> A3["→ a false critical path"]
    end

    subgraph RIGHT ["Marked as a mutex (right)"]
        direction TB
        M(("Mutex<br/>src/auth/**"))
        B1["Process A"] --- M
        B2["Process B"] --- M
        M --- B3["→ any order, just not at the same time"]
    end

    classDef bad fill:#da3633,stroke:#da3633,color:#fff
    classDef good fill:#238636,stroke:#238636,color:#fff
    class A3 bad
    class B3 good
```

If two pieces of work only cannot change the same area at the same time, describe that with a mutex or critical section, not with `Depends on`. Otherwise you create a dependency that does not exist, and with it a false critical path.

Full definition: [.claude/EXECUTION_MODEL.md](.claude/EXECUTION_MODEL.md)

---

## Three execution roles

| Role | Where it runs | Responsible for | Not responsible for |
| --- | --- | --- | --- |
| **Scheduler** | The main Process | Decompose, dispatch, synchronize, verify, integrate | Worker-level implementation |
| **Supervisor** | A read-only Thread on a strong model | Analysis and a second opinion at key decision boundaries | **Never changes the working tree** |
| **Worker** | Thread / Process pool | Carry out the assigned Process | Approving its own result or picking up the next Process |

The core principle:

**The model is a replaceable resource. The execution role is the stable interface.**

---

## Ten SDLC roles

Execution roles decide **how work runs**. SDLC roles decide **who owns correctness at which level**. The two are independent.

```mermaid
flowchart TD
    L1["L1 Business value<br/>PM"]
    L2A["L2 Users and business logic<br/>UX / UI / SA"]
    L2B["L2→L3 System and data<br/>Architect / SD / DBA"]
    L3["L3 Code and machines<br/>Dev / QA / DevOps"]

    L1 -->|"Translation 1<br/>value → behaviour"| L2A
    L2A -->|"Translation 2<br/>behaviour → structure"| L2B
    L2B -->|"Translation 3<br/>structure → execution"| L3

    classDef abs fill:#8957e5,stroke:#8957e5,color:#fff
    classDef mid fill:#1f6feb,stroke:#1f6feb,color:#fff
    classDef con fill:#238636,stroke:#238636,color:#fff
    class L1 abs
    class L2A,L2B mid
    class L3 con
```

**The three translation boundaries are three gates.** Skip one and downstream receives a false requirement that it filled in by itself.

| Role | Owns correctness of | Execution unit |
| --- | --- | --- |
| **PM** | Business value: why do this | Scheduler + `se-clarify` / `se-feasibility` |
| **UX / UI** | User behaviour and presentation | `thread-ux` |
| **SA** | Business rules: how the system decides | `thread-sa` |
| **Architect** | System evolution: how it survives | `thread-system-architect` |
| **SD** | Development structure: how modules grow | Scheduler + `se-design` |
| **DBA** | Data correctness: how data is stored | `thread-dba` |
| **Dev** | Implementation | `process-worker` |
| **QA** | Results | `thread-reviewer-spec` + `-standards` |
| **DevOps / SRE** | Running in production: staying alive | `thread-devops` |

The analyses by UX, SA, DBA and DevOps **do not write to the same places**, so they form one thread pool. **The Architect must come after the barrier,** because it needs all four to weigh trade-offs.

### AI changed only the two levels furthest downstream

Dev and QA changed greatly. **The other eight hardly changed, because their work is defining the problem and controlling complexity.**

In practice upstream did not get easier. The opposite is true. Dev became cheap, so the bottleneck moved to "was it clearly defined?". More is generated, so verification costs more. **One mistake upstream, and downstream produces the wrong thing at speed.**

**AI does not replace downstream. It amplifies upstream mistakes faster.** That makes the three translation gates worth more.

Full definition: [.claude/ROLE_MODEL.md](.claude/ROLE_MODEL.md)

---

## Always-on rules (6)

| Rule | Core |
| --- | --- |
| **core-rules** | Sources first, traceability, protecting the user's work, claiming completion with evidence, smallest change, keeping reusable experience |
| **evidence-grades** | Every conclusion carries a grade: `confirmed` / `inferred` / `candidate` / `unknown` / `unverified` |
| **dispatch** | Coroutine by default, a Process for an independent slice, check write conflicts and synchronization before running in parallel |
| **git-workflow** | Work on a branch, create a backup tag before a critical section, keep commit → push → PR in one go |
| **thinking-boundary** | Separate fast execution from deep analysis, avoid early governance in a prototype, report overspending explicitly |
| **register** | L1 / L2 / L3 in documents, and when a conversation moves up to decision level |

Before adding an always-on rule, read [.claude/ABLATION.md](.claude/ABLATION.md).

**A rule that cannot name a specific failure, its evidence and what it prevents should not be always-on.**

---

## Skills (26 Coroutines)

### General

| Situation | Load |
| --- | --- |
| A vague idea that first needs a problem, users, scope and success measures | `se-problem-definition` |
| The requirement is still vague and you need to explore the problem and its boundaries | `se-design` |
| The problem is too big, and you need to find the next question that can be answered | `se-discovery` |
| Test assumptions, find gaps, or get a decision from someone else | `se-clarify` |
| Judge technical or product feasibility first | `se-feasibility` |
| The problem is settled, and you need user stories, checkable acceptance criteria and UX flows | `se-product-contract` |
| Turn a product contract into architecture, API, data model and rollback | `se-technical-design` |
| Hand approved requirements to a person or agent to implement (stable AC numbers) | `se-work-order` |
| Project terms, domain language or names are inconsistent | `se-context-language` |
| Writing code | `se-minimal-implementation` |
| Debugging, finding a root cause | `se-debug` |
| A change is finished and needs a spec review and a quality review | `se-spec-review` first, then `se-quality-review` |
| Claiming that a prompt or agent workflow is better, or building an evaluation or regression gate for an AI feature | `se-agent-eval` |
| **Breaking work down, dispatching it and coordinating in parallel** | **`se-scheduling`** |
| **Starting a project from zero, or finding which role's output is missing** | **`se-sdlc`** |
| Unsure about an external tool, MCP, CLI or environment | `se-preflight` |
| Create a branch, finish a change and prepare a PR | `se-branch-lifecycle` |
| Focus, shorten or reorganize output | `se-focus` |
| This round produced engineering experience worth keeping | `se-epiphany` |
| Add or change a skill | `se-skill-authoring` |
| Bring this setup into a new project | `se-bootstrap` |
| A field this setup has never handled | `se-acquire` |
| The last stretch was interrupted (usage limit, disconnect, crash) | `se-resume` |

### Specialist

| Situation | Load |
| --- | --- |
| System design, PRD to architecture, capacity estimates, bottlenecks and trade-offs | **`se-system-design`** |
| ML projects, data splits, leakage, pipelines, evaluation, **interpretability**, deployment | **`se-ml-lifecycle`** |

Full routing and how to choose: [.claude/skills/INDEX.md](.claude/skills/INDEX.md)

---

## Agents (14 templates)

An agent's name says what it is: **execution unit + responsibility**.

| Agent | Type | When to use |
| --- | --- | --- |
| `thread-scout` | Thread | Broad search and collection; returns only conclusions and evidence |
| `thread-supervisor` | Thread (strong model) | Contradictory results, repeated failed verification, a structural change to the plan |
| `thread-reviewer-spec` | Thread | Spec review: was the right thing built? |
| `thread-reviewer-standards` | Thread | Standards review: was it built well? |
| `thread-security` | Thread | Authentication, input, secrets, external interfaces, deployment security |
| `process-worker` | Process | Full implementation and verification of one **Process** |
| **`thread-system-architect`** | **Thread (strong model)** | **System design: estimate → bottleneck → deep dive → trade-off** |
| **`process-ml-engineer`** | **Process** | **ML lifecycle: definition → split → pipeline → evaluation → deployment** |
| **`thread-ml-auditor`** | **Thread (strong model)** | **Audit of an existing ML pipeline and whether its evaluation is valid** |
| **`thread-ml-interpreter`** | **Thread (strong model)** | **Interpretability: global / local, stability, failure modes, counterfactuals** |
| `thread-ux` | Thread | UX / UI: flows, critical path, failure and empty states, consistency |
| `thread-sa` | Thread | SA: business rule table, conditions, exceptions and boundaries, invariants |
| `thread-dba` | Thread | DBA: row grain, invariant protection, index fit, migration safety |
| `thread-devops` | Thread | DevOps / SRE: deployment, observability, rollback, resilience |

---

## Execution flow

A typical flow with several agents:

```mermaid
flowchart TD
    R["Request"] --> S["Scheduler"]
    S --> D["Decomposition"]
    D --> Q["Ready Queue<br/>dependencies complete<br/>and locks available"]
    Q --> DP{"Dispatch<br/>isolation needed?"}

    DP -->|"No"| CO["Coroutine"]
    DP -->|"Read-only"| TH["Thread"]
    DP -->|"Writes to the tree"| PR["Process"]

    CO --> SY
    TH --> SY
    PR --> SY

    SY["Synchronization<br/>Barrier / Mutex / Join"] --> V{"Verification"}

    V -->|"PASS"| I["Integration"]
    V -->|"FIX"| Q
    V -->|"ESCALATE"| SUP["Supervisor"]
    SUP --> S

    I --> RES["Result"]

    classDef dec fill:#bf8700,stroke:#bf8700,color:#fff
    class DP,V dec
```

When a task can run in parallel:

```mermaid
flowchart LR
    R["Request"] --> F(("Fork"))
    F --> TA["Thread A"]
    F --> TB["Thread B"]
    F --> TC["Thread C"]
    TA --> B(("Barrier"))
    TB --> B
    TC --> B
    B --> J["Join"] --> V["Verify"]
```

When work needs full isolation:

```mermaid
flowchart TD
    S["Scheduler"] --> D["Decomposition"]

    subgraph POOL ["Process Pool"]
        direction LR
        PA["Process A"]
        PB["Process B"]
        PC["Process C"]
    end

    D --> PA
    D --> PB
    D --> PC

    PA --> B(("Barrier"))
    PB --> B
    PC --> B

    B --> I["Integration"]
```

---

## Ten design principles

1. **Evidence is a first-class citizen.**
   Never write an inference as a fact. Every important conclusion can be traced to its evidence.

2. **Deterministic engineering × agent.**
   What code, types, tests or checklists can guarantee is not left to the model's judgement.

3. **Permanent rules require failure evidence.**
   An always-on rule must match a real failure. Otherwise it is only extra context cost.

4. **Use the lowest sufficient execution cost.**
   If a Coroutine is enough, do not start a Process. Pay more only when isolation is needed.

5. **A finding is a claim, not a command.**
   A finding must be open to verification, counter-evidence and regrading.

6. **Spec review and standards review stay separate.**
   "Built the wrong thing" and "built it badly" are two different failures.

7. **Shared language before shared code.**
   Agree on the domain language before several agents change the system at once.

8. **Reuse existing engineering vocabulary.**
   Prefer Process, Thread, Mutex, Barrier and Queue over newly invented names.

9. **Human decisions are serialized.**
   Decisions by people are a scarce shared resource. Do not raise several blocking questions at once.

10. **Reusable experience must have an upgrade path.**
    A single experience is kept as a lesson. It becomes an always-on rule only after practice and evidence.

The reasoning, trade-offs and non-goals behind each: [docs/DESIGN_RATIONALE.md](docs/DESIGN_RATIONALE.md)

---

## After your first round

After finishing the first round on a real project, run a **rule ablation review**.

To see how many always-on lines there are now and which rules still lack failure evidence, run `python .claude/tools/capabilities.py`. Those rules should be checked first:

```mermaid
flowchart TD
    R["Rule"] --> Q1{"Which failure<br/>does it match?"}
    Q1 -->|"Cannot say"| REMOVE["Remove"]
    Q1 -->|"Can say"| Q2{"Does the problem come<br/>back without it?"}
    Q2 -->|"No"| REMOVE
    Q2 -->|"Yes"| Q3{"Worth a permanent<br/>context cost?"}
    Q3 -->|"No"| REWRITE["Rewrite<br/>as a skill"]
    Q3 -->|"Yes"| KEEP["Keep<br/>and record the evidence"]

    classDef dec fill:#bf8700,stroke:#bf8700,color:#fff
    classDef bad fill:#da3633,stroke:#da3633,color:#fff
    classDef good fill:#238636,stroke:#238636,color:#fff
    class Q1,Q2,Q3 dec
    class REMOVE bad
    class KEEP good
```

Procedure: [.claude/ABLATION.md](.claude/ABLATION.md). Example: [docs/lessons/0001](docs/lessons/0001-ablation-first-run.md).

`RUNBOOK` and `ABLATION` are not fixed specs. They are working documents, corrected by what really happens, and every change should leave its evidence or a lesson.

---

## License

MIT
