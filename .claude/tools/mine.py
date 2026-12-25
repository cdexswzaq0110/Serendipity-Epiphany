#!/usr/bin/env python3
"""Experience mining: find what keeps repeating in session transcripts. The first step of the learning loop.

The mechanism for learning new skills (skill-candidates + promote_skill.py) existed, but up to 2026-09-24 it had
produced no candidate at all: the first step, noticing the repetition, depended on a person. The only time it ran end
to end (se-resume), somebody read the transcripts by hand and saw "Continue from where you left off." nine times.
This tool mechanizes that step.

Three veins:
  needs     what the user keeps saying             -> a routing gap / trigger cases for a new skill (source session-trace)
  failures  errors that are hit again and again    -> lesson candidates
  actions   what the agent keeps doing by hand     -> automation candidates, or superstition

**Mining produces candidates, not abilities.** Behind every repetition is a belief ("this has to be done"). Verify the
belief first, then go through the gates in promote_skill.py / se-epiphany. The very first run found a superstition:
CRLF normalization had been done by hand over a hundred times because of a checker that gives false alarms on this
machine (docs/lessons/0012).

Reads only **human sessions** (with a message whose origin.kind == "human"). A headless evaluation runs the same case
many times, and counting those would be false repetition.

Usage:
  python .claude/tools/mine.py                  report (this project's transcripts)
  python .claude/tools/mine.py --json
  python .claude/tools/mine.py seed <skill name> --from N1 --from N2 --from N3
      Write need N word for word as trigger cases for a candidate skill (with the session). Only different wordings
      count as different cases. Write the body of SKILL.md and validated yourself: that is judgement, not mining.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

CLAUDE = Path(__file__).resolve().parents[1]
MIN_NEED, MIN_FAIL, MIN_ACT, MIN_SESS = 3, 3, 10, 2
TRIVIAL = {"cd", "echo", "export", "printf", "true", "exit", "done", "fi", "do", "then", "else",
           "wait", "sleep", "set", "local", "return", "EOF", "PY", "---", "```"}
# read-only commands are not automation candidates: someone is supposed to look at the output and judge
READONLY = re.compile(r"^(tail|head|wc|cat|ls|grep|od|xxd|file|diff|column|sort|uniq|awk|cut|tr"
                      r"|sed -n|git (status|log|diff|show|branch|rev-parse|ls-files|ls-remote|fetch))\b")


def transcripts_dir(top):
    """Claude Code keeps transcripts in ~/.claude/projects/<project path with non-alphanumeric characters replaced by ->."""
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(top))


def project_root():
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")  # a local code page such as cp950 on Windows would garble a dash in the path
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except OSError:
        pass
    return os.getcwd()


# ---------- read transcripts ----------

def _text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(b.get("text", "") for b in content if isinstance(b, dict))
    return ""


def read_session(path):
    """Return (is it a human session, events in order). Events: ("prompt", wording, meta) / ("error", text) / ("tool", name, input)."""
    evs, human = [], False
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        if o.get("isSidechain"):
            continue
        t, c = o.get("type"), (o.get("message") or {}).get("content")
        if t == "user":
            if (o.get("origin") or {}).get("kind") == "human":
                human = True
            if isinstance(c, str):
                evs.append(("prompt", c, bool(o.get("isMeta"))))
            elif isinstance(c, list):
                for b in c:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "tool_result" and b.get("is_error"):
                        evs.append(("error", _text(b.get("content"))))
                    elif b.get("type") == "text":
                        evs.append(("prompt", b.get("text", ""), bool(o.get("isMeta"))))
        elif t == "assistant" and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    evs.append(("tool", b.get("name"), b.get("input") or {}))
    return human, evs


# ---------- normalize ----------

def norm_prompt(s):
    s = " ".join(s.split()).strip()
    if (not s or s.startswith(("<", "[Image")) or len(s) > 200  # system tags and image size notes are not the user's words
            or "This session is being continued" in s):
        return None
    return s.lower().rstrip("。.!！?？ ")


def norm_error(s):
    first = s.strip().split("\n")[0][:180]
    first = re.sub(r"[A-Za-z]:[\\/][^\s'\"]*|(?<![\w$])/[\w./-]{6,}", "<path>", first)
    first = re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", first)
    first = re.sub(r"\d+", "<n>", first)
    first = " ".join(first.split())
    return None if len(first) < 16 or re.fullmatch(r"Exit code <n>", first) else first


def strip_heredocs(cmd):
    """A heredoc body is data (a Python script, a commit message), not an action by the agent."""
    out, lines, i = [], cmd.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = re.search(r"<<-?\s*['\"]?([A-Za-z_]\w*)['\"]?", line)
        i += 1
        if m:
            while i < len(lines) and lines[i].strip() != m.group(1):
                i += 1
            i += 1
    return "\n".join(out)


def norm_actions(cmd):
    acts = []
    # a quoted string over several lines (python -c "...") is data too; collapse it, or every line of code counts as an action
    cmd = re.sub(r"\"(?:[^\"\\]|\\.)*\"|'[^']*'", lambda m: "<q>" if "\n" in m.group(0) else m.group(0),
                 strip_heredocs(cmd), flags=re.S)
    for part in re.split(r"\s*(?:&&|\|\||;|\||\n)\s*", cmd):
        if re.match(r"^\s*\w+=", part):  # variable assignment
            continue
        part = re.sub(r"^(do|then|else)\s+", "", part.strip())  # actions inside a loop count too (the CRLF normalization was hidden after a do)
        if (not part or len(part) < 4 or part[0] in "\"')" or part.split()[0] in TRIVIAL
                or part.startswith(("#", "for ", "if ", "while ")) or READONLY.match(part)):
            continue
        part = re.sub(r"\"([^\"]{25,})\"|'([^']{25,})'", "<q>", part)  # a long string is content; a short one (a sed expression) is part of the action
        part = re.sub(r"\"[^\"]*[\\/][^\"]*\"|[A-Za-z]:[\\/]\S+|\S*[\\/]\S+\.\w+|\S+\.(md|py|sh|json|jsonl|txt)\b", "<f>", part)
        acts.append(" ".join(part.split()[:6]))
    return acts


def eval_cases():
    """Wordings already in docs/eval/trigger-cases.md -> (case ID, the skill that should load)."""
    p = CLAUDE.parent / "docs" / "eval" / "trigger-cases.md"
    out = {}
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"[A-Z]\d+", cells[0]):
            k = norm_prompt(cells[1])
            if k:
                out[k] = (cells[0], ",".join(re.findall(r"`([a-z0-9-]+)`", cells[2])) or "-")
    return out


# ---------- mine ----------

def mine(tdir):
    need = defaultdict(lambda: {"n": 0, "sessions": set(), "text": None, "meta": False, "skills": defaultdict(int)})
    fail = defaultdict(lambda: {"n": 0, "sessions": set(), "sample": None})
    act = defaultdict(lambda: {"n": 0, "sessions": set()})
    human_n = skipped = 0
    for path in sorted(Path(tdir).glob("*.jsonl")):
        human, evs = read_session(path)
        if not human:
            skipped += 1
            continue
        human_n += 1
        sid, cur = path.stem[:8], None
        for e in evs:
            if e[0] == "prompt":
                k = norm_prompt(e[1])
                cur = k
                if k:
                    g = need[k]
                    g["n"] += 1
                    g["sessions"].add(sid)
                    g["text"] = g["text"] or " ".join(e[1].split())
                    g["meta"] = g["meta"] or e[2]
                    g["skills"]["(none)"] += 1  # changed later if a Skill call follows
            elif e[0] == "tool" and e[1] == "Skill" and cur:
                g = need[cur]
                name = e[2].get("skill") or "?"
                if g["skills"].get("(none)"):
                    g["skills"]["(none)"] -= 1
                g["skills"][name] += 1
            elif e[0] == "tool" and e[1] == "Bash":
                for a in norm_actions(e[2].get("command", "")):
                    act[a]["n"] += 1
                    act[a]["sessions"].add(sid)
            elif e[0] == "error":
                k = norm_error(e[1])
                if k:
                    fail[k]["n"] += 1
                    fail[k]["sessions"].add(sid)
                    fail[k]["sample"] = fail[k]["sample"] or e[1].strip().split("\n")[0][:200]

    def keep(d, lo):
        rows = [dict(v, key=k, sessions=sorted(v["sessions"])) for k, v in d.items()
                if v["n"] >= lo and len(v["sessions"]) >= MIN_SESS]
        return sorted(rows, key=lambda r: (-len(r["sessions"]), -r["n"]))

    needs = keep(need, MIN_NEED)
    cases = eval_cases()
    for r in needs:
        r["skills"] = {k: v for k, v in sorted(r["skills"].items(), key=lambda x: -x[1]) if v}
        r["case"] = cases.get(r["key"])  # "not caught then" and "in the evaluation set now" are different things; check the other source
    return {"human_sessions": human_n, "skipped_sessions": skipped,
            "needs": needs, "failures": keep(fail, MIN_FAIL), "actions": keep(act, MIN_ACT)[:15]}


# ---------- output ----------

def report(m):
    out = [f"# Experience mining ({m['human_sessions']} human sessions; skipped {m['skipped_sessions']} headless or automatic ones)",
           f"Threshold: the same thing at least {MIN_NEED} times ({MIN_ACT} for actions), across at least {MIN_SESS} sessions.", ""]
    out.append("## Needs: what the user keeps saying")
    for i, r in enumerate(m["needs"], 1):
        who = " (sent by the system)" if r["meta"] else ""
        sk = ", ".join(f"{k} ×{v}" for k, v in r["skills"].items()) or "(none)"
        now = f" | now: in the case set as {r['case'][0]} ({r['case'][1]})" if r.get("case") else " | now: **no case at all**"
        out.append(f"  N{i}  {r['n']} times in {len(r['sessions'])} sessions  \"{r['text'][:80]}\"{who}  loaded then: {sk}{now}")
    if not m["needs"]:
        out.append("  (nothing reached the threshold)")
    out.append("  → Mostly caught by the same skill means **covered**. Nothing loaded afterwards is a **gap**.")
    out.append("    A candidate needs 3 different wordings of the same need: mine.py seed <name> --from N1 --from N2 --from N3")
    out += ["", "## Failures: errors hit again and again"]
    for i, r in enumerate(m["failures"], 1):
        out.append(f"  F{i}  {r['n']} times in {len(r['sessions'])} sessions  {r['sample'][:120]}")
    if not m["failures"]:
        out.append("  (nothing reached the threshold)")
    out.append("  → First ask whether the check is wrong (G0001) or the thing itself. If it is a real error that will come back, write a lesson (se-epiphany).")
    out += ["", "## Actions: what the agent keeps doing by hand"]
    for i, r in enumerate(m["actions"], 1):
        out.append(f"  A{i}  {r['n']} times in {len(r['sessions'])} sessions  {r['key']}")
    if not m["actions"]:
        out.append("  (nothing reached the threshold)")
    out.append("  → **First verify the belief behind it** (does this really have to be done, and which independent source confirms it?).")
    out.append("    If it holds, consider a hook or a tool. If not, it is superstition: write a lesson and stop it.")
    return "\n".join(out)


def seed(name, ids, m):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        print("[mine] A skill name may contain only lowercase letters, digits and -")
        return 2
    picks = []
    for i in ids:
        if not 1 <= i <= len(m["needs"]):
            print(f"[mine] There is no N{i} (the needs vein has {len(m['needs'])} entries)")
            return 2
        picks.append(m["needs"][i - 1])
    distinct = {r["key"]: r for r in picks}
    d = CLAUDE / "skill-candidates" / name
    cases = d / "evals" / "trigger-cases.md"
    have = set()
    if cases.exists():  # the candidate exists (se-acquire wrote SKILL.md first): add only wordings that are not there yet
        for line in cases.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and re.fullmatch(r"\d+", cells[0]):
                have.add(norm_prompt(cells[1]))
    have.discard(None)
    total = have | set(distinct)
    new = [r for k, r in distinct.items() if k not in have]
    if not cases.exists() and len(total) < 3:  # seeding from nothing: with fewer than 3 wordings it is not worth becoming an ability yet
        print(f"[mine] Only {len(total)} different wordings. The promotion gate needs 3 independent ones. Find more, or wait until it comes up again.")
        return 2
    if not new:
        print("[mine] These wordings are all recorded already")
        return 0
    (d / "evals").mkdir(parents=True, exist_ok=True)
    if not (d / "SKILL.md").exists():
        (d / "SKILL.md").write_text(
            # the description is only TODO on purpose: too short for the SCAN gate, so an unfinished skill cannot be promoted
            f"---\nname: {name}\ndescription: TODO\nvalidated:\n---\n\n# TODO\n\n"
            "Seeded by mine.py from real sessions. Write the description for the model: what it does, when to use it, when not to.\n"
            "Fill in `validated` only after the method was really used and worked.\n",
            encoding="utf-8")
    if not cases.exists():
        cases.write_text("# Trigger cases (word for word from the transcripts)\n\n| # | What the user said | Source |\n|---|---|---|\n",
                         encoding="utf-8")
    start = len(have) + 1
    with open(cases, "a", encoding="utf-8") as f:
        for i, r in enumerate(new, start):
            f.write(f"| {i} | {r['text'].replace('|', '/')} | `session-trace` |\n")
        f.write("\n" + "\n".join(f"<!-- {i}: seeded by mine.py, {r['n']} times, session {', '.join(r['sessions'])} -->"
                                 for i, r in enumerate(new, start)) + "\n")
    short = "" if len(total) >= 3 else f"; {3 - len(total)} more needed to pass the promotion gate"
    print(f"[mine] {d}: added {len(new)} different wordings ({len(total)} in total{short}). "
          "Write the body of SKILL.md yourself, fill in validated after real use, then run promote_skill.py.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Experience mining")
    ap.add_argument("--transcripts", help="transcript directory (default: this project's directory under ~/.claude/projects)")
    ap.add_argument("--json", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sd = sub.add_parser("seed")
    sd.add_argument("name")
    sd.add_argument("--from", dest="ids", action="append", type=lambda s: int(s.lstrip("Nn")), required=True)
    a = ap.parse_args(argv)
    tdir = Path(a.transcripts) if a.transcripts else transcripts_dir(project_root())
    if not tdir.is_dir():
        print(f"[mine] Cannot find transcripts: {tdir}")
        return 2
    m = mine(tdir)
    if a.cmd == "seed":
        return seed(a.name, a.ids, m)
    if a.json:
        print(json.dumps(m, ensure_ascii=False, indent=1, default=list))
    else:
        print(report(m))
    return 0


if __name__ == "__main__":
    sys.exit(main())
