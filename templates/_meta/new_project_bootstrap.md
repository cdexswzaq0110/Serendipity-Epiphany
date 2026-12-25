# Starting a New Project (Bootstrap)

> The order of first steps when bringing this setup into a **new project**. This file is **not always-on**; read it only when starting one.
>
> The entry point of the Serendipity repo itself is `CLAUDE.md` in the root, not this file.

Copy `.claude/` and the `templates/` you need into the new project, then go through the four phases below once in that project.

---

## Phase 1 - Basic information

```
1. Project name?
2. In one sentence, which problem does it solve?
3. Main language and framework?
4. Is this a prototype to test an idea, or is it heading for production?
```

Question 4 sets the depth of everything after it. **If unsure, say prototype.** Holding a prototype to production standards is the most common waste.

## Phase 2 - Seven questions

```
1. Core problem: what does it mainly solve?
2. Core features: which 3 to 5 matter most?
3. Technical constraints: preferences and limits?
4. Experience: how should it feel to use?
5. Scale: expected users and performance?
6. Time and resources: what limits are there?
7. Success: how will it be measured?
```

For questions you cannot answer, load the design tree mode of `se-clarify`. Do not fill them in by guessing.

## Phase 3 - Preflight

### 3.1 Version control first (missing this one is irreversible)

```bash
cd <new project>
git init -b main
printf '.claude/settings.local.json\n' > .gitignore
```

**Do this before copying any file or writing any line.** When this setup was first brought into a real project on 2026-09-02, git init had not been run, and a file destroyed by a tool had to be rewritten from scratch. See [`docs/lessons/0004`](../../docs/lessons/0004-powershell-destroys-utf8-source.md).

⚠ **Watch the parent directories.** If the new project sits below a directory that is already a git repo (a version-controlled home directory, for example), `git status` will respond, but that is the **parent's** version control, not this project's. `bootstrap_check.sh` catches this case.

### 3.2 Check the tools

Run `se-preflight` once: which CLIs, MCP servers and API keys this machine has, and how much parallelism the platform allows.

**Finish it before the first line of code.** Do not discover missing tools along the way.

## Phase 4 - Produce three files

### 1. The project's `CLAUDE.md`

```markdown
# CLAUDE.md - <project name>

> **Description:** <one sentence>
> **Stage:** prototype / production
> **Language:** <language and framework>

## Development workflow

There is no fixed sequence of commands. Capabilities load on demand; for routing see `.claude/skills/INDEX.md`.
For how work is split and assigned see `.claude/EXECUTION_MODEL.md`.

Default rhythm: check the branch → climb the minimal implementation ladder → build the smallest thing that works → run it and look → leave a lesson.

## Shared language

See `CONTEXT.md`. When terms conflict, that file decides.

## Actual commands in this project

| Purpose | Command |
|---|---|
| Install | |
| Develop | |
| Test | |
| Lint / types | |
| Build | |

> Write only what **cannot be found in the environment itself**. Do not copy scripts that are already in `package.json`.
> The environment is the source of truth, and a copy only drifts.

## Constraints specific to this project

<Only what differs from the model's default behaviour. If you cannot say why a rule is needed, do not write it.>
```

### 2. `CONTEXT.md`

Use `templates/CONTEXT.md`. **Start with only three to five terms.** At this point you guess more than you know.

### 3. `docs/lessons/INDEX.md`

An empty index, waiting for the first lesson.

---

## Check when finished

**Do not check by eye. Run it:**

```bash
bash templates/_meta/bootstrap_check.sh <path to the new project>
```

Eight checks, and any failure exits 1: whether the version control is this project's own, whether there is a commit, whether `.claude/` exists, whether all six always-on rules are there, whether the project's `CLAUDE.md`, `CONTEXT.md` and `docs/lessons/` were produced, and whether `.gitignore` blocks `settings.local.json`.

**Checkboxes depend on people remembering. A script does not forget.** This list used to be seven checkboxes, and the first time it was really used, the most important one (version control) was missed.

Two things the script cannot judge, so check them yourself:

- [ ] The project's `CLAUDE.md` **contains only what the environment cannot tell you** (do not copy what `package.json` already has)
- [ ] Templates the new project does not use were deleted

---

## After the first round

**Run an ablation once.** Some of the inherited `rules/` patch a model defect that no longer exists. See [`docs/lessons/0001`](../../docs/lessons/0001-ablation-first-run.md).

The procedure is in `.claude/ABLATION.md`.
