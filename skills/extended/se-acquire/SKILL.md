---
name: se-acquire
description: Handles a domain this setup has never dealt with. Admits there is no ready capability, checks what other projects learned, borrows the nearest existing method, defines verification before acting, then records what worked as a candidate skill that is promoted only after three repeats. Use when a task fits no existing skill, involves a brand new domain or tool, or is something this setup has never done.
metadata:
  tier: extended
---

# Acquire

**This is where new skills are learned.** The other skills handle known problems. This one handles problems that have no skill yet, and gives that one experience a chance to become a capability next time.

It does not promise to get things right. It promises **a disciplined method, evidence for the result and experience that is not wasted**.

---

## When this is the wrong skill

| Situation | Use |
|---|---|
| Familiar domain, but the requirement is still unclear | `se-clarify` |
| Familiar domain, but the work is too big to say what done looks like | `se-discovery` |
| Familiar domain, and you know how to slice it | `se-design` |
| **The domain itself is new** and no skill covers it | **Here** |

One test: **read the task to the descriptions of the existing skills. Would any of them say "that's mine"?** If not, you are in the right place.

---

## Step 0: Admit what you do not know

```bash
python .claude/tools/capabilities.py
```

Read the sections on what this setup can do and what it structurally cannot do. Then **say it plainly**:

> This task is outside every existing skill. What follows is an approach without a ready capability.
> All conclusions start at evidence grade "inferred" until they are verified.

**Do not skip this step.** In a new domain the most expensive mistake is not failing. It is **pretending to know**: carrying confidence over from a familiar domain and writing an inference as confirmed. This is where `evidence-grades` matters most.

## Step 1: Transfer what other projects learned

```bash
python .claude/tools/lessons.py list --tag <keyword for this domain>
```

Then read this project's `docs/lessons/INDEX.md`. **Look for the same kind of problem, not the same problem.** A trap in a new domain is often an old kind of trap in a new shape.

For example, the lesson "when the test condition itself is wrong, the failure looks like everything going silent" has held for evals, plugin loading and an ML oracle. It holds just as well in a brand new domain.

## Step 2: Borrow the nearest neighbour

A new domain is almost never unrelated to every known one. Find the existing skill with the **most similar structure** and borrow its skeleton:

| Shape of the new task | Borrow from |
|---|---|
| There is data, and something to predict or classify | The gate order in `se-ml-lifecycle` (check the split before touching a model) |
| Designing a system | `se-system-design`: estimate first, place components later |
| Changing something that exists | The ladder in `se-minimal-implementation` |
| Something is broken | `se-debug`: first build a loop that goes red |
| No neighbour at all | Use `se-clarify` until "done" can be judged |

**Borrow the discipline, not the content.** The ML gate order works in any domain where the evaluation method must be verified before optimizing.

## Step 3: Define verification before you act

**In a new domain this step matters more than any other.** Before starting, write down:

1. **What done looks like:** a condition that can be judged, not "feels fine".
2. **How to verify it:** what to run, what to look at, what counts as passing.
3. **How you would know you are wrong:** the most likely shape of failure.

If you cannot write item 2, you do not understand the domain well enough to start. Go back to steps 1 and 2, or ask someone.

**A new domain almost always brings new tools.** Use `se-preflight` to check whether this machine has the CLI, package or API and whether it works. That check supports this step; it does not replace it. Running `<tool> --version` only answers "is it there?", not "what do I use if it is broken?".

## Step 4: Do it, then claim completion with evidence

Follow core rule 4: a check that was not run is not reported as passed.

One thing is special to a new domain: **your test condition may itself be wrong** (see `docs/lessons/0005`). When the first result is unexpected, suspect the test before the method.

## Step 5: Keep the experience

The result decides which path to take.

### It worked and will be used again: write a **candidate skill**

```text
.claude/skill-candidates/<name>/
├── SKILL.md
└── evals/trigger-cases.md
```

- Write `SKILL.md` in the normal skill format. Add `validated:` to the frontmatter, saying **where it succeeded this time and what it produced**.
- The first entry in `trigger-cases.md` is **the user's own words from this time**, with source `user-prompt`.
- For more cases, first look at the demand found by `python .claude/tools/mine.py`: **different phrasings** of the same need in past sessions. Copy them verbatim with `mine.py seed <name> --from N1 --from N2 --from N3` (source `session-trace`). If there are not three phrasings, the need has not repeated enough to become a capability yet. Wait for it to come back.

**A candidate never loads automatically.** To become a real skill it must pass the four gates in `promote_skill.py`. One of them is **at least three trigger cases from independent sources**, and this time contributes only one.

**So a method becomes a real capability only after it recurs in real work at least three times.** That is deliberate. One success may be luck; three are a pattern.

When a similar task appears, first run `promote_skill.py --list`. If a candidate exists, **use it and add a case** instead of writing a new one.

### It did not work: write a lesson (`outcome: dead_end`)

"We tried A, and it fails because of B" is worth as much as a method that works. Use the capture mode of `se-epiphany`.

### Part of it holds across domains: promote it to the global ledger

If you **have also hit this in another project**:

```bash
python .claude/tools/lessons.py promote docs/lessons/<that lesson>.md \
  --seen-in "<this project>" --seen-in "<the other project>" --evidence "what happened in each"
```

If it has happened in only one project, leave it in that project's ledger. **Once is not transfer.**

---

## Boundaries

- **Never write straight into `skills/`.** Everything goes through `skill-candidates/` first. Writing directly bypasses verification.
- **Finishing is not a reason to write a candidate.** Write one only if the method works and will be needed again.
- **Do not pretend to be familiar.** The statement in step 0 is required, not politeness.

## Done when

- "There is no ready capability for this" was stated in step 0.
- The verification condition from step 3 was written down and actually run.
- Conclusions carry honest evidence grades (in a new domain the default is "inferred").
- The experience was kept: a candidate skill, a dead_end lesson, or a stated reason why it is not worth keeping.
