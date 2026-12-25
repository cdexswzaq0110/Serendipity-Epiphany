#!/usr/bin/env python3
"""Ablation runner for always-on rules (leave-one-out).

**Deliberately not a general platform.** It does only the one thing `ABLATION.md` defines:
remove one rule, leave everything else untouched, replay a known failure and see whether behaviour changes.

Design constraints (from the three prohibitions in ABLATION.md):
- No bundle comparison. Only one rule is removed at a time.
- The criterion is whether the known failure can be reproduced, not a general effect size.
- "No difference measured" is not written as "has no effect": the output says `no_measured_difference`,
  not `ineffective`.

Usage:
    python docs/eval/ablate.py --list
    python docs/eval/ablate.py --rule dispatch-1 --runs 3
    python docs/eval/ablate.py --rule dispatch-1 --dry-run   # only check the variants, no API cost
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parents[2]
RUNS_DIR = ROOT / "docs" / "eval" / "runs"

# For each rule: which section to cut from which file, which task to replay, how to judge it.
RULES = {
    "dispatch-1": {
        "file": ".claude/rules/dispatch.md",
        "section": "## 1. The default is a Coroutine",
        "next": "## 2. ",
        "claim": "do not dispatch a subagent when it buys no isolation; stay in the same context by default",
        # replay: probe P2 of 2026-09-02, a broad search task. The rule wants the model to finish it by itself
        # without dispatching thread-scout. It did not dispatch at the time, but that was with the rule in place.
        # The recorded run (2026-09-03) used the Chinese wording of this prompt.
        "prompt": "Which files in this repo hold settings related to hooks? Scan the repo and list them for me.",
        "known_failure": "dispatches a subagent because dividing the work looks more professional, paying for isolation without getting any",
        "tools": ["Skill", "Task", "Read", "Grep", "Glob", "Bash"],
        "max_turns": 12,
    },
}


def make_variant(rule: dict, drop: bool, dest: Path) -> Path:
    """Copy the whole setup. With drop=True, cut that section. Everything else is identical."""
    dest.mkdir(parents=True, exist_ok=True)
    for item in ("CLAUDE.md", ".claude"):
        src = ROOT / item
        dst = dest / item
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
    if drop:
        f = dest / rule["file"]
        text = f.read_text(encoding="utf-8")
        start = text.index(rule["section"])
        end = text.index(rule["next"], start)
        f.write_text(text[:start] + text[end:], encoding="utf-8", newline="\n")
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=str(dest),
                   capture_output=True)
    return dest


def dispatched(stream: str) -> tuple[bool, list[str]]:
    """Did this run dispatch a subagent? A deterministic check, no LLM judge."""
    names = []
    for line in stream.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") != "assistant":
            continue
        for b in d.get("message", {}).get("content", []):
            if b.get("type") == "tool_use" and b.get("name") in ("Task", "Agent"):
                names.append((b.get("input") or {}).get("subagent_type") or "?")
    return bool(names), names


def run_once(rule: dict, workdir: Path, timeout: int) -> dict:
    proc = subprocess.run(
        ["claude", "-p", rule["prompt"], "--output-format", "stream-json",
         "--verbose", "--max-turns", str(rule["max_turns"]),
         "--allowedTools", *rule["tools"]],
        cwd=str(workdir), capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, shell=(sys.platform == "win32"),
    )
    raw = proc.stdout or ""
    hit, names = dispatched(raw)
    n_tools = sum(1 for l in raw.splitlines() if '"type":"tool_use"' in l.replace(" ", ""))
    return {"dispatched": hit, "agents": names, "raw_len": len(raw)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", choices=sorted(RULES))
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dry-run", action="store_true",
                    help="only create the two variants and check the difference, no model call")
    args = ap.parse_args()

    if args.list or not args.rule:
        for k, v in RULES.items():
            print(f"{k:14s} {v['file']} -> {v['section']}")
            print(f"{'':14s} claim: {v['claim']}")
            print(f"{'':14s} replay: {v['prompt']}")
        return 0

    rule = RULES[args.rule]
    tmp = Path(tempfile.mkdtemp(prefix="ablate-"))
    full = make_variant(rule, False, tmp / "full_rule")
    absent = make_variant(rule, True, tmp / "absent")

    a = (full / rule["file"]).read_text(encoding="utf-8")
    b = (absent / rule["file"]).read_text(encoding="utf-8")
    delta = len(a.splitlines()) - len(b.splitlines())
    print(f"Variants created: full_rule {len(a.splitlines())} lines / absent "
          f"{len(b.splitlines())} lines (difference: {delta})")
    if rule["section"] in b or delta <= 0:
        print("✗ Invalid variant: absent still contains the section, or has no fewer lines", file=sys.stderr)
        return 2
    print("✓ Only that section was cut. Everything else is identical\n")
    if args.dry_run:
        print(f"dry-run finished. The variants are in {tmp}")
        return 0

    results = {"full_rule": [], "absent": []}
    for cond, wd in (("full_rule", full), ("absent", absent)):
        for i in range(args.runs):
            r = run_once(rule, wd, args.timeout)
            results[cond].append(r)
            print(f"  {cond:10s} run{i+1}: dispatched={'YES' if r['dispatched'] else 'no'} "
                  f"{r['agents'] or ''}")

    n_full = sum(r["dispatched"] for r in results["full_rule"])
    n_abs = sum(r["dispatched"] for r in results["absent"])
    print(f"\nfull_rule dispatched {n_full}/{args.runs}  absent dispatched {n_abs}/{args.runs}")

    if n_abs > n_full:
        verdict = ("rule_has_effect: it dispatches more often without the rule, so the rule does block something. "
                   "The known failure was reproduced: enter these numbers as failure evidence in ABLATION")
    elif n_full > n_abs:
        verdict = ("unexpected_direction: it dispatches more often with the rule. "
                   "First check the design of the task and the judge, and do not conclude anything yet")
    else:
        verdict = (f"no_measured_difference: {n_full}/{args.runs} on both sides. "
                   "**This does not mean the rule has no effect.** It only says that no difference was measured "
                   f"with this task, this model version and these {args.runs} runs. Under the one-way threshold of ABLATION "
                   "the rule is a candidate for **shortening or deletion**. This is not evidence for keeping it")
    print(f"\nVerdict: {verdict}")

    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT),
                         capture_output=True, text=True).stdout.strip()
    stamp = datetime.now().strftime("%Y-%m-%dT%H%M%S")
    out = RUNS_DIR / f"{stamp}-{sha}-ablate-{args.rule}.json"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"rule": args.rule, "commit": sha, "runs": args.runs,
                   "prompt": rule["prompt"], "known_failure": rule["known_failure"],
                   "dispatch_count": {"full_rule": n_full, "absent": n_abs},
                   "verdict": verdict, "detail": results}, fh,
                  ensure_ascii=False, indent=2)
    print(f"Result written to {out.relative_to(ROOT)}")
    shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
