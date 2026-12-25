"""PreToolUse gate (on git commit): maintenance contract #1, "the router does not lie".

Two modes, chosen from the project:
- **canonical mode** (Serendipity itself: has `skills/` and `scripts/sync_skills.py`):
  1. Core and extended directories in `skills/` vs `skills/INDEX.md`. A directory that is not mentioned is
     missing; a `se-*` in backticks without a directory is stale
  2. Every `/se-xxx` in an always-on file must exist in the installed `.claude/skills/`
  3. `.claude/skills/` must equal the flat projection of the canonical source (content hashes only, not
     provenance fields such as source_commit)
- **installed mode** (brought into another project by /se-bootstrap, with only `.claude/`): checks the
  directories in `.claude/skills/` vs `.claude/skills/INDEX.md`, and every `/se-xxx` in always-on files.

Skipped when this change touches no routing file (a full scan takes over a second on Windows, measured in the
2026-09-24 benchmark).
"""
import os
import re
import sys
from pathlib import Path

MODE_ENV = "SE_CHECK_ROUTER_MODE"
DEFAULT_MODE = "block"
WATCH = re.compile(r"^(?:skills/|\.claude/(?:skills/|rules/|CLAUDE\.md$)|CLAUDE\.md$|scripts/sync_skills\.py$)")

try:
    from hooklib import changed_paths, command, is_git_cmd, load_sync, mode_result, run_gate
except Exception as error:  # the shared rules are missing: fail in the safe direction
    print(f"[check-router] cannot load hooklib ({error}), so nothing can be decided. Blocking. Repair .claude/hooks/hooklib.py, then commit.", file=sys.stderr)
    raise SystemExit(2)


def skill_dirs(base: Path) -> set[str]:
    return {p.name for p in base.iterdir() if p.is_dir() and p.name != "extended"} if base.is_dir() else set()


def index_problems(dirs: set[str], index: Path) -> tuple[list[str], list[str]]:
    text = index.read_text(encoding="utf-8")
    listed = set(re.findall(r"`(se-[a-z0-9-]+)`", text))
    missing = sorted(d for d in dirs if d not in text)
    stale = sorted(listed - dirs)
    return missing, stale


def drift(root: Path, canonical: Path, installed: Path) -> list[str]:
    sync = load_sync(root)
    pairs, _skipped = sync.flat_plan(canonical)
    expected = {dst: sync.file_hash(canonical / src) for src, dst in pairs}
    manifest, problems = sync.load_manifest(installed)
    if manifest is None or problems:
        return [f"manifest: {p}" for p in problems] or ["cannot read the manifest"]
    recorded = {f["path"]: f["sha256"] for f in manifest["files"] if isinstance(f, dict)}
    out = [f"missing: {p}" for p in sorted(expected.keys() - recorded.keys())]
    out += [f"extra: {p}" for p in sorted(recorded.keys() - expected.keys())]
    out += [f"manifest differs from canonical: {p}" for p in sorted(expected.keys() & recorded.keys()) if expected[p] != recorded[p]]
    out += [f"installed file was edited: {p}" for p in sorted(expected) if (installed / p).is_file() and sync.file_hash(installed / p) != expected[p]]
    return out


def gate(payload, root: Path) -> int:
    if not is_git_cmd(command(payload), r"commit"):
        return 0
    changed = changed_paths(root)
    if changed is not None and not any(WATCH.search(p.replace("\\", "/")) for p in changed):
        return 0
    canonical, installed = root / "skills", root / ".claude" / "skills"
    canonical_mode = (canonical / "INDEX.md").is_file() and (root / "scripts" / "sync_skills.py").is_file()
    if canonical_mode:
        dirs = skill_dirs(canonical) | skill_dirs(canonical / "extended")
        missing, stale = index_problems(dirs, canonical / "INDEX.md")
        moved = drift(root, canonical, installed) if installed.is_dir() else [".claude/skills is not installed yet"]
    elif (installed / "INDEX.md").is_file():
        missing, stale = index_problems(skill_dirs(installed), installed / "INDEX.md")
        moved = []
    else:
        return 0  # not a project that uses this setup
    dangling = []
    for f in [root / "CLAUDE.md", root / ".claude" / "CLAUDE.md", *sorted((root / ".claude" / "rules").glob("*.md"))]:
        if f.is_file():
            for name in sorted(set(re.findall(r"/(se-[a-z0-9-]+)", f.read_text(encoding="utf-8")))):
                if not (installed / name).is_dir():
                    dangling.append(f"{f.name}:{name}")
    if not (missing or stale or dangling or moved):
        return 0
    mode = os.environ.get(MODE_ENV, DEFAULT_MODE)
    where = "skills/INDEX.md" if canonical_mode else ".claude/skills/INDEX.md"
    print("[check-router] Maintenance contract #1 violated: the router does not match the actual directories.", file=sys.stderr)
    if missing:
        print(f"  Directory exists but is not listed in {where}: {' '.join(missing)}", file=sys.stderr)
    if stale:
        print(f"  Mentioned in {where} but the directory does not exist: {' '.join(stale)}", file=sys.stderr)
    if dangling:
        print(f"  An always-on file points to a skill that does not exist: {' '.join(dangling)}", file=sys.stderr)
    if moved:
        print("  .claude/skills does not match the flat projection of the canonical source:", *moved[:10], sep="\n    ", file=sys.stderr)
        print("  Sync again: python scripts/sync_skills.py build --out <temp folder>, then install --bundle <temp folder> --dest .claude/skills --layout flat", file=sys.stderr)
    print(f"(enforced by .claude/hooks/check_router.py; current mode: {mode})", file=sys.stderr)
    return mode_result(mode)


if __name__ == "__main__":
    raise SystemExit(run_gate("check-router", gate))
