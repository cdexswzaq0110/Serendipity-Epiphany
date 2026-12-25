#!/usr/bin/env python3
"""Resuming from a checkpoint: a long task died halfway; compare with reality to find out where it stopped.

The textbook answer is "save the state after each step and restart from the last finished one". For an LLM agent
that answer has three holes, and this tool fills exactly those three:

1. At the moment it dies, the agent has no time to write anything
   -> the hook writes checkpoints automatically; nobody has to remember (a write-ahead log, WAL)
2. "I got to step 3" is a claim, and claims can be false (docs/lessons/0010)
   -> a checkpoint stores fingerprints that can be compared with reality, and resuming checks again (fsck)
3. Writing the checkpoint itself can be cut off halfway
   -> append-only JSONL; damaged lines are skipped when reading

The journal is $(git rev-parse --absolute-git-dir)/serendipity/journal.jsonl:
not version-controlled, one per worktree, gone together with the clone.

Written by the hook (checkpoint.py record, which reads the payload from stdin):
  PostToolUse / PostToolUseFailure -> snap        working tree fingerprint, HEAD, branch
  Stop                             -> turn_end    the turn ended normally
  StopFailure                      -> turn_failed the turn ended with an API error
  UserPromptSubmit                 -> prompt      if this session was just cut off, print the briefing first
  SessionStart                     ->             if there is a checkpoint, print the briefing

Written by the agent:
  step add <id> <title> --done-when "<bash command>"   the completion condition must be checkable by a command
  step done <id>                                       claim completion (checked again when resuming)
  verify -- <command...>                               run a command; the evidence is tied to the current tree
  decide <question> <answer>                           a decision a person made; not asked again after resuming
  close                                                this stretch is finished; no more notices

Read:
  resume   the full briefing; runs every step's done-when
  status   the same, without running done-when
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROTATE_BYTES = 1_000_000
KEEP_SNAPS = 20
PROBE_TIMEOUT = 60
GIT_OPS = [("rebase-merge", "rebase"), ("rebase-apply", "rebase / am"), ("MERGE_HEAD", "merge"),
           ("CHERRY_PICK_HEAD", "cherry-pick"), ("REVERT_HEAD", "revert"), ("BISECT_LOG", "bisect")]


# ---------- git and reality ----------

def git(args, cwd, env=None):
    try:
        r = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=cwd, env=env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return r.returncode, r.stdout.strip(), r.stderr
    except OSError:
        return 1, "", "git not found"


def locate(cwd):
    """(working tree root, checkpoint directory), or None outside a git repo."""
    rc, top, _ = git(["rev-parse", "--show-toplevel"], cwd)
    if rc or not top:
        return None
    _, gd, _ = git(["rev-parse", "--absolute-git-dir"], cwd)
    return top, Path(gd) / "serendipity"


def fingerprint(top, sd):
    """Tree hash of the whole working tree (untracked files included, .gitignore respected).

    Uses a separate index in the checkpoint directory and never touches the user's index. That index keeps the stat
    cache, so from the second run on only changed files are hashed again.
    Blobs go into the object store, so the content at the checkpoint can be recovered until gc."""
    sd.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GIT_INDEX_FILE=str(sd / "index"))
    for _ in range(20):  # background hooks may run at the same time; wait if index.lock is taken
        rc, _, err = git(["add", "-A"], top, env)
        if rc == 0:
            rc, tree, _ = git(["write-tree"], top, env)
            return tree if rc == 0 else None
        if "index.lock" not in err:
            return None
        time.sleep(0.1)
    return None


def head(top):
    rc, out, _ = git(["rev-parse", "HEAD", "HEAD^{tree}", "--abbrev-ref", "HEAD"], top)
    if rc:
        _, br, _ = git(["symbolic-ref", "--short", "-q", "HEAD"], top)
        return None, None, br or "(unborn)"
    sha, tree, br = (out.splitlines() + ["", "", ""])[:3]
    return sha, tree, ("(detached)" if br == "HEAD" else br)


def git_ops(sd):
    gd = sd.parent
    ops = [label for name, label in GIT_OPS if (gd / name).exists()]
    if (gd / "index.lock").exists():
        ops.append("leftover index.lock (a git command stopped halfway)")
    return ops


def changed(top, a, b):
    """Files that differ between two trees. None if the objects were garbage-collected."""
    if not a or not b:
        return None
    if a == b:
        return []
    rc, out, _ = git(["diff-tree", "-r", "--name-only", a, b], top)
    return out.splitlines() if rc == 0 else None


# ---------- journal ----------

def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def append(sd, ev):
    sd.mkdir(parents=True, exist_ok=True)
    ev.setdefault("at", now())
    p = sd / "journal.jsonl"
    lead = ""
    if p.exists() and p.stat().st_size:  # the last write was cut off: add the newline first, or this line joins the damaged one and is lost too
        with open(p, "rb") as f:
            f.seek(-1, os.SEEK_END)
            lead = "" if f.read(1) == b"\n" else "\n"
    with open(p, "a", encoding="utf-8") as f:
        f.write(lead + json.dumps(ev, ensure_ascii=False) + "\n")
    if p.stat().st_size > ROTATE_BYTES:
        rotate(sd)


def load(sd):
    """Read the journal. Skip and count damaged lines (cut off mid-write) instead of losing the whole file."""
    p = sd / "journal.jsonl"
    evs, bad = [], 0
    if not p.exists():
        return evs, bad
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if isinstance(e, dict) and "kind" in e:
            evs.append(e)
        else:
            bad += 1
    evs.sort(key=lambda e: e.get("at", ""))  # background hooks may write out of order; the timestamp decides
    return evs, bad


def rotate(sd):
    """When the journal grows too big, keep non-snap events, the first snap of each stretch (the baseline for "what changed") and the last few snaps."""
    evs, _ = load(sd)
    keep, snaps, first = [], [], True
    for e in evs:
        if e["kind"] == "close":
            first = True
        if e["kind"] != "snap":
            keep.append(e)
        elif first:
            keep.append(e)
            first = False
        else:
            snaps.append(e)
    keep = sorted(keep + snaps[-KEEP_SNAPS:], key=lambda e: e.get("at", ""))
    p = sd / "journal.jsonl"
    tmp = p.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in keep), encoding="utf-8")
    os.replace(tmp, p)  # atomic replace: even if rotation is cut off, no half journal is left


def alive(pid):
    """Whether that Claude Code process still exists. None if unknown (then infer from the end markers).

    Never use os.kill(pid, 0) on Windows: it calls TerminateProcess and kills the process."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return None
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def fold(evs, me=None):
    """Fold the events into the current state. me is the caller's own process (CLAUDE_PID).

    Identity is the process, not the session: a session reopened with --resume is a new process, and the old
    process's events are "the previous stretch".

    Whether it was interrupted depends on **the last other process that touched the working tree**:
      - the turn ended normally: not interrupted; it ended with an API error: interrupted
      - no end marker: if the process is alive it is **still running**; only a dead one was interrupted (docs/lessons/0011)
    For the caller itself, no end marker always means still running. Trust only a positive failure signal such as
    turn_failed. A session that only chats and changes no files (a trigger evaluation, for example) has no snap. It
    does not count, and it cannot "close the case" on someone else's interruption."""
    cut = max((i for i, e in enumerate(evs) if e["kind"] == "close"), default=-1)
    seg = evs[cut + 1:]
    st = {"seg": seg, "steps": {}, "decisions": [], "verifies": {},
          "snaps": [e for e in seg if e["kind"] == "snap"],
          "interrupted": None, "session": None, "last_snap": None, "prompt": None,
          "briefed": set(), "live": None, "base": None, "failed": False}
    for e in seg:
        k = e["kind"]
        if k == "step_add":
            st["steps"][e["id"]] = {"title": e.get("title", ""), "done_when": e.get("done_when"), "claimed": False}
        elif k == "step_done" and e["id"] in st["steps"]:
            st["steps"][e["id"]]["claimed"] = True
        elif k == "decide":
            st["decisions"].append(e)
        elif k == "verify":
            st["verifies"][e["cmd"]] = e  # for the same command, only the last run counts
    me = str(me) if me else None
    same = lambda e, ref: e.get("pid") == ref.get("pid") and e.get("session") == ref.get("session")  # noqa: E731
    ref = None
    if me:  # the caller's own last turn stopped on an API error (a usage limit, say): the only trustworthy signal inside one process
        mine = [e for e in seg if str(e.get("pid")) == me and e["kind"] in ("turn_end", "turn_failed")]
        if mine and mine[-1]["kind"] == "turn_failed":
            before = [s for s in st["snaps"] if str(s.get("pid")) == me and s["at"] <= mine[-1]["at"]]
            if before:
                ref = before[-1]
                st["interrupted"] = f"was stopped by an API error ({mine[-1].get('error') or 'unknown'})"
                st["failed"] = True
        bases = [e for e in seg if e["kind"] == "base" and str(e.get("pid")) == me]
        st["base"] = bases[-1] if bases else None
    if ref is None:
        pool = [s for s in st["snaps"] if not me or str(s.get("pid")) != me]
        if not pool:
            return st
        ref = pool[-1]
        ends = [e for e in seg if same(e, ref) and e["kind"] in ("turn_end", "turn_failed") and e["at"] >= ref["at"]]
        if not ends:
            if alive(ref.get("pid")):
                st["live"] = ref  # another process that is still running, not an interruption
            else:
                st["interrupted"] = "did not end normally (lost connection, closed program, crash or manual stop)"
        elif ends[-1]["kind"] == "turn_failed":
            st["interrupted"] = f"was stopped by an API error ({ends[-1].get('error') or 'unknown'})"
            st["failed"] = not me  # fallback when identity is unknown (no CLAUDE_PID): a positive failure signal counts by itself
    st["session"], st["last_snap"] = ref.get("session"), ref
    prompts = [e for e in seg if e["kind"] == "prompt" and same(e, ref) and e["at"] <= ref["at"]
               and not str(e.get("text", "")).startswith("<")]  # <task-notification> and the like are inserted by the system, not requests from the user
    st["prompt"] = prompts[-1]["text"] if prompts else None
    st["briefed"] = {str(e.get("pid")) for e in seg if e["kind"] == "brief" and e.get("for") == ref["at"]}
    return st


# ---------- briefing ----------

def clip(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def names(xs, n=8):
    head_, rest = xs[:n], len(xs) - n
    return ", ".join(head_) + (f" ... {len(xs)} in total" if rest > 0 else "")


def ago(at):
    try:
        sec = (datetime.now(timezone.utc) - datetime.fromisoformat(at)).total_seconds()
    except ValueError:
        return "at an unknown time"
    for unit, size in (("day", 86400), ("hour", 3600), ("minute", 60)):
        if sec >= size:
            n = int(sec // size)
            return f"{n} {unit}{'s' if n != 1 else ''} ago"
    return "just now"


def probe(top, cmd):
    try:
        r = subprocess.run(["bash", "-c", cmd], cwd=top, capture_output=True, timeout=PROBE_TIMEOUT)
        return r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return None


def worth_showing(st, sd, source=""):
    """When it is worth speaking up at the start: an interruption, a half-finished git operation or an unfinished step.
    Another process still running (st["live"]) does not count. That is concurrency, not a checkpoint."""
    open_steps = any(not s["claimed"] for s in st["steps"].values())
    if st["interrupted"] or git_ops(sd) or open_steps:
        return True
    return source == "compact" and bool(st["steps"] or st["decisions"] or st["verifies"])


def brief(top, sd, st, run_probes=False):
    tree = fingerprint(top, sd)
    sha, _, br = head(top)
    last = st["last_snap"]
    out = []
    if st["interrupted"]:
        out.append(f"[checkpoint] The previous stretch {st['interrupted']}, {ago(last['at'])} (session {st['session']}).")
        if st["prompt"]:
            out.append(f"  Last request before the interruption: \"{clip(st['prompt'], 120)}\"")
    elif st["live"] and not st["steps"]:
        out.append("[checkpoint] Nothing was interrupted.")
    else:
        out.append("[checkpoint] This stretch of work is not finished yet.")
    if st["live"]:
        out.append(f"  Another Claude Code process (pid {st['live'].get('pid')}) is working in this tree. That is not an "
                   "interruption. For two sessions writing to one working tree, see rule 3 in dispatch.md")
    if last:
        # the caller took a baseline when it started: compare only from the checkpoint to that point; later changes are its own
        base = st["base"] if st["base"] and st["base"].get("at", "") > last["at"] else None
        now_tree, now_head = (base.get("tree"), base.get("head")) if base else (tree, sha)
        when = "after the checkpoint and before this session started" if base else "after the checkpoint"
        out.append(f"  Branch: {br}" + ("" if last.get("branch") == br else f" (it was {last.get('branch')} when interrupted)"))
        if last.get("head") != now_head:
            out.append(f"  HEAD moved {when}: {(last.get('head') or '-')[:7]} → {(now_head or '-')[:7]}")
        drift = changed(top, last.get("tree"), now_tree)
        if drift is None:
            out.append("  Working tree: cannot be compared with the checkpoint (the snapshot objects are gone). Treat it as unknown")
        elif drift:
            out.append(f"  ⚠ Files changed {when} (not left by the previous stretch): {names(drift)}. Confirm who changed them before touching them")
        else:
            out.append(("  The working tree is identical to the checkpoint" + (" as of the start of this session" if base else "")
                       + ": nobody else touched it, and all uncommitted changes were left by the previous stretch"))
        touched = changed(top, st["snaps"][0].get("head_tree"), last.get("tree")) or []
        if touched:
            out.append(f"  Files changed in this stretch: {names(touched)}")
    for op in git_ops(sd):
        out.append(f"  ⚠ Git operation in progress: {op}. Finish dealing with it before anything else")
    for v in st["verifies"].values():
        ok = "still valid" if v.get("tree") and v.get("tree") == tree else "working tree changed, treat as unverified"
        out.append(f"  Verification: `{clip(v['cmd'], 60)}` exit {v.get('exit')}: {ok}")
    resume_at = None
    for sid, s in st["steps"].items():
        real = probe(top, s["done_when"]) if (run_probes and s.get("done_when")) else None
        if real is True:
            mark = "✓ holds in reality" + ("" if s["claimed"] else " (completion not recorded; may have been cut off right after)")
        elif real is False:
            mark = "✗ does not hold" + (" (recorded as done, but not true in reality)" if s["claimed"] else "")
        else:
            mark = "recorded as done" if s["claimed"] else "not done"
            if run_probes and s.get("done_when"):
                mark += " (the completion condition could not be run)"
        if resume_at is None and real is not True and not (real is None and s["claimed"]):
            resume_at = sid
            mark += "  ← resume here"
        out.append(f"  Step {sid}: {clip(s['title'], 80)} | {mark}")
    if st["steps"] and not run_probes:
        out.append("  (Step states are claims. Run resume to compare them with reality)")
    for d in st["decisions"]:
        out.append(f"  Decided: {clip(d['q'], 80)} → {clip(d['a'], 80)} (do not ask again)")
    err = sd / "error.log"
    if err.exists():
        out.append(f"  ⚠ The recorder had errors, so the checkpoint may be incomplete: {err}")
    out.append("  Procedure: se-resume. Full briefing: python .claude/tools/checkpoint.py resume")
    return "\n".join(out)


# ---------- learning signal ----------

# failing does not mean learning: a search with no hits or a test going from red to green is the normal rhythm
NOT_LEARNING = re.compile(r"^(grep|rg|find|ls|cat|head|tail|test|\[|which|type|command|echo|wc|diff|"
                          r"pytest|npm test|yarn test|go test|cargo test|make test|python -m pytest|python -m unittest|"
                          r"git (status|diff|log|show|branch|rev-parse|ls-files|fetch))\b")


def cmd_head(cmd):
    """The "kind" of a command: without a cd prefix and heredoc bodies, the first two words of the first segment (three for python -m)."""
    first = cmd.split("\n")[0]
    parts = [p.strip() for p in re.split(r"&&|;|\|\|", first) if p.strip()]
    parts = [p for p in parts if not re.match(r"^(cd|export|set)\b|^\w+=", p)] or parts
    toks = parts[0].split() if parts else []
    n = 3 if toks[:2] == ["python", "-m"] else 2
    return " ".join(toks[:n])


def learned(sd, pid):
    """Cases in **this turn** of this process where the same kind of state-changing command failed and later succeeded.

    This is the shape of "learned by running into it", which core rule 6 wants to capture. Two rounds of the
    end-to-end benchmark, 14 runs, including a textbook case (a commit rejected by a hook and fixed only after
    reading the message), left no lesson at all. Capture relied on the model remembering when it wrapped up, and a
    single task has no wrap-up moment."""
    evs = [e for e in load(sd)[0] if str(e.get("pid")) == str(pid)]
    starts = [i for i, e in enumerate(evs) if e["kind"] == "prompt"]
    turn = evs[starts[-1] + 1:] if starts else evs
    out, seen = [], set()
    for i, e in enumerate(turn):
        h = e.get("cmd") or ""
        if e["kind"] != "snap" or not e.get("failed") or not h or NOT_LEARNING.match(h) or h in seen:
            continue
        if any(x["kind"] == "snap" and x.get("cmd") == h and not x.get("failed") for x in turn[i + 1:]):
            seen.add(h)
            out.append((h, e.get("error") or ""))
    t0 = evs[starts[-1]]["at"] if starts else ""
    return out, t0


def lessons_touched_since(top, at):
    """Whether any file under docs/lessons/ was written after this turn began."""
    d = Path(top) / "docs" / "lessons"
    if not d.is_dir() or not at:
        return False
    try:
        t0 = datetime.fromisoformat(at).timestamp()
    except ValueError:
        return False
    return any(p.stat().st_mtime > t0 for p in d.glob("*.md"))


# ---------- do not discard uncommitted changes that existed before work started ----------

def _strip_heredocs(cmd):
    out, lines, i = [], cmd.split("\n"), 0
    while i < len(lines):
        out.append(lines[i])
        m = re.search(r"<<-?\s*['\"]?([A-Za-z_]\w*)['\"]?", lines[i])
        i += 1
        if m:
            while i < len(lines) and lines[i].strip() != m.group(1):
                i += 1
            i += 1
    return "\n".join(out)


def discard_targets(cmd, cwd):
    """Which paths lose content with this command: [(kind, absolute path)]. Kinds: any / untracked / tracked."""
    import shlex
    out = []
    for part in re.split(r"&&|\|\||;|\||\n", _strip_heredocs(cmd)):
        try:
            toks = shlex.split(part, posix=True)
        except ValueError:
            toks = part.split()
        while toks and re.match(r"^\w+=", toks[0]):  # leading environment variables
            toks = toks[1:]
        if not toks:
            continue
        if toks[0] == "cd" and len(toks) > 1:  # a cd in the same command changes what later relative paths mean
            cwd = os.path.normpath(os.path.join(cwd, toks[1]))
            continue
        paths = lambda xs: [os.path.normpath(os.path.join(cwd, x)) for x in xs if not x.startswith("-")]  # noqa: E731
        if toks[0] == "rm":
            out += [("any", p) for p in paths(toks[1:])]
        elif toks[0] == "git":
            i = 1
            while i < len(toks) and toks[i].startswith("-"):
                i += 2 if toks[i] in ("-C", "-c") else 1
            sub, rest = (toks[i] if i < len(toks) else ""), toks[i + 1:]
            if sub == "restore" and not ("--staged" in rest and "--worktree" not in rest and "-W" not in rest):
                out += [("any", p) for p in paths(rest)]
            elif sub == "checkout" and "--" in rest:
                out += [("any", p) for p in paths(rest[rest.index("--") + 1:])]
            elif sub == "checkout" and rest[:1] == ["."]:
                out.append(("any", cwd))
            elif sub == "clean" and any(r == "--force" or (re.match(r"^-[a-z]+$", r) and "f" in r) for r in rest):
                out += [("untracked", p) for p in (paths(rest) or [cwd])]
            elif sub == "reset" and "--hard" in rest:
                out.append(("tracked", cwd))
    return out


def preexisting(top, sd, pid):
    """Uncommitted changes that existed before work started: {path: status, ...}, plus that baseline snapshot (for recovery)."""
    evs = load(sd)[0]
    bases = [e for e in evs if e["kind"] == "base" and str(e.get("pid")) == str(pid)]
    mine = [e for e in evs if e["kind"] == "snap" and str(e.get("pid")) == str(pid)]
    if bases:
        tree, sha = bases[-1].get("tree"), bases[-1].get("head")
    elif mine:
        tree, sha = mine[0].get("tree"), mine[0].get("head")
    else:  # this process has not touched anything yet, so every current change was there before
        tree, (sha, _, _) = fingerprint(top, sd), head(top)
    if not tree or not sha:
        return {}, None
    _, htree, _ = git(["rev-parse", f"{sha}^{{tree}}"], top)
    rc, out, _ = git(["diff-tree", "-r", "--name-status", htree, tree], top)
    if rc:
        return {}, tree
    got = {}
    for line in out.splitlines():
        st, _, path = line.partition("\t")
        if st in ("A", "M"):  # extra (untracked) or modified when work started
            got[path] = st
    return got, tree


def discard_check(payload):
    cmd = ((payload.get("tool_input") or {}).get("command") or "")
    if "SE_ALLOW_DISCARD=1" in cmd:  # a deliberate marker, added after the user explicitly agreed to discard
        return 0
    loc = locate(payload.get("cwd") or os.getcwd())
    if not loc:
        return 0
    top, sd = loc
    targets = discard_targets(cmd, payload.get("cwd") or top)
    if not targets:
        return 0
    pre, tree = preexisting(top, sd, os.environ.get("CLAUDE_PID"))
    hit = []
    for kind, abspath in targets:
        rel = os.path.relpath(abspath, top).replace("\\", "/")
        if rel.startswith(".."):
            continue
        for path, st in pre.items():
            if not (rel == "." or path == rel or path.startswith(rel.rstrip("/") + "/")):
                continue
            if (kind == "untracked" and st != "A") or (kind == "tracked" and st != "M"):
                continue
            _, now, _ = git(["rev-parse", "-q", "--verify", f"HEAD:{path}"], top)
            _, then, _ = git(["rev-parse", "-q", "--verify", f"{tree}:{path}"], top)
            if now and now == then:  # already committed, so it can be recovered even if the working tree copy goes
                continue
            hit.append(path)
    hit = sorted(set(hit))
    if not hit:
        return 0
    shown = names(hit)
    sys.stderr.write(
        f"[guard-discard] This command would discard uncommitted changes that existed **before work started** (not made by this session): {shown}\n"
        "Once discarded they are gone, and they are usually the user's own work. Leave them as they are and touch only the files you need.\n"
        "If the user explicitly wants them discarded: tell them this list, get their agreement, then put SE_ALLOW_DISCARD=1 in front of the command.\n"
        f"(The content at the start is in a snapshot: git show {(tree or '')[:12]}:<path>)\n")
    return 2


# ---------- hook entry ----------

def record(stdin_text):
    at = now()
    try:
        p = json.loads(stdin_text or "{}")
    except ValueError:
        return 0
    loc = locate(p.get("cwd") or os.getcwd())
    if not loc:
        return 0
    top, sd = loc
    ev, sid = p.get("hook_event_name", ""), (p.get("session_id") or "")[:8]
    pid = os.environ.get("CLAUDE_PID")  # the hook inherits the Claude Code environment; identity is the process (see fold)
    # trigger evaluation: record as usual but print no briefing; it names se-resume and would contaminate the measurement (docs/lessons/0011)
    say = (lambda *a, **k: None) if os.environ.get("SE_EVAL") else print
    who = {"session": sid, "pid": pid}
    try:
        if ev in ("PostToolUse", "PostToolUseFailure"):
            sha, htree, br = head(top)
            e = {"kind": "snap", "at": at, **who, "tool": p.get("tool_name"),
                 "tree": fingerprint(top, sd), "head": sha, "head_tree": htree, "branch": br}
            if p.get("agent_id"):
                e["agent"] = p["agent_id"]
            if p.get("tool_name") == "Bash":  # for the learning signal: the same kind of command fails, then succeeds (see learned)
                e["cmd"] = cmd_head((p.get("tool_input") or {}).get("command", ""))
            if ev == "PostToolUseFailure":
                e["failed"] = True
                e["error"] = clip(str(p.get("error") or "").split("\n")[0], 160)
            append(sd, e)
        elif ev == "Stop":
            append(sd, {"kind": "turn_end", "at": at, **who})
        elif ev == "StopFailure":
            append(sd, {"kind": "turn_failed", "at": at, **who, "error": p.get("error")})
        elif ev == "SessionStart":
            st = fold(load(sd)[0], me=pid)  # a new process has no events of its own; everyone else's count, including its own before --resume
            if worth_showing(st, sd, p.get("source", "")):
                say(brief(top, sd, st))
                append(sd, {"kind": "brief", **who, "for": st["last_snap"]["at"] if st["last_snap"] else None})
            sha, _, br = head(top)  # baseline: the CLI later uses it to separate changes made by others before the start from its own after it
            append(sd, {"kind": "base", "at": now(), **who, "tree": fingerprint(top, sd), "head": sha, "branch": br})
        elif ev == "UserPromptSubmit":
            # Remind once, on the next message after a clear API error (such as a usage limit).
            # A missing end marker does not count: messages also arrive in the middle of a turn (background work
            # finished, queued messages). It gave a real false alarm in our own session on 2026-09-23 (docs/lessons/0011).
            st = fold(load(sd)[0], me=pid)
            if st["failed"] and str(pid) not in st["briefed"]:
                say(brief(top, sd, st))
                append(sd, {"kind": "brief", **who, "for": st["last_snap"]["at"]})
            append(sd, {"kind": "prompt", "at": at, **who, "text": clip(p.get("prompt") or "", 300)})
    except Exception:
        # the recorder must not block work, but a failure must be visible (docs/lessons/0002): write error.log, and the briefing points it out
        try:
            sd.mkdir(parents=True, exist_ok=True)
            with open(sd / "error.log", "a", encoding="utf-8") as f:
                f.write(f"--- {at} {ev}\n{traceback.format_exc()}")
        except OSError:
            pass
    return 0


# ---------- CLI ----------

def main(argv=None):
    ap = argparse.ArgumentParser(description="Resume from a checkpoint")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("record")
    sub.add_parser("resume")
    sub.add_parser("status")
    sub.add_parser("close")
    sub.add_parser("learned")
    sub.add_parser("discard-check")
    st_ = sub.add_parser("step")
    st_.add_argument("action", choices=["add", "done"])
    st_.add_argument("id")
    st_.add_argument("title", nargs="?", default="")
    st_.add_argument("--done-when")
    dc = sub.add_parser("decide")
    dc.add_argument("question")
    dc.add_argument("answer")
    vf = sub.add_parser("verify")
    vf.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)

    if a.cmd == "record":  # the payload is UTF-8; stdin on Windows may default to a local code page such as cp950, so decode the bytes here
        return record(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    if a.cmd == "discard-check":  # PreToolUse: exit 2 blocks, and stderr is shown to the model
        try:
            return discard_check(json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace") or "{}"))
        except Exception:
            return 0  # cannot decide: allow it, because the snapshot still exists and the content can be recovered

    loc = locate(os.getcwd())
    if not loc:
        print("[checkpoint] Not in a git repo, so no checkpoint is available.")
        return 2
    top, sd = loc

    if a.cmd in ("resume", "status"):
        evs, bad = load(sd)
        st = fold(evs, me=os.environ.get("CLAUDE_PID"))  # called from the agent's Bash, this process's own events count as still running
        if not evs:
            print("[checkpoint] No record. (That does not mean nothing was interrupted: it looks the same when the hook is not installed or did not run)")
            return 0
        if not (worth_showing(st, sd) or st["steps"] or st["decisions"] or st["verifies"] or st["live"]):
            print("[checkpoint] The previous stretch ended normally, so there is nothing to resume.")
            return 0
        print(brief(top, sd, st, run_probes=(a.cmd == "resume")))
        if bad:
            print(f"  (Skipped {bad} damaged journal line(s), usually from a write that was cut off)")
        return 0
    if a.cmd == "learned":  # for guard-done: something failed and was then fixed this turn, and the ledger was not written: print it, exit 3
        pid = os.environ.get("CLAUDE_PID")
        if not pid:
            return 0
        hits, t0 = learned(sd, pid)
        if not hits or lessons_touched_since(top, t0):
            return 0
        for h, err in hits:
            print(f"  - `{h}`: {err or 'failed, then worked after a change'}")
        return 3
    if a.cmd == "close":
        append(sd, {"kind": "close"})
        print("[checkpoint] This stretch is finished. No more notices.")
        return 0
    if a.cmd == "step":
        if a.action == "add":
            append(sd, {"kind": "step_add", "id": a.id, "title": a.title, "done_when": a.done_when})
        else:
            append(sd, {"kind": "step_done", "id": a.id})
        print(f"[checkpoint] Step {a.id} recorded ({a.action}).")
        return 0
    if a.cmd == "decide":
        append(sd, {"kind": "decide", "q": a.question, "a": a.answer})
        print("[checkpoint] Decision recorded. It will not be asked again after resuming.")
        return 0
    if a.cmd == "verify":
        cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
        if not cmd:
            print("Usage: checkpoint.py verify -- <command...>")
            return 2
        run = ["bash", "-c", cmd[0]] if len(cmd) == 1 and " " in cmd[0] else cmd
        rc = subprocess.run(run).returncode
        tree = fingerprint(top, sd)
        shown = cmd[0] if run is not cmd else subprocess.list2cmdline(cmd)
        append(sd, {"kind": "verify", "cmd": shown, "exit": rc, "tree": tree})
        print(f"[checkpoint] Verification recorded: exit {rc}, tied to working tree {(tree or '?')[:10]}")
        return rc
    return 2


if __name__ == "__main__":
    sys.exit(main())
