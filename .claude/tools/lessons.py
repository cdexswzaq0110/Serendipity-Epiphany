#!/usr/bin/env python3
"""Cross-project lesson ledger: what one project learns, another can use.

**This is transfer, the core of being general.** Without it, every new project starts learning from zero. In
September 2026 the reality was 7 lessons in Serendipity, 2 in churn-guard, and 0 references between them.

Location: `$SERENDIPITY_HOME/lessons/` (default `~/.claude/serendipity/lessons/`).
It is a git repo of its own: global memory without version control has no provenance and no rollback.

**The bar here is higher than for an always-on rule,** because the blast radius differs. A bad lesson in a project
pollutes one project; a bad global lesson pollutes **every** project. Three gates:

  1. source may not be external            an outside claim has no local evidence of failure
  2. seen_in has at least two projects     a natural cross-project VALIDATE, much stronger than hits in one repo
  3. generalizes_to must have a value      what is published is the class, not one project's instance

Usage:
    python .claude/tools/lessons.py init
    python .claude/tools/lessons.py list [--tag keyword]
    python .claude/tools/lessons.py promote docs/lessons/0005-x.md \\
        --seen-in "project A" --seen-in "project B" --evidence "what happened on each side, specifically"
    python .claude/tools/lessons.py check
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOME = Path(os.environ.get("SERENDIPITY_HOME", Path.home() / ".claude" / "serendipity"))
STORE = HOME / "lessons"
INDEX = STORE / "INDEX.md"
ALLOWED = {"self-observed", "user-stated"}

INDEX_HEAD = """# Global Lesson Ledger

**Long-term memory across projects. One line per lesson; the content is in its own file.**

To be published: source is not external, seen_in has at least two different projects, generalizes_to has a value.
Maintained by `.claude/tools/lessons.py`. This directory is its own git repo; use `git log` for provenance and rollback.

| ID | In one sentence | Class | seen_in |
|---|---|---|---|
"""


def _git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(STORE), capture_output=True, text=True)


def _split(text: str) -> tuple[dict, str, str]:
    """Return (fields, raw frontmatter, body)."""
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        return {}, "", text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.split("#")[0].strip()
    return fm, m.group(1), m.group(2)


def _title(body: str) -> str:
    m = re.search(r"^# (.+)$", body, re.M)
    return m.group(1).strip() if m else "(untitled)"


def cmd_init(_a) -> int:
    STORE.mkdir(parents=True, exist_ok=True)
    if not INDEX.exists():
        INDEX.write_text(INDEX_HEAD, encoding="utf-8", newline="\n")
    if not (STORE / ".git").exists():
        _git("init", "-q", "-b", "main")
        _git("add", "-A")
        _git("-c", "user.name=serendipity", "-c", "user.email=serendipity@local",
             "commit", "-q", "-m", "init: global lesson ledger")
    print(f"Ledger location: {STORE}")
    return 0


def cmd_list(a) -> int:
    if not INDEX.exists():
        print("The global ledger does not exist yet. Run `lessons.py init` first.")
        return 0
    rows = [l for l in INDEX.read_text(encoding="utf-8").splitlines() if l.startswith("| [G")]
    if a.tag:
        rows = [r for r in rows if a.tag.lower() in r.lower()]
    print("\n".join(rows) if rows else "(no matching global lesson)")
    return 0


def gate(fm: dict, seen_in: list[str]) -> list[str]:
    """The three gates. Return the reasons it failed; an empty list means it passed."""
    why = []
    src = fm.get("source", "")
    if src not in ALLOWED:
        why.append(f"source='{src or '(empty)'}': only {sorted(ALLOWED)} are accepted. An outside claim has no local evidence of failure")
    distinct = sorted({s.strip() for s in seen_in if s.strip()})
    if len(distinct) < 2:
        why.append(f"seen_in has only {len(distinct)} project(s) {distinct}: it must have been hit independently in at least two different projects")
    if not fm.get("generalizes_to"):
        why.append("generalizes_to is empty: what is published is the class, not one project's instance")
    return why


def cmd_promote(a) -> int:
    src = Path(a.lesson)
    if not src.exists():
        print(f"Cannot find {src}", file=sys.stderr)
        return 2
    fm, raw, body = _split(src.read_text(encoding="utf-8"))
    why = gate(fm, a.seen_in)
    if why:
        print("✗ May not be published to the global ledger:", file=sys.stderr)
        for w in why:
            print(f"  - {w}", file=sys.stderr)
        return 2
    if not STORE.exists():
        cmd_init(a)

    slug = re.sub(r"^\d+-", "", src.stem)
    if any(slug in p.name for p in STORE.glob("G[0-9]*.md")):
        print(f"✗ Already published ({slug})", file=sys.stderr)
        return 2

    n = len(list(STORE.glob("G[0-9]*.md"))) + 1
    gid = f"G{n:04d}"
    seen = sorted({s.strip() for s in a.seen_in if s.strip()})
    extra = (f"global_id: {gid}\norigin: {src.as_posix()}\npromoted_at: {date.today()}\n"
             "seen_in:\n" + "".join(f"  - {s}\n" for s in seen))
    evidence = f"\n## Cross-project evidence (basis for publishing)\n\n{a.evidence}\n" if a.evidence else ""
    out = STORE / f"{gid}-{slug}.md"
    out.write_text(f"---\n{raw}\n{extra}---\n{body.rstrip()}\n{evidence}",
                   encoding="utf-8", newline="\n")

    with open(INDEX, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"| [{gid}]({out.name}) | {_title(body)} | {fm['generalizes_to'][:40]} "
                 f"| {', '.join(seen)} |\n")

    _git("add", "-A")
    _git("-c", "user.name=serendipity", "-c", "user.email=serendipity@local",
         "commit", "-q", "-m", f"promote {gid}: {slug} (seen_in: {', '.join(seen)})")
    print(f"✓ Published {gid}: {out}")
    return 0


def cmd_check(_a) -> int:
    if not STORE.exists():
        print("The global ledger does not exist (init has not run), so there is nothing to check")
        return 0
    problems = []
    index_text = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    for p in sorted(STORE.glob("G[0-9]*.md")):
        fm, raw, _ = _split(p.read_text(encoding="utf-8"))
        seen = re.findall(r"^\s+- (.+)$", raw.split("seen_in:", 1)[1], re.M) if "seen_in:" in raw else []
        for w in gate(fm, seen):
            problems.append(f"{p.name}: {w}")
        if p.name not in index_text:
            problems.append(f"{p.name}: the file exists but is not listed in INDEX")
    for name in re.findall(r"\((G[0-9][\w-]*\.md)\)", index_text):
        if not (STORE / name).exists():
            problems.append(f"INDEX points to {name}, which does not exist")
    if problems:
        print("✗ The global ledger check failed:", file=sys.stderr)
        for w in problems:
            print(f"  - {w}", file=sys.stderr)
        return 2
    print(f"✓ The global ledger is consistent: {len(list(STORE.glob('G[0-9]*.md')))} lessons")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    pl = sub.add_parser("list")
    pl.add_argument("--tag")
    pp = sub.add_parser("promote")
    pp.add_argument("lesson")
    pp.add_argument("--seen-in", action="append", default=[])
    pp.add_argument("--evidence", default="")
    sub.add_parser("check")
    a = ap.parse_args()
    return {"init": cmd_init, "list": cmd_list, "promote": cmd_promote,
            "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
