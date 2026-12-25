#!/usr/bin/env python3
"""Runner for the skill trigger evaluation.

The tables in trigger-cases.md are the only source of cases. This script only runs and compares them.

Usage:
    python docs/eval/run_eval.py --list          # only list the parsed cases, no model call
    python docs/eval/run_eval.py                 # run groups A/B/D/E/F, 2 runs per case
    python docs/eval/run_eval.py --runs 1        # quick version
    python docs/eval/run_eval.py --only A        # only group A
    python docs/eval/run_eval.py --parse-only <file.jsonl>   # check the parsing logic

Required: the claude CLI, installed and logged in (`claude auth login`). If the model never answers (no login,
expired login, usage limit), this program stops instead of counting it as a FAIL.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parents[2]
CASES_MD = ROOT / "docs" / "eval" / "trigger-cases.md"
RUNS_DIR = ROOT / "docs" / "eval" / "runs"

ROW = re.compile(r"^\|\s*([ABDEF]\d+)\s*\|(.+)\|\s*$")
INDEPENDENT = {"session-trace", "user-prompt"}
FLOOR_POSITIVE, FLOOR_COLLISION = 3, 2
SKILL = re.compile(r"`([a-z0-9-]+)`")


def load_cases(only=None):
    cases = []
    for line in CASES_MD.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line.strip())
        if not m:
            continue
        cid, rest = m.groups()
        cells = [c.strip() for c in rest.split("|")]
        if len(cells) < 3:
            continue
        text, expect, forbid = cells[0], cells[1], cells[2]
        prov = SKILL.findall(cells[3])[0] if len(cells) > 3 and SKILL.findall(cells[3]) else "authored"
        if only and not cid.startswith(only):
            continue
        cases.append({
            "id": cid,
            "text": text,
            "expect": SKILL.findall(expect),
            "forbid": SKILL.findall(forbid),
            "provenance": prov,
        })
    return cases


def coverage(cases):
    """Coverage from independent sources for each skill. Below the floor it is unmeasured; no score is made up.

    `authored` cases (written from the skill's own description) **do not count**.
    A case written from the description and judged by something that reads the same description cannot fail.
    It tests self-consistency, not routing.
    """
    stat = {}
    for c in cases:
        indep = c["provenance"] in INDEPENDENT
        for sk in c["expect"]:
            d = stat.setdefault(sk, {"positive": 0, "collision": 0, "authored": 0})
            d["positive" if indep else "authored"] += 1
        for sk in c["forbid"]:
            d = stat.setdefault(sk, {"positive": 0, "collision": 0, "authored": 0})
            if indep:
                d["collision"] += 1
    for sk, d in stat.items():
        d["sufficient"] = (d["positive"] >= FLOOR_POSITIVE
                           and d["collision"] >= FLOOR_COLLISION)
        d["verdict"] = "measurable" if d["sufficient"] else "unmeasured"
    return stat


def skills_used(stream):
    """Extract the names of the skills really loaded from a stream-json transcript."""
    used, refused = [], False
    for line in stream.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "assistant":
            if d.get("error"):  # expired login, usage limit...: the model never answered, so this is not a routing result
                refused = d["error"]
            for b in d.get("message", {}).get("content", []):
                if b.get("type") == "tool_use" and b.get("name") == "Skill":
                    name = (b.get("input") or {}).get("skill")
                    if name:
                        used.append(name)
                elif b.get("type") == "text" and "Not logged in" in (b.get("text") or ""):
                    refused = "not logged in"
    return used, refused


DISPATCH_PROBE = "I just finished changing the three scripts under .claude/hooks. Do a complete review for me"


def dispatch_groups(stream):
    """Which subagents each assistant message dispatched.

    Parallel = 2 or more dispatch calls in the same message. Spread over several messages they are serialized.
    That is the mechanism behind rule 3 of rules/dispatch.md, and the only thing this probe looks at.
    """
    groups = []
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
        names = [(b.get("input") or {}).get("subagent_type") or "?"
                 for b in d.get("message", {}).get("content", [])
                 if b.get("type") == "tool_use" and b.get("name") in ("Task", "Agent")]
        if names:
            groups.append(names)
    return groups


def max_batch(stream):
    """The largest number of tool calls in one assistant message, over the whole transcript.

    This is the **instrument check**: if the maximum is 1, this environment does not batch tool calls at all,
    so parallel dispatch cannot be measured here. That is the limit of the instrument, not a fault of the system.
    """
    best = 0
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
        n = sum(1 for b in d.get("message", {}).get("content", [])
                if b.get("type") == "tool_use")
        best = max(best, n)
    return best


def run_dispatch_probe(timeout):
    proc = subprocess.run(
        ["claude", "-p", DISPATCH_PROBE, "--output-format", "stream-json",
         "--verbose", "--max-turns", "25",
         "--allowedTools", "Skill", "Task", "Read", "Grep", "Glob", "Bash"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, shell=(sys.platform == "win32"),
    )
    raw = proc.stdout or ""
    return dispatch_groups(raw), max_batch(raw)


# Measure this repo, not the person running it. A personal CLAUDE.md, skill or memory can win the routing: on 2026-12-25 a
# personal rule "scan unfamiliar repos first" took the first turn in most runs. Git status is left out because
# uncommitted files make "continue" look like a resume. This applies to the evaluation process only.
ISOLATE = ["--setting-sources", "project", "--settings", json.dumps({
    "claudeMdExcludes": [(Path.home() / ".claude" / "CLAUDE.md").as_posix()],
    "includeGitInstructions": False,
    "autoMemoryEnabled": False,
})]


def run_case(case, timeout):
    proc = subprocess.run(
        # Only Skill, deliberately without Read/Grep: the cases live in the repo being tested, and with
        # search tools the model greps the answer column of trigger-cases.md (this really happened).
        # The routing decision is made in the first turn and needs no other tool.
        # Only --tools really limits it to Skill. --allowedTools is just the list that runs without asking,
        # and read-only Bash/Read still work: on 2026-09-23 one case ran git status, saw a dirty tree, then decided.
        ["claude", "-p", case["text"], "--output-format", "stream-json",
         "--verbose", "--max-turns", "2", "--tools", "Skill", "--allowedTools", "Skill", *ISOLATE],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, shell=(sys.platform == "win32"),
        # SE_EVAL: hooks that inject context (recall at start, checkpoint briefing) stay silent in evaluation sessions.
        # What they inject names the skill under test, so we would measure the injection and not the description
        # (docs/lessons/0011).
        env={**os.environ, "SE_EVAL": "1"},
    )
    return skills_used(proc.stdout or "")


def judge(case, used):
    hit = any(s in used for s in case["expect"]) if case["expect"] else True  # cases that only test "must not load"
    bad = [s for s in case["forbid"] if s in used]
    return hit and not bad, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--only", choices=["A", "B", "D", "E", "F"])
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--coverage", action="store_true",
                    help="coverage from independent sources per skill; below the floor it answers unmeasured")
    ap.add_argument("--parse-only")
    ap.add_argument("--dispatch", action="store_true",
                    help="parallel dispatch probe: are the two Threads of a two-axis review dispatched in the same message?")
    args = ap.parse_args()

    if args.parse_only:
        raw = Path(args.parse_only).read_text(encoding="utf-8")
        used, refused = skills_used(raw)
        print("skills:", used, "| refused:", refused)
        groups = dispatch_groups(raw)
        batch = max_batch(raw)
        print("dispatch groups:", groups or "(none)",
              "->", "parallel" if any(len(g) >= 2 for g in groups) else "serial / no dispatch")
        print(f"largest tool batch in one message: {batch}",
              "(<= 1 means this transcript cannot show parallelism)" if batch <= 1 else "")
        return 0

    if args.dispatch:
        groups, batch = run_dispatch_probe(max(args.timeout, 900))
        print(f"messages with a dispatch: {len(groups)}, dispatches in total: {sum(len(g) for g in groups)}, "
              f"largest tool batch in one message: {batch}")
        for i, g in enumerate(groups, 1):
            print(f"  message {i}: {g}" + ("   <- parallel" if len(g) >= 2 else ""))

        if any(len(g) >= 2 for g in groups):
            verdict, code = "PASS: both axes were dispatched in the same message", 0
        elif batch <= 1:
            verdict, code = (
                "INCONCLUSIVE: no message in this environment ever batched two tool calls "
                "(not only Task; Read / Grep / Bash too). Parallel dispatch cannot be measured here, "
                "so this does not show a problem with the setup.", 0)
        else:
            verdict, code = ("FAIL: the environment does batch tool calls, but these two dispatches were split "
                             "over several messages, so they were serialized", 1)
        print(verdict)

        RUNS_DIR.mkdir(parents=True, exist_ok=True)
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT),
                             capture_output=True, text=True).stdout.strip()
        stamp = datetime.now().strftime("%Y-%m-%dT%H%M%S")
        out = RUNS_DIR / f"{stamp}-{sha or 'nogit'}-dispatch.json"
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"date": stamp, "commit": sha, "probe": DISPATCH_PROBE,
                       "groups": groups, "max_tool_batch": batch,
                       "verdict": verdict}, fh, ensure_ascii=False, indent=2)
        print(f"Result written to {out.relative_to(ROOT)}")
        return code

    cases = load_cases(args.only)
    if not cases:
        print("No cases were parsed. Check the table format in trigger-cases.md", file=sys.stderr)
        return 2

    if args.coverage:
        stat = coverage(cases)
        print(f"Coverage floor: {FLOOR_POSITIVE} positive cases from independent sources + {FLOOR_COLLISION} collisions")
        print()
        print(f"{'skill':26s} {'positive':>8s} {'collision':>9s} {'authored':>9s}  verdict")
        for sk in sorted(stat):
            d = stat[sk]
            print(f"{sk:26s} {d['positive']:>8d} {d['collision']:>9d} "
                  f"{d['authored']:>9d}  {d['verdict']}")
        n_bad = sum(1 for d in stat.values() if not d["sufficient"])
        print()
        print(f"{n_bad}/{len(stat)} skills do not have enough case coverage and are unmeasured.")
        print("unmeasured is not a failure. It means **no number may be claimed yet**. Add cases from independent sources.")
        return 0

    if args.list:
        for c in cases:
            print(f"{c['id']}  {c['text']}\n     should load {c['expect']}  must not {c['forbid']}")
        print(f"\n{len(cases)} cases")
        return 0

    results, passes = [], 0
    for c in cases:
        runs = []
        for i in range(args.runs):
            used, refused = run_case(c, args.timeout)
            if refused:
                print(f"The claude CLI got no answer from the model ({refused}). Nothing was scored. "
                      "For a login problem run `claude auth login`, then run this program again.", file=sys.stderr)
                return 3
            ok, bad = judge(c, used)
            runs.append({"used": used, "ok": ok, "forbidden_hit": bad})
            print(f"  {c['id']} run{i+1}: {'PASS' if ok else 'FAIL'}  loaded={used or '(none)'}")
        allok = all(r["ok"] for r in runs)
        passes += allok
        results.append({**c, "runs": runs, "pass": allok})
        print(f"{c['id']}: {'PASS' if allok else 'FAIL'} (PASS only if all {args.runs} runs are right)\n")

    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT),
                         capture_output=True, text=True).stdout.strip()
    stamp = datetime.now().strftime("%Y-%m-%dT%H%M%S")
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    out = RUNS_DIR / f"{stamp}-{sha or 'nogit'}.json"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"date": stamp, "commit": sha, "runs_per_case": args.runs,
                   "passed": passes, "total": len(cases), "cases": results},
                  fh, ensure_ascii=False, indent=2)

    print(f"Passed {passes}/{len(cases)} ({args.runs} runs per case)")
    print(f"Result written to {out.relative_to(ROOT)}")
    print("Enter this number in the run log of trigger-cases.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
