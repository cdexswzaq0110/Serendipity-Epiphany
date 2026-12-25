---
id: L0004
date: 2026-09-03
outcome: useful
tags: [windows, powershell, encoding, tool choice]
anchors:
  - .claude/rules/git-workflow.md
supersedes:
source: self-observed   # self-observed | user-stated | external
hits: 0
---

# Do not read or write source files with PowerShell: it destroys non-ASCII content irreversibly

## When this applies

On Windows, you want to change one line in a source file that contains Chinese (or any non-ASCII text), and PowerShell happens to be at hand.

## Lesson

**This line destroys the file:**

```powershell
(Get-Content file.py -Raw) -replace 'old', 'new' | Set-Content -Encoding utf8 file.py
```

Three things really happened:

1. `Get-Content` read the UTF-8 bytes with the system's ANSI code page (cp950 on this machine), and the Chinese became mojibake
2. `Set-Content -Encoding utf8` encoded the mojibake again, which is **double encoding**
3. It also added a BOM and swallowed a newline somewhere, so Python failed with `IndentationError`

**And it is irreversible.** I tried reversing it through cp950, big5, mbcs, cp437, cp1252 and latin1, and all six failed. Characters had been replaced with private use code points (such as U+F387) and the original bytes were gone. The file had to be rewritten.

## Why it happened

PowerShell is the primary shell in this harness, so it was the natural choice for a one-line edit. And it **looked successful**: no error, no warning, the file still there, a normal size. It failed only on the next run, and the message (`IndentationError`) said nothing about the real cause.

**This is the same kind of failure as L0002.** The default failure is silent, the error appears much later, and its shape has nothing to do with the cause.

## Next time

**Always change source files with the Edit or Write tool, or with Bash (`sed -i`, a heredoc plus Python).** Use PowerShell only for what it is good at: `Get-Command`, querying services, Windows-only APIs.

Three concrete rules:

1. The file contains non-ASCII: **never** read or write its content with PowerShell.
2. You must process text in PowerShell: specify `-Encoding utf8` **on the reading side** (`Get-Content -Encoding utf8`), not only on the writing side. Setting only the writing side is the most common mistake.
3. **Before touching any file, confirm that it is under version control.** It had to be rewritten this time because the new project had not run `git init`. `git checkout -- file` takes three seconds.

## Invalid when

- PowerShell 7+ defaults to UTF-8 (a change to `$PSDefaultParameterValues` or the `-Encoding` default): recheck the mechanism in points 1 and 2. Point 3 always holds.
- The system code page is changed to UTF-8 (the Windows option "Beta: Use Unicode UTF-8"): the mojibake in point 1 no longer happens, but that is a machine setting and not a portable assumption.
