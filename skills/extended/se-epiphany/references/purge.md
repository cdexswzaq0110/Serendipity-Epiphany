# Purge: When a Lesson Turns Out to Be Wrong

> The full procedure for mode 4 of `se-epiphany`. **Use it only when the content of a lesson is itself wrong.**
> For ordinary staleness, use "mark stale" in mode 3.

## First decide: stale or polluted?

| | Stale | **Polluted** |
|---|---|---|
| What happened | The world changed and it no longer applies | **It was wrong from the start,** or its content came from an unverified source |
| How you notice | A file in `anchors` was deleted or heavily changed, or its expiry condition came true | A decision based on it went wrong, and you look back to find the premise was false |
| Danger | Low. It is just no longer useful | **High. It has already changed decisions, and nobody noticed at the time** |
| Action | Mark `stale`, then re-verify or archive | **Follow the three steps below** |

**Why pollution is worse than an ordinary bug:** a broken cache throws an error and execution stops. Bad memory does not stop anything. The agent carries on deciding from a false premise **without knowing it**. Broken things make noise; dirty things do not.

## Three steps

### Step 1: Trace

**Establish what it affected before touching anything.**

```bash
# Every commit since the lesson was written
git log --since="<the lesson's date>" --oneline

# Who cites it (other lessons, rules, ABLATION, commit messages)
grep -rn "L00XX\|<lesson file name>" --include="*.md" .
git log --all --grep="L00XX" --oneline
```

`hits` says only how many times it was recalled, **not where it was used**. Tracing therefore relies on commit history and cross-references, not frontmatter. That is a current limit. Do not pretend `hits` can answer this.

Find three things: **which commits were based on it**, **which other lessons cite it**, and **whether it was promoted into a rule or skill**.

### Step 2: Roll back and compensate

Split what you found by **whether it can be reversed**:

| Type | Do |
|---|---|
| Reversible (local commits, unpushed branches, file content) | `git revert` those commits, or change it back directly |
| **Irreversible** (pushed, merged, sent to someone, deleted) | **Do not try to erase it.** Add a compensating action: a correction, an explanation or an opposite change |

The irreversible part **must leave a trail**. Pretending it never happened creates a second pollution: the next person reads a history that looks complete but has a hole in the middle.

### Step 3: Recalibrate

1. **Mark the original lesson `outcome: corrected` and keep its text.** The wrong assumption is itself the content. Delete it and the same mistake will be made the same way. Add a section at the end, "## Why this lesson was wrong", saying what was wrong and when it was found.
2. **Write a new lesson** whose `supersedes` points to it. It must answer: **why did it look right at the time?**
3. **If it had become an always-on rule,** use "demote" in mode 3 and record it in [`ABLATION.md`](../../../ABLATION.md). That rule's failure-evidence column is now false and must be replaced with this finding.
4. **If decisions it influenced have not been redone,** mark them all unverified and run them again. Do not keep them because "the result looks fine". A right result does not prove the reasoning was right.

## Why tracing is not automated

One version looks well worth building: add `used_in:` to the frontmatter and record every recall there.

**We do not, because it would rot.** The field depends on someone adding to it by hand at every recall. Miss one and it is incomplete, and an incomplete trace is more dangerous than none, because it makes you think you have checked.

Git history is the only record that misses nothing. Trace with that.

## Done when

- The affected scope is listed (commits, cross-references, whether it was promoted)
- Reversible parts are rolled back; irreversible parts have a compensating action **and leave a trail**
- The original lesson is marked `corrected` with its text kept, and the new lesson is written with `supersedes` pointing to it
- If it had become an always-on rule, the failure-evidence column in ABLATION is corrected
