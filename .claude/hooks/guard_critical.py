import datetime, os, sys
try:
    from hooklib import command, git, is_git_cmd, mode_result, run_gate
except Exception as error:  # the shared rules are missing: fail in the safe direction
    print(f"[guard-critical] cannot load hooklib ({error}), so it is unknown whether this is destructive. Blocking.", file=sys.stderr)
    raise SystemExit(2)

MODE_ENV = "SE_GUARD_CRITICAL_MODE"
DEFAULT_MODE = "block"
DESTRUCTIVE = r"reset\s+.*--hard|push\s+.*(?:--force|-f(?:\s|$))|branch\s+.*-D(?:\s|$)|rebase(?:\s|$)"

def gate(payload, root):
    if not is_git_cmd(command(payload), DESTRUCTIVE): return 0
    if git(root, "rev-parse", "--is-inside-work-tree").returncode: return 0
    rev = git(root, "rev-parse", "HEAD")
    if rev.returncode: return 0
    head = rev.stdout.strip()
    tags = git(root, "tag", "--points-at", head, "--list", "backup/*")
    if tags.stdout.strip(): return 0
    branch = git(root, "branch", "--show-current").stdout.strip() or "detached"
    short = head[:7]
    suggested = f"backup/{branch}-{datetime.date.today().isoformat()}"
    mode = os.environ.get(MODE_ENV, DEFAULT_MODE)
    print(f"[guard-critical] Create a backup tag before a destructive git operation.\n\nNo backup/* tag points to the current HEAD ({short}). Run first:\n  git tag -a \"{suggested}\" -m \"safety snapshot, tip {short}\"\n\nTo recover:\n  git reset --hard \"{suggested}\"\n\n(current mode: {mode})", file=sys.stderr)
    return mode_result(mode)

if __name__ == "__main__": raise SystemExit(run_gate("guard-critical", gate))
