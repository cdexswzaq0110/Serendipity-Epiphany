#!/usr/bin/env bash
# Bootstrap completion check: turns the checkboxes in new_project_bootstrap.md into something that runs.
#
# Why mechanize it: checkboxes depend on people remembering, and **missing the first one (version control) is
# irreversible**. When this setup was brought into its first real project on 2026-09-02, git init had not been
# run yet, and a file destroyed by a tool had to be rewritten from scratch (docs/lessons/0004).
#
# Usage: bash templates/_meta/bootstrap_check.sh [path to the new project]
#        Without a path it checks the current directory.
set -uo pipefail

ROOT="${1:-$PWD}"
pass=0
fail=0

ok()   { pass=$((pass+1)); printf '  ok    %s\n' "$1"; }
bad()  { fail=$((fail+1)); printf '  FAIL  %s\n' "$1"; [ -n "${2:-}" ] && printf '        → %s\n' "$2"; }

printf 'Checking %s\n\n' "$ROOT"

# 1. Version control (first, because failing it is irreversible)
# Note: `git rev-parse` **searches parent directories**, so it succeeds if any ancestor is a repo.
# Compare the toplevel with this directory itself, or a project without git init would pass by mistake.
root_abs=$(cd "$ROOT" 2>/dev/null && pwd -P)
top=$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null)
top_abs=$(cd "$top" 2>/dev/null && pwd -P)
if [ -n "$top_abs" ] && [ "$top_abs" = "$root_abs" ]; then
  ok "git init done (the repo root is this project)"
  if [ -n "$(git -C "$ROOT" log --oneline -1 2>/dev/null)" ]; then
    ok "at least one commit exists"
  else
    bad "no commit yet" "git add -A && git commit -m 'chore: bootstrap'"
  fi
elif [ -n "$top_abs" ]; then
  bad "this directory is not a repo itself (it is covered by $top_abs above it)" \
      "run git init in this directory; borrowing a parent's version control is the same as having none"
else
  bad "not a git repo" "run git init first; missing this one is irreversible, see docs/lessons/0004"
fi

# 2. The inherited setup
[ -d "$ROOT/.claude" ] && ok ".claude/ was copied" || bad ".claude/ does not exist"
missing=""
for r in core-rules dispatch evidence-grades git-workflow register thinking-boundary; do
  [ -f "$ROOT/.claude/rules/$r.md" ] || missing="$missing $r"
done
[ -z "$missing" ] && ok "all six always-on rules are in rules/" || bad "missing from rules/:$missing"

# 3. The project's own output
[ -f "$ROOT/CLAUDE.md" ] && ok "the project's CLAUDE.md exists" || bad "CLAUDE.md is missing"
if [ -f "$ROOT/CONTEXT.md" ]; then
  # Count defined terms: "**Term**:" entries as in templates/CONTEXT.md, not the <Term> placeholders
  terms=$(grep -cE '^\*\*[^<*][^*]*\*\*' "$ROOT/CONTEXT.md" 2>/dev/null)
  if [ "${terms:-0}" -ge 3 ]; then ok "CONTEXT.md has content ($terms terms)"
  else bad "CONTEXT.md is too empty (${terms:-0} terms)" "fill in at least three to five terms you will really use"; fi
else
  bad "CONTEXT.md is missing"
fi
[ -d "$ROOT/docs/lessons" ] && ok "docs/lessons/ exists" || bad "docs/lessons/ is missing"

# 4. Sensitive files stay out of version control
if [ -f "$ROOT/.gitignore" ] && grep -q "settings.local.json" "$ROOT/.gitignore"; then
  ok ".gitignore includes settings.local.json"
else
  bad ".gitignore does not block .claude/settings.local.json"
fi

# 5. This one did not need to be copied
if [ -f "$ROOT/templates/_meta/new_project_bootstrap.md" ] && [ "$ROOT" != "$PWD" ]; then
  printf '  note  the new project still has the bootstrap documents; templates you do not use can be deleted\n'
fi

printf '\nPassed %s / Failed %s\n' "$pass" "$fail"
[ "$fail" -eq 0 ] || exit 1
