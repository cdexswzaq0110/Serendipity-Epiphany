# Skill Index and Routing

Skills are a **library of Coroutines**. They load only when the task matches, and are never always-on.

> The source is `skills/INDEX.md` (canonical). After installation it lives at `.claude/skills/INDEX.md`, and relative links here resolve from that location. `.claude/skills/` is produced by `scripts/sync_skills.py install --layout flat`, so do not edit it directly.

For the workflow structure see [../WORKFLOW.md](../WORKFLOW.md), for worked examples [../RUNBOOK.md](../RUNBOOK.md), and for the dispatch vocabulary [../EXECUTION_MODEL.md](../EXECUTION_MODEL.md).

## Routing by situation

| What you are doing | Load | Do not confuse with |
|---|---|---|
| The idea is vague: define the problem, target users, scope, success metrics and open assumptions | `se-problem-definition` | Not `se-design`. This only defines the problem and success, without proposing a solution. Exploring solutions and setting seams is design |
| The requirement is vague and you need to explore solutions and set seams | `se-design` | Not writing code straight away. An implementation started before exploration ends gets rewritten |
| The idea is too big and **you do not even know what to ask** | `se-discovery` | Not `se-design`, which explores a problem you can get your hands around. Discovery is for one you cannot, and it produces only decisions, not a solution |
| You want to be questioned until it is clear, to have an idea challenged first, or the answer is with someone else | `se-clarify` | Not `se-design`. Clarify only asks. It produces agreement, not a plan |
| Unsure whether it is worth doing | `se-feasibility` | Not `se-clarify`. That one settles what you want; this one judges whether it can be done and is worth it |
| The problem is settled and you need user stories, checkable acceptance criteria, UX flows and non-functional requirements | `se-product-contract` | Not `se-sdlc`. That decides who owns which level; the contract produces the requirement itself |
| Turn a product contract into architecture, components, APIs, a data model, trade-offs and rollback | `se-technical-design` | Not `se-system-design`, which covers capacity, scaling and the architecture document for a whole system (a special domain). Use this one at feature level |
| Hand an approved requirement to another person, an agent or the next stage | `se-work-order` | Not `se-scheduling`. A work order fixes the content of one order (stable AC IDs, verification, scope, non-goals). Scheduling decides how to slice, dispatch, parallelize and lock |
| Project vocabulary is confused, or the AI keeps using the wrong noun | `se-context-language` | Just reading CONTEXT.md for the terms does not need this. One line in a prompt does that |
| Writing code | `se-minimal-implementation` | First ask whether this needs a model, then climb the minimal implementation ladder. Over-engineering review and the `DEBT:` ledger are in its `references/minimal-change.md` |
| A bug, a failing test, strange behaviour | `se-debug` | Not guessing at changes. First you need a reproducible failure |
| Claiming a prompt, agent workflow or model is "better" or "X% accurate", or building a test set or regression gate for an AI feature | `se-agent-eval` | Not `se-spec-review`, which reviews one change. An eval compares methods with fixed tasks, a hidden grader and k runs. Not `se-ml-lifecycle` either, which covers splits and leakage for supervised models |
| A change is finished and needs review | `se-spec-review` first, then `se-quality-review` only if the spec fully passes | Do them separately, and do not let the quality review read the spec review's conclusions. This is not the self-check in `se-minimal-implementation`: review must touch the deliverable itself |
| Break work down, dispatch it, manage parallelism or fix stuck parallel work | `se-scheduling` | Not `se-design`. Design produces slices; scheduling dispatches them |
| Unsure whether an external CLI, MCP server or API works | `se-preflight` | |
| Open a branch or worktree, wrap up with a PR, or rescue a messy history | `se-branch-lifecycle` | |
| **The last stretch of work was interrupted (usage limit, disconnect, crash), a `[checkpoint]` notice appears at the start, or you are starting long work that may not finish** | **`se-resume`** | Not `templates/HANDOFF.md`. A handoff is **planned**, written by an agent that is still alive. Resume handles interruptions **nobody planned**, using checkpoints the hook wrote before things died |
| Answers are too long or scattered | `se-focus` | |
| You learned something this round, need an old lesson, should review the ledger, or found a recorded lesson is wrong | `se-epiphany` | |
| **The domain itself is new and no skill covers the task** | **`se-acquire`** | Not `se-discovery`, which handles big unclear work in a familiar domain. Acquire handles **a domain never seen before**. The test: read the task to every skill's description, and none says "that's mine" |
| Add or change a skill, or edit always-on prompts | `se-skill-authoring` | |
| **Bring this setup into a new project** | **`se-bootstrap`** | Not `se-sdlc`. Bootstrap makes the **configuration** work in a new project; sdlc decides who owns each level of the **project** |
| **Start a project from zero, check which role's output is missing, or decide who should own something** | **`se-sdlc`** | Not `se-scheduling`. Sdlc decides **who is responsible for correctness at each level**; scheduling decides **how to dispatch**. Use sdlc to set the roles, then scheduling to hand out work |

## Special domains (only when the problem comes up)

Not every project needs these two. When one matches, it takes over completely, with its own stages and gates.

| What you are doing | Load | Do not confuse with |
|---|---|---|
| Design a system, turn a PRD into an architecture document, answer "how do we scale?" or "how do we prevent overselling?", or assess an existing architecture's bottleneck | `se-system-design` | Not `se-design`, which plans **how to build one feature** and sets test seams. System design decides **what the whole system looks like** and produces a trade-off table. Hand over to `se-design` for slicing only once the design is settled |
| Run an ML project, train or improve a model, handle splits and leakage, choose a metric, go live | `se-ml-lifecycle` | Not `se-debug`. A poor model score is not a bug; first see which gate failed. Priorities: split > leakage > metric > semantics > baseline > features > model > tuning |
| Explain what a model decides on or why one case got its result, or produce reason codes or a fairness check | `se-ml-lifecycle` Stage 6 | Not `thread-ml-auditor`. That asks "can the score be trusted?"; Stage 6 asks "what does the model rely on, and where does it go wrong?". **Do not explain before Gate 1 passes,** or you will explain the leakage |

Matching agents: `thread-system-architect` (read-only design), `process-ml-engineer` (implementation), `thread-ml-auditor` (can the score be trusted?), `thread-ml-interpreter` (what does the model rely on, and where does it go wrong?).

**Do not mix up the two read-only ML Threads.** The auditor checks the **validation design**; the interpreter checks the **model's behaviour**. The auditor goes first. If Gate 1 has not passed, the interpreter ends up explaining leakage.

## Roles

When a project runs the full workflow, ten roles each own the correctness of one level. Definitions, levels and execution units are in [`../ROLE_MODEL.md`](../ROLE_MODEL.md); the operating procedure is in `se-sdlc`.

| Role | In one line | Execution unit |
|---|---|---|
| PM | Why do this | Scheduler wears the hat + `se-clarify` / `se-feasibility` |
| UX / UI | How the user moves and what it looks like | `thread-ux` |
| SA | How the system decides | `thread-sa` |
| Architect | How the system survives | `thread-system-architect` |
| SD | How the modules grow | Scheduler wears the hat + `se-design` |
| DBA | How the data is stored | `thread-dba` |
| Dev | Actually builds it | `process-worker` |
| QA | Confirms it is not broken | `thread-reviewer-spec` + `thread-reviewer-standards` |
| DevOps / SRE | Keeps it alive | `thread-devops` |

**The analyses by UX, SA, DBA and DevOps do not write to the same places, so they run as one thread pool.** The Architect must come after the barrier, because it needs all four analyses to weigh trade-offs.

**Not every project needs ten roles.** The test: if this role is skipped, who will make up for it, when, and at what cost?

## Library

| Category | Skill | When to use |
|---|---|---|
| Problem definition | `se-problem-definition` | Problem, users, scope, success metrics, open assumptions (core) |
| Product contract | `se-product-contract` | User stories, checkable ACs, UX flows, non-functional requirements (core) |
| Technical design | `se-technical-design` | Architecture, API, data model, trade-offs, rollback, ADRs (core) |
| Work order | `se-work-order` | Stable AC IDs, a check for each, scope, non-goals, dependencies (core) |
| Exploration and design | `se-design` | Vague problems, exploring solutions, choosing seams, vertical slices |
| Unknown territory | `se-discovery` | Work too big and vague for one Process |
| Clarification | `se-clarify` | Three modes: decision tree, pressure test, questionnaire |
| Feasibility | `se-feasibility` | Technology, cost, time and risk before investing (core) |
| Shared language | `se-context-language` | Building and maintaining `CONTEXT.md` |
| Minimal implementation | `se-minimal-implementation` | Whether a model is needed, the ladder, no stubs, fresh evidence after changes (core) |
| Debugging | `se-debug` | Red, shrink, guess, measure, fix, green (core) |
| Spec review | `se-spec-review` | Each AC pass, fail or cannot_verify; a pass needs evidence (core) |
| Quality review | `se-quality-review` | Only after the spec fully passes; each finding has a severity, location and reason (core) |
| Scheduling | `se-scheduling` | Slicing, ready queue, write locks, dispatch and verification |
| Preflight | `se-preflight` | Checking external capabilities before relying on them |
| Branches | `se-branch-lifecycle` | Worktrees, commits, PRs, history recovery |
| Acquiring | `se-acquire` | A domain never seen before: admit it, borrow the nearest method, define verification first, record what worked as a candidate skill |
| Resuming | `se-resume` | After an interruption, compare reality with the checkpoint: claim changes, rerun invalid checks, look before repeating side effects |
| Output discipline | `se-focus` | Density and convergence |
| Long-term memory | `se-epiphany` | Capture, recall, review and purge the lesson ledger |
| Skill authoring | `se-skill-authoring` | Documents for agents, trigger tests, the bar for shipping |
| **Roles** | `se-sdlc` | Ten roles, three translation gates: PM → UX/UI/SA → Architect/SD/DBA → Dev/QA/DevOps |
| **Agent evaluation** | `se-agent-eval` | Fixed tasks, hidden grader, baseline, k runs, pass^k |
| **New project** | `se-bootstrap` | Bringing the configuration into a new project and checking it |
| **System design** | `se-system-design` | Nine stages: estimates → entities and invariants → API → bottleneck deep dives → data layer → trade-off table |
| **ML lifecycle** | `se-ml-lifecycle` | Seven stages with gates: define → split → pipeline → evaluate → **interpret** → release and monitor |

**Load only what the current step needs.** Do not preload everything for the sake of completeness.

## Four authorities that do not overlap

Four places share responsibility for output. When they conflict, use this table:

| Authority | Governs |
|---|---|
| [../rules/thinking-boundary.md](../rules/thinking-boundary.md) | **Who does the thinking** (fast or deep), and the budget |
| [../rules/register.md](../rules/register.md) | **When to change register** (documents at L1/L2/L3; when a conversation moves to decision level) |
| [../rules/evidence-grades.md](../rules/evidence-grades.md) | **The evidence grade of every conclusion** |
| `se-focus` | **Output density and convergence** |

### Known tensions (kept on purpose, with a ruling)

| Tension | Ruling |
|---|---|
| `se-focus` wants `file:line`; `register.md` wants mechanisms explained as actions | The first item under "when plain language is not allowed" in `register.md`: when the user needs a **location**, give it exactly |
| `se-focus` wants brevity; `evidence-grades` wants grades | The grade stays. Drop paths, line numbers and reasoning instead |
| `se-minimal-implementation` wants the shortest diff; core rule 4 wants evidence | The ladder itself settles it: non-trivial logic must leave one runnable check |
| `se-scheduling` wants full parallelism; lock rules want serialization | Locks win. Use full parallelism for the **conflict-free** part |

## Where does new content go?

| Question | If yes, put it in |
|---|---|
| Must every task follow it, and does it differ from the model's default? | `rules/`, and it must have failure evidence in [../ABLATION.md](../ABLATION.md) |
| Is it knowledge, a checklist or a reusable method? | A skill (Coroutine) |
| Does it need its own context, tools or permissions? | An agent (Thread or Process) that preloads existing skills |
| Is it deterministic, fast, infrequent automation with no hidden state? | Only then consider a hook |
| Was it rejected before? | Read the matching file in `../.out-of-scope/` before proposing it |

## The nine core skills and the v1 skills they replaced

The nine core skills are the smallest method set shared by [Agora](https://github.com/cdexswzaq0110/Agora) and Serendipity-Epiphany-Codex. Agora **injects them deterministically** by project stage instead of relying on the model to load them. Codex syncs from the same bundle.

| Core skill | When to use |
|---|---|
| `se-problem-definition` | Converge on the problem, users, scope, success metrics and assumptions |
| `se-feasibility` | Assess technology, data, AI, cost, risk and security before investing |
| `se-product-contract` | Create user stories, UX flows, checkable ACs and non-functional requirements |
| `se-technical-design` | Design architecture, components, API, data model, trade-offs and rollback |
| `se-work-order` | Produce a work order with stable AC IDs, verification, scope and dependencies |
| `se-minimal-implementation` | Build the smallest working change from a work order, with fresh evidence |
| `se-spec-review` | Judge each AC pass, fail or cannot_verify |
| `se-quality-review` | After the spec passes, review quality with severity, location and reason |
| `se-debug` | Locate a problem by reproducing, hypothesizing, changing one variable and checking regressions |

Version 2.1.0 **merged the v1 skills that the core replaced into the core**. The full text of each original moved to `references/` in the core skill, and the core body keeps only a pointer. (Agora injects the body but not the references; Claude Code reads them when needed.) The old names are listed in `skills/extended/superseded.json` and are no longer installed:

| v1 | Merged into | Full text |
|---|---|---|
| se-minimal-change | `se-minimal-implementation` | `references/minimal-change.md` |
| se-two-axis-review | `se-spec-review`, `se-quality-review` | `references/two-axis-review.md` in `se-spec-review`; the smell baseline is `references/smell-baseline.md` in `se-quality-review` |
| se-debug (v1) | `se-debug` | `references/v1-debug.md` |
| se-feasibility (v1) | `se-feasibility` | `references/v1-feasibility.md` |

## Extending and sources

When adding a skill, keep its source, licence and update method (maintenance rule 4), and first check whether an existing capability overlaps.

For why each rule exists, see [../../docs/DESIGN_RATIONALE.md](../../docs/DESIGN_RATIONALE.md).

**Sharing globally:** symlink a skill directory into `~/.claude/skills/`. The files stay in the project under version control, and the global folder holds only a link.

```bash
# Linux / WSL
ln -s "$(pwd)/.claude/skills/se-epiphany" ~/.claude/skills/se-epiphany
```
```powershell
# Windows (needs administrator rights or developer mode)
New-Item -ItemType SymbolicLink -Path "$env:USERPROFILE\.claude\skills\se-epiphany" -Target "$PWD\.claude\skills\se-epiphany"
```
