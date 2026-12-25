# How to Use This Setup

The full path from installation to daily use. **Read it once in order. After that, look up only the section you need.**

---

## Contents

1. [Installation](#1-installation)
2. [Starting in a new project](#2-starting-in-a-new-project)
3. [Starting a round of work each day](#3-starting-a-round-of-work-each-day)
4. [How the four routes work](#4-how-the-four-routes-work)
5. [What triggers which capability](#5-what-triggers-which-capability)
6. [How to dispatch agents](#6-how-to-dispatch-agents)
7. [The two specialist fields](#7-the-two-specialist-fields)
8. [Running the lesson ledger](#8-running-the-lesson-ledger)
9. [Quick reference](#9-quick-reference)
10. [Maintaining this setup](#10-maintaining-this-setup)

---

## 1. Installation

### One project

```bash
cp -r "Serendipity — Epiphany/.claude" your-project/.claude
cp -r "Serendipity — Epiphany/templates" your-project/templates
```

```powershell
Copy-Item ".\Serendipity — Epiphany\.claude" -Destination "your-project\.claude" -Recurse
Copy-Item ".\Serendipity — Epiphany\templates" -Destination "your-project\templates" -Recurse
```

**Do not copy the root `CLAUDE.md`.** It describes the setup itself. A new project should generate its own.

### Making some capabilities available in every project

Symlink the skill directory into the global folder. **The real files stay in the project**, where version control can track them, and the global folder holds only a shortcut:

```bash
ln -s "$(pwd)/.claude/skills/se-epiphany" ~/.claude/skills/se-epiphany
ln -s "$(pwd)/.claude/skills/se-focus"    ~/.claude/skills/se-focus
```

```powershell
# Needs administrator rights or developer mode
New-Item -ItemType SymbolicLink -Path "$env:USERPROFILE\.claude\skills\se-epiphany" -Target "$PWD\.claude\skills\se-epiphany"
```

**Worth sharing globally:** `se-epiphany` (the ledger should grow across projects), `se-focus` (output density), `se-minimal-implementation`.
**Better kept in the project:** the rest. Each project rewrites them to fit, and one edit that changes every project is a risk.

### Checking the installation

Open a Claude Code session in the project and type:

```
/se-epiphany
```

If it responds, the setup is installed. If not, check that `.claude/skills/se-epiphany/SKILL.md` exists and that `name` in its frontmatter matches the directory name.

---

## 2. Starting in a new project

Go through the four phases of `templates/_meta/new_project_bootstrap.md` once. In practice:

**Paste this into Claude Code:**

```
Start this project for me by following templates/_meta/new_project_bootstrap.md.
Ask me the four questions in Phase 1 first, and continue after I answer.
```

What the phases do:

| Phase | What it does | Output |
|---|---|---|
| 1 | Four questions about the basics | What the project is, and its stage (prototype or production) |
| 2 | Seven clarifying questions | Core problem, features, constraints, scale, success criteria |
| 3 | Preflight | Which CLIs, MCP servers, API keys and how much parallelism this machine has |
| 4 | Create three files | The project's `CLAUDE.md`, `CONTEXT.md`, `docs/lessons/INDEX.md` |

**Question 4 of Phase 1 matters most:** prototype or production? It sets the depth of everything after it. **If you are not sure, answer prototype.** Holding a prototype to production standards is the most common waste.

**Finish Phase 3 before the first line of code.** Finding a missing tool halfway means starting the round again.

### Put only what the environment cannot tell you in the project's `CLAUDE.md`

Do not copy scripts that are already in `package.json`. **The environment is the source of truth, and a copy only drifts.**

What belongs there: conventions nobody wrote down, reasons behind choices, traps that no config file will confess.

---

## 3. Starting a round of work each day

### Ask one question before you start

> **Can you say now what "done" looks like?**

| Answer | Route |
|---|---|
| Yes, and it is small | A: just do it |
| Yes, and it is a feature | B: plan a round |
| **No** | C: explore first |
| Yes, but not sure **whether it is worth doing** | D: gather evidence first |

This question is the entrance to the whole setup. Take the wrong route and everything after it is wasted.

### One thing worth doing first

If the work **feels familiar**, recall old lessons first:

```
I think I have done something like this before. Check the lessons first.
```

`se-epiphany` reads `docs/lessons/INDEX.md` (only pointers, so it is cheap) and opens at most 3 lessons. One hit saves you from stepping into the same hole again.

---

## 4. How the four routes work

### A: just do it

```
create a branch → climb the minimal implementation ladder → make the smallest thing that works → run it and look → throw it away or continue
```

**Only three things cannot be skipped:** create a branch first, write an ADR for a decision that cannot be undone, and decide at the end whether there is a lesson.

Nothing else is needed: no planning, slices, coverage or documents.

**The signal to leave this route:** you begin to forget which decisions you made, or someone else will take over the work.

Paste this:

```
I want to add <one-sentence description> to this project.
Take route A, and create a branch before touching code.
```

---

### B: plan a round

`▸` = a Process boundary (switch to a new session).

#### ▸ 1: from exploration to slices (**do not interrupt**)

```
Load se-design. I want to build <one sentence>.
Confirm the seams with me first, then cut the slices. Do not start implementing in this round.
```

Two steps are skipped most often, and they decide how well the rest goes:

| Step | Rule |
|---|---|
| **Settle the seams** | Prefer an existing seam to a new one; use the **highest seam where behaviour can be observed**; the fewer the better. **Confirm before writing the first test** |
| **Cut the slices** | Vertically, through all layers. Four criteria: complete, independently verifiable, **fits in a new Process**, seams settled |

After decomposition:

```
Load se-scheduling and build the ready queue and write locks.
```

**Do not start implementing at the end of this round.** This is a context boundary, not a ceremony. Implementation details would contaminate the reasoning for every later slice.

#### ▸ 2..N: a new session per slice

Open a new session for each slice and paste the handover text (in the format of `templates/HANDOFF.md`):

```
new context → read the plan for this slice → climb the minimal implementation ladder → write tests at the confirmed seam → run → commit
```

#### ▸ Finish

```
Load se-spec-review with main as the base. When the spec passes completely, load se-quality-review.
```

After both axes → `se-branch-lifecycle` opens a PR → `se-epiphany` leaves a lesson.

**Do not merge the two axes.** Report standards and spec separately, without ranking them against each other.

---

### C: explore first

Use this when you do not even know what to ask.

```
Load se-discovery. I want to build <something very big>, but I cannot say what done looks like.
```

```
▸ 1     name the destination → broad scan → create decision nodes → send a thread pool for evidence → stop
▸ 2..N  one Process solves one node → write the answer → update the map
▸ clear  hand over to se-design
```

**Two common mistakes:**

1. Cutting the fog into ticket-sized pieces in advance. The test is whether you can **state the question precisely** now, not whether you can answer it.
2. Trying to solve several nodes in one session. The state lives in the map (`docs/maps/`), not in the context.

**The urge to just start building means you have reached the edge of the map and should hand over.** It does not mean you can go faster.

---

### D: gather evidence first

```
Load se-feasibility. I want to build <one sentence>, but I am not sure it is worth the investment.
My environment and constraints are <...>.
```

You get a report with a verdict and probability ranges. **No falsely precise percentages, and "cannot be assessed" is explicitly allowed.**

After the report it asks you: keep the plan, narrow the scope, verify more, or stop. **It does not start planning by itself.**

---

## 5. What triggers which capability

Most of the time you do not load anything by hand. Describe your situation and the matching capability triggers. **What you say, and what loads:**

| You say | Triggers |
|---|---|
| "The requirement is still vague" "How should we build this feature?" | `se-design` |
| "This is too big, I don't know where to start" | `se-discovery` |
| "Help me think this through" "Poke holes in this idea" "Who do we need to ask?" | `se-clarify` |
| "Can this be built?" "Is it worth it?" "How long?" "Roughly how much?" | `se-feasibility` |
| "What do we call this thing?" "The terms are a mess" | `se-context-language` |
| "Implement this for me" "Add a feature" | `se-minimal-implementation` |
| "There's a bug here" "The test fails" "It behaves strangely" | `se-debug` |
| "Review this" "Is this okay?" "I'm about to open a PR" | `se-spec-review` first, then `se-quality-review` once it passes |
| "How many Processes should this be?" "Can this run in parallel?" "It's stuck" | `se-scheduling` |
| "Does this tool work?" "Something is wrong with the environment" | `se-preflight` |
| "commit" "push it" "open a PR" | `se-branch-lifecycle` |
| "Too long" "Get to the point" "So what do I do?" | `se-focus` |
| "Write that down" "How did we solve it last time?" "I think I've seen this before" | `se-epiphany` |
| "How would you design this system?" "How does it scale?" "How do we avoid overselling?" | `se-system-design` |
| "Start a project from zero" "Who owns this?" "What is still undefined?" | `se-sdlc` |
| "Train a model" "Is this CV score right?" "We're about to deploy the model" | `se-ml-lifecycle` |
| "Why did the model decide this?" "Which features matter?" "Why was this one rejected?" | `se-ml-lifecycle` Stage 6 |
| "Is the new prompt really better?" "Build an evaluation set" | `se-agent-eval` |
| "Continue from where you left off" after an interruption | `se-resume` |

### When to load by hand

Three cases deserve an explicit `/skill-name`:

1. **You know the route and do not want it to guess.** For example, a large project whose description sounds small.
2. **You want the complete workflow.** For example, a full two-axis review and not a quick look.
3. **It guessed wrong.** It loaded `se-design` and you wanted `se-system-design`.

### One workflow skill at a time

`se-design`, `se-discovery`, `se-system-design` and `se-ml-lifecycle` are **workflow** skills. Do not use two of them on the same thing at once.

Method skills (`se-minimal-implementation`, `se-focus`, `se-epiphany`) can be combined.

---

## 6. How to dispatch agents

### First ask: is isolation needed?

```
Is isolation needed?
├─ No ───────────────────────────── Coroutine (load a skill, do it yourself)
└─ Yes
   ├─ Read-only, no writes to the tree ─── Thread
   └─ Writes to the tree, or needs a clean context ─ Process
```

**The default is a Coroutine.** Threads and Processes have a start-up cost: rebuilding the context, rereading files, merging results again. Pay it only when isolation really buys something.

"Dividing the work looks more professional" is not something isolation buys.

### When to use each of the fourteen agents

| Agent | The signal to dispatch it |
|---|---|
| `thread-scout` | "Where is this?" when the answer means scanning many files |
| `thread-supervisor` | Two results contradict each other / the same thing failed twice / the plan needs a structural change |
| `thread-reviewer-spec` + `thread-reviewer-standards` | A change is finished and needs review (**dispatch both together; neither sees the other in the first round**) |
| `thread-security` | Auth, user input, credentials, external interfaces, file paths, deployment settings |
| `process-worker` | A Process has a clear deliverable, acceptance criteria and write locks |
| `thread-system-architect` | System design, architecture assessment |
| `process-ml-engineer` | ML implementation |
| `thread-ml-auditor` | Taking over an existing ML project, or a suspicious score |
| `thread-ml-interpreter` | Explaining what a model bases decisions on, why one case came out as it did, reason codes, fairness checks |
| `thread-ux` | Defining how users move and which states a screen has (including failure and empty) |
| `thread-sa` | Defining how the system decides, rule exceptions and which rule wins in a conflict |
| `thread-dba` | Designing or reviewing a data model, indexes, migration safety |
| `thread-devops` | Planning deployment, monitoring and alerts, rollback |

### Two red lines for parallel work

**Red line 1: check locks before running in parallel.** Only one holder at a time for:

writes to the same file or module · Schema · Migration · Lockfile · git writes on the same branch · production data · GPU · the whole project's tests

**Red line 2: a write conflict is a lock, not a dependency.** If two Processes must change the same file, give them the same lock so that they run one after the other. **Do not link them with `Depends on`.** That creates a false critical path out of nothing.

### Verifying dispatched results

**Verification must touch the deliverable itself.**

Grepping the README, testing something nearby, or printing `True` and exiting with 0 proves nothing. Run the real command and read the real output.

Each result gets one of three verdicts: **PASS** / **FIX** (dispatch again, naming the exact failure) / **ESCALATE**.

**Do not patch a substantial failure by hand. Dispatch it again.**

---

## 7. The two specialist fields

**Not every project needs** these two, but once one applies it takes over the whole workflow.

### System design

Triggers: designing a system, turning a PRD into an architecture document, a question about scaling, assessing bottlenecks in an existing architecture.

**The full workflow:**

```
Load se-system-design.
Requirements: <paste the PRD or a one-sentence brief>
Do Stages 0–2 first. I want to see the "first bottleneck hypothesis" sentence before you continue.
```

**A single answer:**

```
Dispatch thread-system-architect:
We currently have <situation> and see <symptom>. Where is the first bottleneck?
```

**Ten stages (0–9):** requirement intake → scope → estimates → entities and invariants → API contract → high-level design → bottleneck deep dive → data layer → resilience → review and delivery.

**Three things you always get:**

1. The "first bottleneck hypothesis" in one sentence
2. A table from each invariant to the mechanism that protects it
3. A trade-off table (decision / choice / what was given up / when to reconsider)

**Each of the three most common mistakes has a gate against it:**

| Mistake | Blocked where |
|---|---|
| Placing Redis and Kafka before any estimate | Stage 2 requires numbers first |
| A little about every component, nothing in depth | Stage 6 requires choosing 2 or 3 |
| "A cache makes it fast" without the cost | Every stage must write down its trade-offs |

**Only after the design is settled** does it go to `se-design` for seams and `se-scheduling` for decomposition. Those are different levels of work.

---

### ML projects

Triggers: building ML, training or improving a model, splits and leakage, choosing a metric, going live.

**A new project:**

```
Load se-ml-lifecycle.
I want to do <task description>, and the data comes from <source>.
Start with the seven questions of Gate 0.
```

**Taking over an existing model (the most common case):**

```
Dispatch thread-ml-auditor to audit <project path>.
I want to know whether this score can be trusted.
```

**This is the most valuable entry point.** When you take over someone else's ML project, look first at how the score was calculated, not at how high it is.

**The main gates** (Gate 3F, for interpretability, is described in the skill):

```
problem definition        → Gate 0  target / prediction time / metric / owner are clear
data contract + split     → Gate 1  schema, leakage, missing values and drift confirmed
cleaning + features + pipeline → Gate 2  fit/predict works, unknown category test passes
baseline + CV/OOF         → Gate 3  improvement is stable across folds / seeds / segments
tuning + ensemble         → Gate 4  passes the bars for quality, cost, fairness and latency
packaging + deployment + monitoring
```

**No gate, no next stage.** If you say "tune it for me" and Gate 1 has not passed, it reports that and fixes the evaluation first.

**Priority order (the most important line here):**

```
correct split > no leakage > metric matches the goal > data semantics > baseline
              > features > model choice > tuning > ensemble
```

**Model complexity is rarely the first bottleneck.** When someone wants to jump straight to tuning, it points out which earlier items were skipped.

**Three hard rules:**

1. Everything that is fitted happens inside the training fold (imputer, scaler, encoder, target encoding, PCA and outlier thresholds, all of them)
2. Change one main assumption at a time
3. Save the complete pipeline, not only `model.pkl`

---

## 8. Running the lesson ledger

**This is the only structural difference between this setup and an ordinary one.** Whether you use it decides whether this is more than another set of rules.

### Three everyday modes

| Mode | When | In one sentence |
|---|---|---|
| **Capture** | A round of work ends | What this round ran into and the next will need |
| **Recall** | You start something that feels familiar | Read INDEX, open at most 3 |
| **Review** | The ledger reaches 20 entries, or at each major model version | Remove duplicates, mark invalid ones, **promote** |

A fourth mode, **purge**, is for a lesson that turns out to be wrong.

### Capture: write only if all three answers are yes

1. Is there something you **did not know at the start and know now**?
2. Will it **come up again**?
3. If a you with a completely new context meets it next time, is this page **enough to skip the trap**?

If any answer is no, say "No lesson this round, because …" and finish. **Not writing one should also be a decision, not something forgotten.**

**At most 1 per round.** Two usually means that one does not qualify, or that the round was really two.

### One of three outcomes; `dead_end` is often skipped but worth as much

| Value | Meaning |
|---|---|
| `useful` | This works. Do it again |
| `dead_end` | **This path does not work.** It saves the time of walking it again |
| `corrected` | I believed X, and it is really Y |

"I tried A and it fails because of B" is worth as much as "use C".

### Promotion is the point of the ledger

When `hits` of a lesson reaches **3**, it is not chance but a pattern. Decide what it should become:

| Shape of the lesson | Becomes | Must pass |
|---|---|---|
| Holds for every piece of work and differs from the model's default | An always-on rule in `rules/` | The failure evidence field in ABLATION. **The lesson itself is the evidence** |
| A reusable method or checklist | A new skill, or a section of an existing one | The trigger test in `se-skill-authoring` |
| An irreversible technical trade-off | ADR | The three-condition gate |
| Project vocabulary | `CONTEXT.md` | - |
| A fact about the environment | The project's `CLAUDE.md` | Is the environment already the source of truth? |

**The original lesson is not deleted after promotion.** It is marked `outcome: promoted`, because it is the source of failure evidence for the rule.

### Checking whether a lesson is still valid

Every lesson has `anchors`, the files it is attached to. On recall:

```bash
git log --oneline -1 -- <anchor>
```

If the anchor changed after the lesson's `date`, mark it "**code has changed, verify again**". It **may not be used as a confirmed fact**.

An outdated lesson is a candidate, not confirmed.

---

## 9. Quick reference

| Situation | Action |
|---|---|
| The request can be read two ways | Ask only about gaps that change the result (at most 3); state assumptions for the rest and continue |
| You cannot say what done looks like | `se-discovery`; do not start building |
| An argument about how it should look goes nowhere | Make a throwaway prototype; carry the decision into real code and discard the prototype |
| A slice does not fit in one Process | It is too coarse. Cut again |
| You need a test somewhere the plan did not name | That is a new seam. Confirm it first |
| Planning approaches about 120k tokens | Write down the conclusions and open a new Process. Do not push on |
| The working tree has changes you do not recognize | In a file **you need to write**: stop and ask (race condition). Anywhere else: leave it exactly as it is and continue |
| Two Processes wait for each other | Deadlock: break the dependency or merge them |
| A Process never gets its turn | Starvation: make its write scope smaller |
| **The same bug is being fixed for the third time** | **Stop changing code**, name the assumption that may be wrong, **write a lesson** |
| You want to write an ADR | Not unless all three hold (hard to undo ∧ confusing without background ∧ a real trade-off) |
| The model score suddenly became very good | Suspect leakage first and dispatch `thread-ml-auditor` |
| The design document never ends | Deep-dive only 2 or 3 points; the high-level part only has to work |

### Do not do these

| Anti-pattern | Do this instead |
|---|---|
| One Process from planning to finished implementation | Break at the boundary, with a new Process for each slice |
| Dispatching a Thread to look professional | No isolation needed means Coroutine |
| Writing tests without confirming the seam | The seam is an output of planning |
| Cutting horizontally (all of the schema layer, then all of the API layer) | Cut vertically, each slice through all layers |
| Creating `Depends on` from numbering or "they might conflict" | That is a lock, not a dependency |
| Grepping once and calling it verified | Run the real command and read the real output |
| Averaging two contradictory results | Resolve them explicitly, or escalate to the Supervisor |
| Preloading every skill to be "complete" | Load only what this step needs |
| Full planning for a small change | Take route A |
| Merging the two review axes into one ranking | Report separately, no ranking |
| Handing a person three decisions at once | GIL: one at a time |
| Tuning first when the ML score is bad | First see which gate did not pass |
| Finishing and leaving nothing behind | `se-epiphany` |

---

## 10. Maintaining this setup

### The maintenance contract

The full text is in [.claude/rules/harness-maintenance.md](../.claude/rules/harness-maintenance.md). Every change must satisfy these eight again:

1. **The router does not lie:** adding, renaming or deleting a skill also updates `skills/INDEX.md`
2. **Frontmatter matches reality:** a description may not mention retired file names
3. **Large skills have layers:** split into `references/` when SKILL.md exceeds about 200 lines
4. **Sources can be traced:** a third-party capability records its source, licence and how to update it
5. **Rejections are recorded:** retiring a mechanism leaves a file in `.out-of-scope/`
6. **Always-on content needs evidence:** fill in "failure evidence" in ABLATION
7. **Invocation is unambiguous:** each skill is either user-invoked or model-invocable, not both
8. **Changing a skill means running the trigger test:** in both directions, loads when it should and does not when it should not

### Decide where something belongs before adding it

| Question | If yes, put it in |
|---|---|
| Must every task follow it, and does it differ from the model's default? | `rules/`, and only with failure evidence |
| Is it knowledge, a checklist or a reusable method? | A skill (Coroutine) |
| Does it need its own context, tools or permissions? | An agent (Thread / Process) |
| Is it automation that is certain, fast, infrequent and without hidden state? | Only then consider a hook |
| Was it rejected before? | Read the matching file in `.out-of-scope/` first |

### After the first round: run an ablation

`python .claude/tools/capabilities.py` shows how many always-on lines there are and which rules still have no failure evidence, which means nobody can say why they exist.

```
1. Choose one disputed rule
2. Find a task that replays a failure that really happened
3. Compare two conditions: only that rule removed / everything as it is
4. Run each at least 3 times
5. If the failure cannot be reproduced without the rule, shorten or delete it
```

**One rule at a time, and do not delete by feel.** Deleting by feel keeps what looks nicest, not what is most useful.

The procedure is in [.claude/ABLATION.md](../.claude/ABLATION.md), and the reasons are in [lessons/0001](lessons/0001-ablation-first-run.md).

### In one sentence

**This setup is meant to be rewritten by real work.** The criteria in RUNBOOK, the shape of the budget and the size of a slice are all estimates. After your first round, come back and change them, and remember to write a lesson.
