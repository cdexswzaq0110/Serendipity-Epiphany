#!/usr/bin/env python3
"""Self-model: what this setup can do, what has been verified, and what it cannot do.

**The model is generated from source, not written by hand.** A hand-written self-description drifts: a skill is
added and nobody updates it, or a hook is deleted and the text still claims it. Reading frontmatter, settings.json,
ABLATION.md and eval coverage directly drifts less, **but generated output has been wrong too** (the number of
global lessons, the number of hooks, path-scoped rules counted as always-on; docs/lessons/0010). So the self-test
compares it with independent sources.

Three questions, each of which must have an answer:
  1. What can I do?                 -> skills / agents / hooks
  2. Which of it is verified?       -> eval coverage, ablation records, hook self-test
  3. What can I not do?             -> known gaps + things this layer structurally cannot do

Usage:
    python .claude/tools/capabilities.py            # summary for people
    python .claude/tools/capabilities.py --json     # full model for machines
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parents[2]
CLAUDE = ROOT / ".claude"
GLOBAL_HOME = Path(os.environ.get("SERENDIPITY_HOME",
                                  Path.home() / ".claude" / "serendipity"))

# Structurally impossible here: not "not done yet", but beyond this layer. Hard-coded because source cannot reveal it.
CANNOT_DO = [
    ("Change the abilities or weights of the model itself", "this is a configuration layer; it changes what the model reads, not what the model is"),
    ("Run autonomously for a long time without supervision", "deliberately not done: it conflicts with 'a person's decision is a global lock', see DESIGN_RATIONALE"),
    ("Predict the outside world", "there is no simulation environment; thinking through consequences depends on the model"),
    ("Guarantee correct work in an unfamiliar field", "se-acquire gives a procedure, not a guarantee; results still need verification"),
]


def _frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    if not m:
        return out
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.split("#")[0].strip()
    return out


def _eval_coverage() -> dict:
    """Reuse the coverage verdict in run_eval.py instead of writing another one."""
    p = ROOT / "docs" / "eval" / "run_eval.py"
    if not p.exists():
        return {}
    spec = importlib.util.spec_from_file_location("run_eval", p)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        return mod.coverage(mod.load_cases())
    except Exception:
        return {}


def skills() -> list[dict]:
    cov = _eval_coverage()
    out = []
    for d in sorted((CLAUDE / "skills").glob("*/SKILL.md")):
        fm = _frontmatter(d.read_text(encoding="utf-8"))
        name = fm.get("name", d.parent.name)
        desc = fm.get("description", "")
        out.append({
            "name": name,
            "summary": re.split(r"(?<=[.。])\s*|——", desc)[0].rstrip(".。")[:90],
            "lines": len(d.read_text(encoding="utf-8").splitlines()),
            "has_references": (d.parent / "references").is_dir(),
            "trigger_eval": cov.get(name, {}).get("verdict", "no_cases"),
        })
    return out


def candidates() -> list[str]:
    d = CLAUDE / "skill-candidates"
    return sorted(p.parent.name for p in d.glob("*/SKILL.md")) if d.is_dir() else []


def agents() -> list[str]:
    return sorted(p.stem for p in (CLAUDE / "agents").glob("*.md"))


def hooks() -> list[dict]:
    try:
        cfg = json.loads((CLAUDE / "settings.json").read_text(encoding="utf-8"))
    except Exception:
        return []
    by_script = {}  # one script on several events is still one hook (checkpoint.py is on six)
    for event, groups in cfg.get("hooks", {}).items():
        for g in groups:
            for h in g.get("hooks", []):
                m = re.search(r"hooks/([\w-]+\.py)", h.get("command", ""))
                if not m:
                    continue
                entry = by_script.setdefault(m.group(1), {"script": m.group(1), "events": [], "mode": "?"})
                if event not in entry["events"]:
                    entry["events"].append(event)
    for entry in by_script.values():
        script = CLAUDE / "hooks" / entry["script"]
        if script.exists():
            mm = re.search(r'(?:^|;)\s*DEFAULT_MODE\s*=\s*["\'](\w+)["\']', script.read_text(encoding="utf-8"), re.M)
            entry["mode"] = mm.group(1) if mm else "always"
    return list(by_script.values())


def _scoped(text: str) -> bool:
    """A rule with paths: in its frontmatter loads only when a matching file is read, so it is not always-on."""
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    return bool(m and re.search(r"^paths:", m.group(1), re.M))


def resident_lines() -> int:
    files = [ROOT / "CLAUDE.md", CLAUDE / "CLAUDE.md", *sorted((CLAUDE / "rules").glob("*.md"))]
    texts = [f.read_text(encoding="utf-8") for f in files if f.exists()]
    return sum(len(t.splitlines()) for t in texts if not _scoped(t))


def scoped_lines() -> int:
    texts = [f.read_text(encoding="utf-8") for f in sorted((CLAUDE / "rules").glob("*.md"))]
    return sum(len(t.splitlines()) for t in texts if _scoped(t))


def lessons() -> dict:
    proj = sorted((ROOT / "docs" / "lessons").glob("[0-9]*.md"))
    fms = [_frontmatter(p.read_text(encoding="utf-8")) for p in proj]
    glob_dir = GLOBAL_HOME / "lessons"
    glob_n = len(list(glob_dir.glob("G[0-9]*.md"))) if glob_dir.is_dir() else 0  # lessons.py writes G0001-*.md
    return {
        "project": len(proj),
        "promoted": sum(1 for f in fms if f.get("outcome") == "promoted"),
        "validated": sum(1 for f in fms if f.get("validated")),
        "total_hits": sum(int(f.get("hits") or 0) for f in fms),
        "global": glob_n,
        "global_home": str(glob_dir),
    }


def known_gaps() -> list[str]:
    """Read known weaknesses from the ⚠ / "not registered" rows in ABLATION.md and from eval coverage."""
    gaps = []
    ab = CLAUDE / "ABLATION.md"
    if ab.exists():
        for line in ab.read_text(encoding="utf-8").splitlines():
            if line.startswith("| `") and ("⚠" in line or "not registered" in line.lower()):
                gaps.append("Always-on rule without evidence: " + line.split("|")[1].strip())
    cov = _eval_coverage()
    unmeasured = [k for k, v in cov.items() if not v.get("sufficient")]
    if unmeasured:
        gaps.append(f"Not enough skill trigger evaluation: {len(unmeasured)}/{len(cov)} unmeasured")
    # Report the two learning loops separately. An older version reported only when total hits were 0, so the gap
    # vanished from the self-model once hits reached 3, although promotions and candidates were still 0
    # (found 2026-09-24). Look at what came out, not at whether something was touched.
    ls = lessons()
    if ls["project"] and ls["promoted"] == 0:
        gaps.append(f"The learn-from-experience loop has not produced a promotion yet: {ls['project']} lessons, "
                    f"{ls['total_hits']} hits, {ls['validated']} validated, 0 promoted")
    if not candidates():
        gaps.append("The learn-a-new-skill loop has no throughput: 0 candidate skills (the entry point is tools/mine.py)")
    return gaps


def model() -> dict:
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT),
                         capture_output=True, text=True).stdout.strip() or "unknown"
    return {
        "commit": sha,
        "can_do": {"skills": skills(), "skill_candidates": candidates(),
                   "agents": agents(), "hooks": hooks()},
        "verified": {"resident_lines": resident_lines(), "scoped_lines": scoped_lines(), "lessons": lessons()},
        "known_gaps": known_gaps(),
        "cannot_do": [{"what": w, "why": y} for w, y in CANNOT_DO],
    }


def summary(m: dict) -> str:
    cd, vf = m["can_do"], m["verified"]
    sk = cd["skills"]
    measured = sum(1 for s in sk if s["trigger_eval"] == "measurable")
    L = [f"# Self-model (commit {m['commit']}, generated from source)", ""]
    L.append(f"## What I can do")
    L.append(f"- {len(sk)} skills, {len(cd['agents'])} agents, "
             f"{len(cd['hooks'])} hooks, {len(cd['skill_candidates'])} candidate skills (unverified, never loaded automatically)")
    L.append(f"- Always-on rules: {vf['resident_lines']} lines (plus {vf['scoped_lines']} path-scoped lines, loaded only when the setup itself is edited)")
    L.append("")
    L.append("## Which of it is verified")
    L.append(f"- Skill trigger routing: {measured}/{len(sk)} reach the coverage floor (the rest are unmeasured or have no cases)")
    hk = ", ".join(f"{h['script']}({h['mode']})" for h in cd["hooks"])
    L.append(f"- Deterministic gates: {hk}")
    ls = vf["lessons"]
    L.append(f"- Lessons: {ls['project']} in the project, {ls['global']} global, "
             f"{ls['validated']} validated, {ls['promoted']} promoted")
    L.append("")
    L.append("## Known gaps (read from ABLATION and eval, not self-assessed)")
    L += [f"- {g}" for g in m["known_gaps"]] or ["- (none)"]
    L.append("")
    L.append("## What this layer structurally cannot do")
    L += [f"- {c['what']}: {c['why']}" for c in m["cannot_do"]]
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    m = model()
    print(json.dumps(m, ensure_ascii=False, indent=2) if a.json else summary(m))
    return 0


if __name__ == "__main__":
    sys.exit(main())
