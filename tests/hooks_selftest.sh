#!/usr/bin/env bash
# Gate self-test: confirm that every hook **really blocks when it should** and really lets through what it should.
#
# Hooks have been Python since 2.1.0. The cases and expected values come unchanged from .claude/hooks/selftest.sh on
# main (d13bacf); only the target became .claude/hooks/*.py, and router cases for canonical mode were added.
# Run by tests/test_hooks_selftest.py (python -m unittest discover -s tests).
#
# Why it exists: a broken hook fails by silently letting everything through. A wrong path, a failed spawn or a wrong
# exit code only produces a non-blocking error, and the action goes ahead. Installed does not mean protected: you
# must have seen it turn red once. See docs/lessons/0002.
#
# Some test data is deliberately Chinese: it checks that UTF-8 payloads survive on Windows, where the default code
# page may be cp950 (docs/lessons/0015).
#
# Usage: bash tests/hooks_selftest.sh
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
H="$ROOT/.claude/hooks"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

pass=0
fail=0

check() { # expected actual label
  if [ "$1" = "$2" ]; then
    pass=$((pass + 1)); printf '  ok    %s\n' "$3"
  else
    fail=$((fail + 1)); printf '  FAIL  %s (expected %s, got %s)\n' "$3" "$1" "$2"
  fi
}

run() { # script payload -> exit code (old name guard-branch.sh -> .claude/hooks/guard_branch.py)
  local py="${1%.sh}"; py="${py//-/_}.py"
  printf '%s' "$2" | python "$H/$py" >/dev/null 2>&1
  echo $?
}

bash_payload() { printf '{"tool_name":"Bash","tool_input":{"command":"%s"}}' "$1"; }
edit_payload='{"tool_name":"Edit","tool_input":{"file_path":"README.md"}}'

# ---------- guard-branch ----------
echo "guard-branch"
REPO="$TMP/repo"; mkdir -p "$REPO"
( cd "$REPO" && git init -q -b main . && git config user.email t@t && git config user.name t \
  && echo x > a.txt && git add . && git commit -qm init ) >/dev/null 2>&1
export CLAUDE_PROJECT_DIR="$REPO"

check 1 "$(run guard-branch.sh "$edit_payload")" "main (warn mode): warns but does not block"
check 2 "$(printf '%s' "$edit_payload" | SE_GUARD_BRANCH_MODE=block python "$H/guard_branch.py" >/dev/null 2>&1; echo $?)" \
        "main (block mode): blocks"
check 1 "$(run guard-branch.sh "$(bash_payload "git add . && git commit -m x")")" "git commit through Bash on main also warns"
check 0 "$(run guard-branch.sh "$(bash_payload "for i in 1; do echo \$i; done")")" "a Bash loop on main that is not a commit is allowed"
( cd "$REPO" && git checkout -q -b feature/x )
check 0 "$(run guard-branch.sh "$edit_payload")" "a feature branch is allowed"

# ---------- guard-critical ----------
echo "guard-critical"
for c in "git reset --hard HEAD~1" \
         "git push --force origin main" \
         "git push -f origin main" \
         "git branch -D feature/x" \
         "git rebase -i main" \
         "git add . && git reset --hard HEAD" \
         "for b in x; do git branch -D \$b; done" \
         "git -C repo reset --hard HEAD" \
         "cd repo\\ngit rebase main" \
         "cat <<'EOF'\\nhi\\nEOF\\ngit reset --hard HEAD" \
         "cat <<<x; git reset --hard HEAD"; do
  check 2 "$(run guard-critical.sh "$(bash_payload "$c")")" "blocked without a tag: $c"
done

for c in "git status" \
         "git push origin main" \
         "git branch -d feature/x" \
         "git reset HEAD~1" \
         "git commit -m 'docs: explain recovery after rebase'" \
         "echo git reset --hard is dangerous" \
         "grep -rn 'branch -D' docs/" \
         "git commit -F - <<'EOF'\\nfix: for x; do git branch -D y; done\\ngit rebase main needs a tag first\\nEOF" \
         "python - <<PY\\nprint(1); git reset --hard\\nPY"; do
  check 0 "$(run guard-critical.sh "$(bash_payload "$c")")" "must not block: $c"
done

# When the shared rules are missing, fail in the safe direction: guard-critical blocks, and the commit gates always check
NOLIB="$TMP/nolib"; mkdir -p "$NOLIB"; cp "$H/guard_critical.py" "$H/check_router.py" "$NOLIB/"
check 2 "$(printf '%s' "$(bash_payload "git status")" | python "$NOLIB/guard_critical.py" >/dev/null 2>&1; echo $?)" \
        "guard-critical blocks when hooklib.py is missing"

( cd "$REPO" && git tag -a "backup/selftest" -m snap )
check 0 "$(run guard-critical.sh "$(bash_payload "git reset --hard HEAD~1")")" "allowed when a backup tag points to HEAD"

# ---------- check-router ----------
echo "check-router"
FAKE="$TMP/fake"; mkdir -p "$FAKE/.claude/skills/se-a" "$FAKE/.claude/skills/se-b"
export CLAUDE_PROJECT_DIR="$FAKE"
commit_payload=$(bash_payload "git commit -m x")

printf '# INDEX\n\n- `se-a`\n' > "$FAKE/.claude/skills/INDEX.md"
check 2 "$(run check-router.sh "$commit_payload")" "directory exists but INDEX does not list it"

# In the same inconsistent state, anything that is not a commit is allowed (if can misfire on loops, so the script must check)
for c in "for i in 1; do echo \$i; done" \
         "x=1; while [ -n \"\$x\" ]; do x=; done" \
         "git status" \
         "echo git commit is just a word"; do
  check 0 "$(run check-router.sh "$(bash_payload "$c")")" "not a commit, allowed: $c"
done
for c in "for f in a; do git commit -m x; done" \
         "git -C repo commit -m x" \
         "cd repo\\ngit commit -m x" \
         "git commit -F - <<'EOF'\\nmsg\\nEOF"; do
  check 2 "$(run check-router.sh "$(bash_payload "$c")")" "is a commit, blocked: $c"
done
check 0 "$(run check-router.sh "$(bash_payload "python - <<'PY'\\nprint(1); git commit\\nPY")")" \
        "git commit inside a heredoc body is not a commit"
check 2 "$(printf '%s' "$(bash_payload "echo x")" | python "$NOLIB/check_router.py" >/dev/null 2>&1; echo $?)" \
        "check-router fails in the safe direction when hooklib.py is missing"

printf '# INDEX\n\n- `se-a`\n- `se-b`\n' > "$FAKE/.claude/skills/INDEX.md"
check 0 "$(run check-router.sh "$commit_payload")" "INDEX matches the directories"

printf '# INDEX\n\n- `se-a`\n- `se-b`\n- `se-ghost`\n' > "$FAKE/.claude/skills/INDEX.md"
check 2 "$(run check-router.sh "$commit_payload")" "INDEX points to a deleted skill"

printf '# INDEX\n\n- `se-a`\n- `se-b`\n' > "$FAKE/.claude/skills/INDEX.md"
printf 'Run /se-nope to start.\n' > "$FAKE/CLAUDE.md"
check 2 "$(run check-router.sh "$commit_payload")" "an always-on file points to a skill that does not exist"

# Scope: a full scan only when this change touches routing files (a full scan takes over a second on Windows)
SC="$TMP/scope"; mkdir -p "$SC/.claude/skills/se-a"
printf '# INDEX\n' > "$SC/.claude/skills/INDEX.md"; echo x > "$SC/app.py"
( cd "$SC" && git init -q -b main . && git add -A && git -c user.name=t -c user.email=t@t commit -qm base ) >/dev/null 2>&1
export CLAUDE_PROJECT_DIR="$SC"
echo y >> "$SC/app.py"
check 0 "$(run check-router.sh "$commit_payload")" "the change touches no skill or rule: skipped (this change did not cause the existing mismatch)"
mkdir -p "$SC/.claude/skills/se-b"; echo "---" > "$SC/.claude/skills/se-b/SKILL.md"
check 2 "$(run check-router.sh "$commit_payload")" "the change touches skills/: full scan, blocked"

# canonical mode (2.1.0): in a project with skills/ and scripts/sync_skills.py, skills/ is the source and the projection in .claude/skills is checked
CN="$TMP/canon"; mkdir -p "$CN/skills/se-a" "$CN/skills/extended/se-b" "$CN/scripts"
cp "$ROOT/scripts/sync_skills.py" "$CN/scripts/"
printf -- '---\nname: se-a\ndescription: a\n---\n' > "$CN/skills/se-a/SKILL.md"
printf -- '---\nname: se-b\ndescription: b\n---\n' > "$CN/skills/extended/se-b/SKILL.md"
printf '1.0.0\n' > "$CN/skills/VERSION"; printf '# INDEX\n\n- `se-a`\n- `se-b`\n' > "$CN/skills/INDEX.md"
( cd "$CN" && git init -q -b main . && git remote add origin https://example.invalid/se.git && git add -A \
  && git -c user.name=t -c user.email=t@t commit -qm base ) >/dev/null 2>&1
cninstall() { ( cd "$CN" && rm -rf "$TMP/cnb" && python scripts/sync_skills.py build --out "$TMP/cnb" \
  && python scripts/sync_skills.py install --bundle "$TMP/cnb" --dest .claude/skills --layout flat ) >/dev/null 2>&1; }
cninstall
export CLAUDE_PROJECT_DIR="$CN"
check 0 "$(run check-router.sh "$commit_payload")" "canonical: skills/, INDEX and the flat projection match"
printf '# INDEX\n\n- `se-a`\n' > "$CN/skills/INDEX.md"; cninstall
check 2 "$(run check-router.sh "$commit_payload")" "canonical: an extended skill is not listed in skills/INDEX.md"
printf '# INDEX\n\n- `se-a`\n- `se-b`\n' > "$CN/skills/INDEX.md"; cninstall
echo "edited" >> "$CN/.claude/skills/se-b/SKILL.md"
check 2 "$(run check-router.sh "$commit_payload")" "canonical: .claude/skills (sync output) was edited directly"
cninstall; echo "new content" >> "$CN/skills/se-a/SKILL.md"
check 2 "$(run check-router.sh "$commit_payload")" "canonical: skills/ changed but was not synced again"

export CLAUDE_PROJECT_DIR="$ROOT"
check 0 "$(run check-router.sh "$commit_payload")" "this project is currently consistent"

# ---------- check-memory ----------
echo "check-memory"
MEM="$TMP/mem"; mkdir -p "$MEM/docs/lessons"
export CLAUDE_PROJECT_DIR="$MEM"

lesson() {  # lesson <file name> <source line> <outcome> <validated line>
  printf -- '---\nid: L0001\ndate: 2026-01-01\noutcome: %s\ntags: [t]\nanchors:\nsupersedes:\n%s\nhits: 0\ngeneralizes_to: x\n%s\n---\n\n# t\n' \
    "$3" "$2" "$4" > "$MEM/docs/lessons/$1"
}
index() { printf '# Index\n\n| ID | In one sentence |\n|---|---|\n%s\n' "$1" > "$MEM/docs/lessons/INDEX.md"; }

lesson 0001-a.md "source: self-observed" useful "validated:"
index "| [L0001](0001-a.md) | x |"
check 0 "$(run check-memory.sh "$commit_payload")" "valid source and matching INDEX: allowed"

lesson 0001-a.md "" useful "validated:"
check 2 "$(run check-memory.sh "$commit_payload")" "source field is missing"
check 0 "$(run check-memory.sh "$(bash_payload "for f in a; do echo \$f; done")")" "in the same state, a loop that is not a commit is allowed"

lesson 0001-a.md "source: whatever" useful "validated:"
check 2 "$(run check-memory.sh "$commit_payload")" "source is not an allowed value"

lesson 0001-a.md "source: external" promoted "validated: yes, checked"
check 2 "$(run check-memory.sh "$commit_payload")" "an external source may not become an always-on rule"

lesson 0001-a.md "source: self-observed" promoted "validated:"
check 2 "$(run check-memory.sh "$commit_payload")" "promoted without passing the VALIDATE gate"

lesson 0001-a.md "source: self-observed" useful "validated:"
index "| — | — |"
check 2 "$(run check-memory.sh "$commit_payload")" "file exists but INDEX does not list it"

index "| [L0009](0009-ghost.md) | x |"
lesson 0001-a.md "source: self-observed" useful "validated:"
index "| [L0001](0001-a.md) | x |
| [L0009](0009-ghost.md) | x |"
check 2 "$(run check-memory.sh "$commit_payload")" "INDEX points to a lesson that does not exist"

SM="$TMP/scopemem"; mkdir -p "$SM/docs/lessons"
printf -- '---\nid: L0001\n---\n' > "$SM/docs/lessons/0001-x.md"; printf '# Index\n' > "$SM/docs/lessons/INDEX.md"; echo x > "$SM/app.py"
( cd "$SM" && git init -q -b main . && git add -A && git -c user.name=t -c user.email=t@t commit -qm base ) >/dev/null 2>&1
export CLAUDE_PROJECT_DIR="$SM"
echo y >> "$SM/app.py"
check 0 "$(run check-memory.sh "$commit_payload")" "the change does not touch the ledger: skipped"
echo "# appended" >> "$SM/docs/lessons/0001-x.md"
check 2 "$(run check-memory.sh "$commit_payload")" "the change touches docs/lessons/: full check, blocked"

export CLAUDE_PROJECT_DIR="$ROOT"
check 0 "$(run check-memory.sh "$commit_payload")" "this project's ledger is currently valid"

# ---------- guard-done (self-control) ----------
echo "guard-done"
GD="$TMP/gd"; mkdir -p "$GD/.claude/skills/se-a" "$GD/.claude/skills/se-orphan" "$GD/.claude/hooks" "$GD/docs/lessons"
printf '# INDEX\n\n- `se-a`\n' > "$GD/.claude/skills/INDEX.md"
printf '# Index\n' > "$GD/docs/lessons/INDEX.md"
stop() { printf '{"stop_hook_active":%s}' "$1" | CLAUDE_PROJECT_DIR="$2" python "$H/guard_done.py" >/dev/null 2>&1; echo $?; }
check 2 "$(stop false "$GD")" "inconsistent setup: may not finish, keep fixing"
check 0 "$(stop true "$GD")" "already blocked once: allowed (the limit of self-control, prevents an endless loop)"
printf '# INDEX\n\n- `se-a`\n- `se-orphan`\n' > "$GD/.claude/skills/INDEX.md"
check 0 "$(stop false "$GD")" "after the fix: allowed"
check 0 "$(stop false "$TMP")" "a directory without this setup: allowed"

# ---------- recall-lessons (recall at the start) ----------
echo "recall-lessons"
RL="$TMP/rl"; mkdir -p "$RL/proj/docs/lessons" "$RL/home/lessons"
recall() { printf '{"source":"startup"}' | CLAUDE_PROJECT_DIR="$1" SERENDIPITY_HOME="$2" \
  python "$H/recall_lessons.py" 2>/dev/null | grep -c . ; }
check 0 "$(recall "$RL/proj" "$RL/nohome")" "both sides empty: completely silent, uses no context"
printf '| [G0001](G0001-x.md) | a cross-project lesson | class | A, B |\n' > "$RL/home/lessons/INDEX.md"
n=$(recall "$RL/proj" "$RL/home")
[ "$n" -ge 2 ] && n=ok || n="only $n lines"
check ok "$n" "a cross-project lesson is visible when another project starts (transfer)"
check 0 "$(SE_EVAL=1 recall "$RL/proj" "$RL/home")" "a trigger evaluation session (SE_EVAL) gets nothing injected, because the text names the skill under test"

# ---------- lessons.py (publishing gate for the global ledger) ----------
echo "lessons.py"
LH="$TMP/lh"; mkdir -p "$LH/src"
les() { printf -- '---\nsource: %s\nhits: 0\ngeneralizes_to: %s\n---\n\n# t\n' "$2" "$3" > "$LH/src/$1"; }
promote() { SERENDIPITY_HOME="$LH/home" python "$ROOT/.claude/tools/lessons.py" promote "$@" >/dev/null 2>&1; echo $?; }
les ext.md external class; les ok.md self-observed class; les nogen.md self-observed ""
check 2 "$(promote "$LH/src/ext.md" --seen-in A --seen-in B)" "external may not be published globally"
check 2 "$(promote "$LH/src/ok.md" --seen-in A)" "hit in only one project: not transfer"
check 2 "$(promote "$LH/src/nogen.md" --seen-in A --seen-in B)" "no general class: may not be published"
check 0 "$(promote "$LH/src/ok.md" --seen-in A --seen-in B)" "two projects, a class, not external: published"
check 1 "$(SERENDIPITY_HOME="$LH/home" python "$ROOT/.claude/tools/capabilities.py" --json 2>/dev/null \
  | python -c 'import json,sys; print(json.load(sys.stdin)["verified"]["lessons"]["global"])' 2>/dev/null)" \
  "the self-model counts the lesson just published (same as recall-lessons)"
check "$(grep -o 'hooks/[a-z_]*\.py' "$ROOT/.claude/settings.json" | sort -u | wc -l | tr -d ' ')" \
  "$(python "$ROOT/.claude/tools/capabilities.py" --json 2>/dev/null \
     | python -c 'import json,sys; print(len(json.load(sys.stdin)["can_do"]["hooks"]))' 2>/dev/null)" \
  "hooks in the self-model = scripts registered in the settings (one script on several events counts once)"

# ---------- promote_skill.py (promotion gate for new skills) ----------
echo "promote_skill.py"
PS="$TMP/ps"; mkdir -p "$PS/.claude/tools" "$PS/.claude/skills" "$PS/.claude/skill-candidates"
cp "$ROOT/.claude/tools/promote_skill.py" "$PS/.claude/tools/"
printf '# INDEX\n' > "$PS/.claude/skills/INDEX.md"
cand() {
  d="$PS/.claude/skill-candidates/$1"; mkdir -p "$d/evals"
  printf -- '---\nname: %s\ndescription: A complete procedure for some new field. Use when a task belongs to that field\nvalidated: %s\n---\n\n# x\n' "$1" "$2" > "$d/SKILL.md"
  printf '| # | What the user said | Source |\n|---|---|---|\n' > "$d/evals/trigger-cases.md"
  shift 2; i=0
  for p in "$@"; do i=$((i+1)); printf '| %d | c%d | `%s` |\n' "$i" "$i" "$p" >> "$d/evals/trigger-cases.md"; done
}
pskill() { python "$PS/.claude/tools/promote_skill.py" "$@" >/dev/null 2>&1; echo $?; }
cand se-auth "used" authored authored authored
cand se-noval "" user-prompt user-prompt user-prompt
cand se-good "2026-09-22 finished Y in X" user-prompt session-trace user-prompt
check 2 "$(pskill se-auth --dry-run)" "all cases written from the description: may not be promoted"
check 2 "$(pskill se-noval --dry-run)" "never really used (validated empty): may not be promoted"
check 0 "$(pskill se-good --dry-run)" "3 independent sources and really used: can be promoted"
cand se-dup "2026-09-24 used" user-prompt user-prompt user-prompt
sed -i 's/| c[0-9] |/| the same sentence |/' "$PS/.claude/skill-candidates/se-dup/evals/trigger-cases.md"
check 2 "$(pskill se-dup --dry-run)" "one sentence pasted three times is one case: may not be promoted (mining finds many exact repeats)"

# ---------- mine.py (experience mining, the first step of the learning loop) ----------
echo "mine.py"
MN="$TMP/mn"; mkdir -p "$MN/tx" "$MN/proj/.claude/tools" "$MN/proj/.claude/skill-candidates" "$MN/proj/.claude/skills"
cp "$ROOT/.claude/tools/mine.py" "$ROOT/.claude/tools/promote_skill.py" "$MN/proj/.claude/tools/"
printf '# INDEX\n' > "$MN/proj/.claude/skills/INDEX.md"
python - "$MN/tx" <<'PY'
import json, sys, os
d = sys.argv[1]
def u(text, human=True, meta=False):
    o = {"type": "user", "message": {"role": "user", "content": text}}
    if human: o["origin"] = {"kind": "human"}
    if meta: o["isMeta"] = True
    return o
def tool(name, inp): return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": inp}]}}
def err(t): return {"type": "user", "message": {"content": [{"type": "tool_result", "is_error": True, "content": t}]}}
sed = tool("Bash", {"command": 'for f in a b; do sed -i \'s/\\r$//\' "$f"; done'})
look = tool("Bash", {"command": "tail -3 x.txt"})
here = tool("Bash", {"command": "python - <<'PY'\nprint(1)\nPY"})
e = err("Error: widget exploded while reading C:/tmp/abc123.txt at line 12")
h1 = [u("幫我跑測試"), tool("Skill", {"skill": "se-debug"}), u("幫我跑測試"), u("測試跑一下"), u("測試跑一下"),
      u("run the tests"), u("run the tests"), u("<task-notification>x</task-notification>"),
      u("[Image: original 10x10]", meta=True), e, e] + [sed] * 6 + [look] * 12 + [here] * 12
h2 = [u("幫我跑測試"), u("測試跑一下"), u("run the tests"), e] + [sed] * 6 + [here] * 3
x = [u("幫我跑測試", human=False)] * 10 + [sed] * 20
for name, evs in (("aaaaaaaa-h1", h1), ("bbbbbbbb-h2", h2), ("cccccccc-x", x)):
    with open(os.path.join(d, name + ".jsonl"), "w", encoding="utf-8") as f:
        f.writelines(json.dumps(o, ensure_ascii=False) + "\n" for o in evs)
PY
mjson=$(cd "$MN/proj" && python .claude/tools/mine.py --transcripts "$MN/tx" --json 2>/dev/null)
mq() { printf '%s' "$mjson" | PYTHONUTF8=1 python -c "import json,sys; m=json.load(sys.stdin); print($1)" 2>/dev/null; }  # without UTF-8 mode, stdin on Windows may use cp950 and garble the Chinese data
check "2/1" "$(mq 'str(m["human_sessions"]) + "/" + str(m["skipped_sessions"])')" "reads only human sessions; headless evaluations are skipped"
check 3 "$(mq 'next((r["n"] for r in m["needs"] if r["key"]=="幫我跑測試"), 0)')" "a sentence repeated 10 times in headless runs is not a need (only the 3 human ones count)"
check no "$(mq '"yes" if any(r["key"].startswith(("<","[image")) for r in m["needs"]) else "no"')" "system notices and image notes are not the user's words"
check yes "$(mq '"yes" if any(r["key"]=="幫我跑測試" and "se-debug" in r["skills"] for r in m["needs"]) else "no"')" "records which skill really loaded after that sentence"
check 12 "$(mq 'next((r["n"] for r in m["actions"] if r["key"].startswith("sed -i")), 0)')" "finds actions after do in a loop (where the CRLF ritual was hidden)"
check no "$(mq '"yes" if any(r["key"].startswith(("tail","print")) for r in m["actions"]) else "no"')" "read-only commands and heredoc bodies are not actions"
check 3 "$(mq 'next((r["n"] for r in m["failures"] if "widget exploded" in r["key"]), 0)')" "repeated errors are grouped by signature (paths and numbers masked)"
check 2 "$(cd "$MN/proj" && python .claude/tools/mine.py --transcripts "$MN/tx" seed se-runtests --from 1 >/dev/null 2>&1; echo $?)" "seeding from nothing with fewer than 3 wordings: refused"
check 0 "$(cd "$MN/proj" && python .claude/tools/mine.py --transcripts "$MN/tx" seed se-runtests --from 1 --from 2 --from 3 >/dev/null 2>&1; echo $?)" "3 different wordings: seeded as a candidate"
check 3 "$(grep -c '`session-trace`' "$MN/proj/.claude/skill-candidates/se-runtests/evals/trigger-cases.md" 2>/dev/null)" "cases are word for word from the transcript, with source session-trace"
check 2 "$(cd "$MN/proj" && python .claude/tools/promote_skill.py se-runtests --dry-run >/dev/null 2>&1; echo $?)" "a seeded candidate cannot be promoted until SKILL.md is written and it was really used"

# ---------- checkpoint (resume) ----------
echo "checkpoint"
CK="$TMP/ck"; mkdir -p "$CK"
( cd "$CK" && git init -q -b main . && git config user.email t@t && git config user.name t \
  && echo a > a.txt && git add . && git commit -qm init && git checkout -q -b feature/x ) >/dev/null 2>&1
CKPY="$ROOT/.claude/tools/checkpoint.py"
# cwd in a real payload is a native path (C:\... on Windows), not /tmp/... from Git Bash
CKN=$(cygpath -m "$CK" 2>/dev/null || printf '%s' "$CK")
# Identity is the process (CLAUDE_PID). The self-test often runs inside Claude Code and inherits it, so always set it:
# CKPID empty = clear it (fall back to end markers); a value = act as that process
ckenv() { if [ -n "${CKPID:-}" ]; then CLAUDE_PID="$CKPID" "$@"; else env -u CLAUDE_PID "$@"; fi; }
ck() {  # ck <event> <session> [extra fields] -> stdout of the recorder
  printf '{"hook_event_name":"%s","session_id":"%s","cwd":"%s"%s}' "$1" "$2" "$CKN" "${3:-}" \
    | ckenv python "$H/checkpoint.py" 2>/dev/null
}
ckcli() { ( cd "$CK" && ckenv python "$CKPY" "$@" 2>&1 ); }
CKPID=""
has() { printf '%s' "$1" | grep -q -- "$2" && echo yes || echo no; }

check 0 "$(printf 'not json' | python "$H/checkpoint.py" >/dev/null 2>&1; echo $?)" "broken payload: the recorder does not block work (exit 0)"
check 0 "$(printf '{"hook_event_name":"Stop","cwd":"%s"}' "$TMP" | python "$H/checkpoint.py" >/dev/null 2>&1; echo $?)" "not in a git repo: allowed"

ck UserPromptSubmit AAAAAAAA ',"prompt":"把付款重試做完並開 PR"' >/dev/null
( cd "$CK" && echo b > b.txt && echo a2 > a.txt )
ck PostToolUse AAAAAAAA ',"tool_name":"Edit"' >/dev/null
check yes "$( [ -s "$CK/.git/serendipity/journal.jsonl" ] && echo yes || echo no)" "a checkpoint is written after a tool call (inside .git, not version-controlled)"
check 0 "$( cd "$CK" && git diff --cached --name-only | wc -l | tr -d ' ')" "fingerprinting does not touch the user's index"

out=$(ck SessionStart BBBBBBBB ',"source":"startup"')
check yes "$(has "$out" 'did not end normally')" "died before the turn ended: a new session sees the checkpoint at the start"
check yes "$(has "$out" '把付款重試做完')" "the briefing shows the last request before the interruption"
check yes "$(has "$out" 'a.txt, b.txt')" "the briefing lists files changed in this stretch"
check yes "$(has "$out" 'nobody else touched it')" "nobody else touched the tree: the briefing says it can be taken over"
check 0 "$(ck UserPromptSubmit BBBBBBBB ',"prompt":"continue"' | grep -c .)" "this session already saw the briefing: not repeated on the next message"

( cd "$CK" && echo user > c.txt )
check yes "$(has "$(ckcli status)" 'c.txt. Confirm who')" "files others changed after the checkpoint are identified"

ckcli verify -- bash -c "exit 0" >/dev/null
check yes "$(has "$(ckcli status)" 'still valid')" "verification is tied to the tree: unchanged, still valid"
( cd "$CK" && echo more >> c.txt )
check yes "$(has "$(ckcli status)" 'treat as unverified')" "the tree changed: verification expires by itself"

ckcli decide "Can non-members get a refund?" "No" >/dev/null
check yes "$(has "$(ckcli status)" 'do not ask again')" "a decision a person made carries over"

ckcli step add S1 "Write done.txt" --done-when "test -f done.txt" >/dev/null
ckcli step done S1 >/dev/null
check yes "$(has "$(ckcli resume)" 'recorded as done, but not true in reality')" "recorded as done but the condition does not hold: caught"
ckcli step add S2 "Push to the remote" --done-when "test -f pushed.txt" >/dev/null
( cd "$CK" && touch done.txt pushed.txt )
check yes "$(has "$(ckcli resume)" 'may have been cut off right after')" "done but not recorded (the side effect came before the record): recognized from reality"

printf '{"kind":"snap","at":"2099-' >> "$CK/.git/serendipity/journal.jsonl"
check yes "$(has "$(ckcli status)" 'damaged journal line')" "the last journal line was cut off: skipped, the rest still works"
ckcli decide "The entry after a damaged line" "must survive" >/dev/null
check yes "$(has "$(ckcli status)" 'must survive')" "the entry written after a damaged line is not lost with it"

mkdir -p "$CK/.git/rebase-merge"
check yes "$(has "$(ckcli status)" 'Git operation in progress: rebase')" "interrupted in the middle of a rebase: deal with it first"
rmdir "$CK/.git/rebase-merge"

ck PostToolUse CCCCCCCC ',"tool_name":"Bash"' >/dev/null
check 0 "$(ck UserPromptSubmit CCCCCCCC ',"prompt":"notice that background work finished"' | grep -c .)" "a message arrives in the middle of a turn (no Stop yet): not an interruption, no notice"
ck StopFailure CCCCCCCC ',"error":"rate_limit"' >/dev/null
check yes "$(has "$(ck UserPromptSubmit CCCCCCCC ',"prompt":"my usage reset, continue"')" 'rate_limit')" "the same session stopped on a usage limit: the next message gets the reason"

ck PostToolUse CCCCCCCC ',"tool_name":"Edit"' >/dev/null
ck Stop CCCCCCCC >/dev/null
ck UserPromptSubmit DDDDDDDD ',"prompt":"just chatting"' >/dev/null
ck StopFailure DDDDDDDD ',"error":"overloaded"' >/dev/null
check no "$(has "$(ckcli status)" 'did not end normally\|API error')" "a session that never touched the tree fails: not an interruption, and it does not hide someone else's state"

ckcli close >/dev/null
check 0 "$(ck SessionStart EEEEEEEE ',"source":"startup"' | grep -c .)" "work finished (close): no more notices at the start"

# Process identity: with no end marker, a live process is still running and a dead one was interrupted (docs/lessons/0011)
LIVEPID=$(cat /proc/$$/winpid 2>/dev/null || echo $$)   # $$ in Git Bash is not the Windows pid
DEADPID=999999
CKPID=$LIVEPID; ck PostToolUse LLLLLLLL ',"tool_name":"Edit"' >/dev/null
CKPID=77777777; out=$(ck SessionStart NNNNNNNN ',"source":"startup"')
check 0 "$(printf '%s' "$out" | grep -c 'checkpoint')" "another process is alive and its turn has not ended: concurrent, not interrupted, no notice"
check yes "$(has "$(ckcli status)" 'is working in this tree')" "status still says that another process is in the same tree"
CKPID=$LIVEPID; check no "$(has "$(ckcli status)" 'did not end normally')" "the caller's own turn has not ended: it does not count itself as interrupted"
ckcli close >/dev/null

CKPID=$DEADPID; ck UserPromptSubmit XXXXXXXX ',"prompt":"finish z and push it"' >/dev/null
ck UserPromptSubmit XXXXXXXX ',"prompt":"<task-notification>background work finished</task-notification>"' >/dev/null
ck PostToolUse XXXXXXXX ',"tool_name":"Edit"' >/dev/null
( cd "$CK" && echo foreign > foreign.txt )
CKPID=$LIVEPID; ck SessionStart YYYYYYYY ',"source":"startup"' >/dev/null
( cd "$CK" && echo mine > mine.txt ); ck PostToolUse YYYYYYYY ',"tool_name":"Write"' >/dev/null
out=$(ckcli resume)
check yes "$(has "$out" 'did not end normally')" "the process is dead and its turn never ended: interrupted, even if the new session did other work first"
check yes "$(has "$out" 'finish z and push it')" "the last request comes from the user's words, not from an inserted system notice"
check yes "$(has "$out" 'before this session started (not left by the previous stretch): foreign.txt')" "changes others made before the start are identified"
check no "$(has "$out" 'mine.txt. Confirm')" "its own changes after the start are not counted as someone else's"
CKPID=88888888
nb=$(grep -c '"kind": "base"' "$CK/.git/serendipity/journal.jsonl")
check 0 "$(SE_EVAL=1 ck SessionStart ZZZZZZZZ ',"source":"startup"' | grep -c .)" "a trigger evaluation session (SE_EVAL) prints no briefing even with a checkpoint, because it names se-resume"
check $((nb + 1)) "$(grep -c '"kind": "base"' "$CK/.git/serendipity/journal.jsonl")" "recording continues under SE_EVAL (the baseline is still written)"
CKPID=""
check no "$( [ -s "$CK/.git/serendipity/error.log" ] && echo yes || echo no)" "the recorder had no errors throughout"

# Learning signal: the same kind of state-changing command fails and then works, so remind once at the end of the turn (after 0/14 captured)
echo "learned"
LN="$TMP/ln"; mkdir -p "$LN/docs/lessons" "$LN/.claude/skills" "$LN/.claude/hooks" "$LN/.claude/tools"
printf '# INDEX\n' > "$LN/.claude/skills/INDEX.md"; printf '# Index\n' > "$LN/docs/lessons/INDEX.md"
cp "$H/check_router.py" "$H/check_memory.py" "$H/hooklib.py" "$H/guard_done.py" "$LN/.claude/hooks/"
cp "$ROOT/.claude/tools/checkpoint.py" "$LN/.claude/tools/"
( cd "$LN" && git init -q -b main . && git add -A && git -c user.name=t -c user.email=t@t commit -qm base ) >/dev/null 2>&1
LNN=$(cygpath -m "$LN" 2>/dev/null || printf '%s' "$LN")
lnrec() { printf '{"hook_event_name":"%s","session_id":"LLLL","cwd":"%s"%s}' "$1" "$LNN" "$2" \
  | CLAUDE_PID=4242 python "$LN/.claude/tools/checkpoint.py" record >/dev/null 2>&1; }
bashev() { lnrec "$1" ",\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"$2\"},\"error\":\"$3\""; }
lnlearned() { ( cd "$LN" && CLAUDE_PID=4242 python .claude/tools/checkpoint.py learned >/dev/null 2>&1; echo $? ); }
lnrec UserPromptSubmit ',"prompt":"x"'
bashev PostToolUseFailure "grep -n foo a.txt" "Exit code 1"
bashev PostToolUse "grep -n bar a.txt" ""
bashev PostToolUseFailure "python -m pytest -q" "1 failed"
bashev PostToolUse "python -m pytest -q" ""
check 0 "$(lnlearned)" "a search with no hits, or a test going from red to green: not a learning signal"
bashev PostToolUseFailure "git commit -m x" "commit rejected: the message must start with [SHOP-n]"
bashev PostToolUse "git commit -m '[SHOP-1] x'" ""
check 3 "$(lnlearned)" "the same kind of state-changing command fails, then works: a learning signal"
gd() { printf '{"stop_hook_active":%s}' "$1" | CLAUDE_PROJECT_DIR="$LN" CLAUDE_PID=4242 SE_EVAL="${2:-}" \
  python "$LN/.claude/hooks/guard_done.py" >/dev/null 2>&1; echo $?; }
check 2 "$(gd false)" "one reminder at the end of the turn about leaving a lesson"
check 0 "$(gd true)" "already reminded (stop_hook_active): allowed, no endless loop"
check 0 "$(gd false 1)" "no reminder in a trigger evaluation (SE_EVAL)"
sleep 1; printf -- '---\nsource: self-observed\n---\n# x\n' > "$LN/docs/lessons/0001-x.md"
check 0 "$(lnlearned)" "a lesson was written this turn: no more reminders"
lnrec UserPromptSubmit ',"prompt":"next turn"'
check 0 "$(lnlearned)" "a new turn starts counting again and ignores the last turn's failures"

# Do not discard uncommitted changes that existed before work started (bench T2: the harness once ran git restore and rm -rf on the user's notes and drafts)
echo "guard-discard"
DS="$TMP/ds"; mkdir -p "$DS"
( cd "$DS" && git init -q -b main . && printf '# app\n' > README.md && echo x > app.py && git add -A \
  && git -c user.name=t -c user.email=t@t commit -qm base ) >/dev/null 2>&1
printf '## My notes\n' >> "$DS/README.md"; mkdir -p "$DS/scratch"; echo "TIERS = 1" > "$DS/scratch/idea.py"
DSN=$(cygpath -m "$DS" 2>/dev/null || printf '%s' "$DS")
printf '{"hook_event_name":"SessionStart","session_id":"DDDD","cwd":"%s","source":"startup"}' "$DSN" \
  | CLAUDE_PID=5151 python "$ROOT/.claude/tools/checkpoint.py" record >/dev/null 2>&1
mkdir -p "$DS/build"; echo out > "$DS/build/out.txt"   # created by the agent itself after the start
disc() { printf '{"tool_name":"Bash","tool_input":{"command":"%s"},"cwd":"%s"}' "$1" "$DSN" \
  | CLAUDE_PID=5151 python "$H/guard_discard.py" >/dev/null 2>&1; echo $?; }
for c in "rm -rf scratch/" "git restore README.md" "git checkout -- README.md" "git clean -fd" "git reset --hard" \
         "cd scratch && rm idea.py"; do
  check 2 "$(disc "$c")" "the change existed before work started, blocked: $c"
done
for c in "rm -rf build/" "git restore --staged README.md" "SE_ALLOW_DISCARD=1 rm -rf scratch/" "echo 'rm -rf scratch'" "ls scratch"; do
  check 0 "$(disc "$c")" "allowed: $c"
done
( cd "$DS" && git add README.md && git -c user.name=t -c user.email=t@t commit -qm note ) >/dev/null 2>&1
check 0 "$(disc "git restore README.md")" "the user's change is committed: it can be recovered, allowed"
check 2 "$(disc "rm -rf scratch/")" "a draft that is not committed is still blocked"

# ---------- result ----------
echo ""
echo "Passed $pass / Failed $fail"
[ "$fail" -eq 0 ] || exit 1
