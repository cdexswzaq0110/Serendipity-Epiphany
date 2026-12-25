#!/usr/bin/env python3
"""The gate that promotes a candidate skill to a real one: the SOLIDIFY gate for learning new skills.

**Candidate skills live in `.claude/skill-candidates/`, and Claude Code does not load them automatically.**
This is deliberate. A method that is not verified yet should not start to affect routing without anyone noticing.
Generating a skill and loading it at once is a half-finished design: an attached knowledge base with no
verification loop.

Four gates, matching the four GEP gates in se-epiphany:

  SCAN      SKILL.md exists, name matches the directory, description states when to trigger
  VALIDATE  validated in the frontmatter has a value: the method was **really used and worked**, and you can say where
  MUTATE    evals/trigger-cases.md has at least 3 positive cases from **independent sources** (session-trace /
            user-prompt). Cases written from the description do not count, because they cannot fail
  SOLIDIFY  the name does not collide with an existing skill; only then is it moved into skills/ and added to INDEX

Usage:
    python .claude/tools/promote_skill.py <candidate> --dry-run   # check only
    python .claude/tools/promote_skill.py <candidate>             # check and promote
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parents[2]
CAND = ROOT / ".claude" / "skill-candidates"
# Serendipity itself: write to canonical skills/extended/, then sync. A project set up by /se-bootstrap has only .claude/, so write to .claude/skills/
CANONICAL = (ROOT / "skills" / "INDEX.md").is_file() and (ROOT / "scripts" / "sync_skills.py").is_file()
SKILLS = ROOT / "skills" / "extended" if CANONICAL else ROOT / ".claude" / "skills"
INDEX = ROOT / "skills" / "INDEX.md" if CANONICAL else ROOT / ".claude" / "skills" / "INDEX.md"
INSTALLED = ROOT / ".claude" / "skills"
INDEPENDENT = {"session-trace", "user-prompt"}
FLOOR = 3


def _frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.split("#")[0].strip()
    return out


def independent_positives(cases_md: Path) -> tuple[int, int]:
    """Return (positive cases from independent sources, all cases). Column 2 is the wording, the last column the source.

    One sentence that appears three times is still one case: count only **different wordings**. mine.py finds many
    exact repeats, and without this, pasting one sentence three times would pass the gate."""
    if not cases_md.exists():
        return 0, 0
    total, seen = 0, set()
    for line in cases_md.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^[A-Z]?\d+$", cells[0]):
            continue
        total += 1
        if re.sub(r"[`\s]", "", cells[-1]) in INDEPENDENT:
            seen.add(" ".join(cells[1].lower().split()))
    return len(seen), total


def gates(name: str) -> list[str]:
    d = CAND / name
    why = []
    sk = d / "SKILL.md"
    if not sk.exists():
        return [f"SCAN: {sk} does not exist"]
    fm = _frontmatter(sk.read_text(encoding="utf-8"))
    if fm.get("name") != name:
        why.append(f"SCAN: frontmatter name='{fm.get('name')}' does not match the directory '{name}'")
    if len(fm.get("description", "")) < 20:
        why.append("SCAN: description is too short. A skill that does not say when to trigger cannot be routed correctly")
    if not fm.get("validated"):
        why.append("VALIDATE: validated is empty. Was this method really used, and did it work? Say when and where")
    indep, total = independent_positives(d / "evals" / "trigger-cases.md")
    if indep < FLOOR:
        why.append(f"MUTATE: {indep}/{FLOOR} positive cases from independent sources ({total} in total). "
                   "Cases written from the description do not count; take them from real sessions or the user's own words")
    if (SKILLS / name).exists():
        why.append(f"SOLIDIFY: skills/{name} already exists, so the name collides")
    return why


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list or not a.name:
        found = sorted(p.parent.name for p in CAND.glob("*/SKILL.md")) if CAND.is_dir() else []
        if not found:
            print("(no candidate skills at the moment)")
        for n in found:
            w = gates(n)
            print(f"{n:28s} {'✓ can be promoted' if not w else f'✗ {len(w)} gate checks failed'}")
        return 0

    why = gates(a.name)
    if why:
        print(f"✗ {a.name} may not be promoted to a real skill:", file=sys.stderr)
        for w in why:
            print(f"  - {w}", file=sys.stderr)
        return 2
    if a.dry_run:
        print(f"✓ {a.name} passes all four gates (dry run, nothing moved)")
        return 0

    target = SKILLS / a.name
    before_index = INDEX.read_bytes()
    try:
        shutil.copytree(CAND / a.name, target)
        fm = _frontmatter((target / "SKILL.md").read_text(encoding="utf-8"))
        summary = re.split(r"(?<=[.。])\s*|——", fm["description"])[0].rstrip(".。")[:90]
        with open(INDEX, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(f"\n| {summary} | `{a.name}` | Learned through se-acquire, promoted by promote_skill.py |\n")
        if not CANONICAL:
            shutil.rmtree(CAND / a.name)
            print(f"✓ {a.name} promoted: .claude/skills/{a.name}/, and added to INDEX.md")
            print("  Next: git commit. check_router.py checks once more that INDEX matches the directories")
            return 0
        with tempfile.TemporaryDirectory(prefix="se-promote-") as tmp:
            bundle = Path(tmp) / "bundle"
            sys.path.insert(0, str(ROOT / "scripts"))
            import sync_skills
            sync_skills.build(ROOT / "skills", bundle, ROOT)
            problems = sync_skills.validate(bundle)
            if problems:
                raise RuntimeError("the temporary bundle failed verification: " + "; ".join(problems))
            sync_skills.install(bundle, INSTALLED, "flat")
        shutil.rmtree(CAND / a.name)
    except Exception as error:
        if target.exists():
            shutil.rmtree(target)
        INDEX.write_bytes(before_index)
        print(f"✗ Promotion failed and the canonical source was rolled back: {error}", file=sys.stderr)
        return 2
    print(f"✓ {a.name} promoted: skills/extended/{a.name}/, and the flat projection was installed")
    print("  Next: git commit. check_router.py checks once more that INDEX matches the directories")
    return 0


if __name__ == "__main__":
    sys.exit(main())
