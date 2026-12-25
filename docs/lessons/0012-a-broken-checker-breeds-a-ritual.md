---
id: L0012
date: 2026-09-24
outcome: useful
tags: [superstition, judging, mining, windows, encoding]
anchors:
  - .claude/tools/mine.py
  - .gitattributes
supersedes:
source: self-observed
hits: 0
generalizes_to: Any "do it every time, just to be safe" action, because the belief behind it usually comes from a check that was never calibrated
validated:
---

# A broken checker breeds a ritual

## When this applies

You notice that you (or an agent) do some small thing **every time**: normalize files after editing, clear a cache before a commit, reinstall dependencies before tests. The reason seems clear while you do it, but you cannot remember when it last really helped.

## Lesson

The first time `mine.py` ran on real transcripts, one of the top entries in the actions vein was:

> `sed -i 's/\r$//' <f>`: **over 89 times** across 2 sessions, often on several files at once.

The belief behind it was "the Write and Edit tools produce CRLF, so convert back to LF before committing". Each part was checked:

| Part of the belief | Measured | Evidence |
|---|---|---|
| Write produces CRLF | **False:** 0 CR bytes | Python byte count; `xxd` shows only `0a` [confirmed] |
| Edit produces CRLF | **False:** 0 CR, 4 LF | Same [confirmed] |
| Without converting, CRLF would be committed | **False:** `.gitattributes` has `* text=auto eol=lf`, so git converts by itself | `git ls-files --eol`: all `i/lf` [confirmed] |
| The observation "there are CRs in the file" | **The checker was broken:** `grep -c $'\r'` reported "every line" for a file without any CR, and `grep -c "$CR"` reported 0 for a real CRLF file | Controls: one real CRLF file and one without CR [confirmed] |

**The whole chain began with a checker that was wrong in both directions.** It said "there are CRs" every time, so converting became a ritual. Checked again after converting, it gave another answer (because the command or the file had changed), and that looked like "the conversion worked".

This is the third local occurrence of G0001 / L0005: when something says it is broken, first suspect the check. The difference is that **nobody noticed this one; mining dug it up**. A hundred repetitions rose to the surface before anyone asked why.

## Why it happened

A ritual is too cheap for anyone to question; one `sed` takes less than a second. But it happens every time, and every time it carries a false view of the world ("the tools on this machine produce CRLF"). That view affects other judgements, for example by mixing this up with the PowerShell encoding problem in L0004.

## Next time

1. **Every repeated action has a belief behind it. First write the belief as a sentence that can be verified.** "The Write tool produces CRLF" can be. "This is safer" cannot.
2. **Verify with a different method than before, and with controls.** Running the same checker again only gives the same error. One known yes and one known no: the method counts only if it gets both right.
3. **To count CRs on this machine:** read bytes in Python, or use `git ls-files --eol` or `xxd`. **Do not use `grep`.**
4. **When a belief is disproved, stop the action and leave a record.** Otherwise the next session learns it again from the same broken checker.

## Invalid when

- `eol=lf` is removed from `.gitattributes`: the third row no longer holds and must be rechecked.
- The machine or Git version changes: compare `grep` again. The conclusion here holds only for this Git for Windows.
