import os, re, sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass

MAX = 10


def root():
    return Path(os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())

DEFAULT_MODE='always'
def main():
    if os.environ.get('SE_EVAL'):return 0
    project=root(); home=__import__('pathlib').Path(os.environ.get('SERENDIPITY_HOME',__import__('pathlib').Path.home()/'.claude/serendipity'))
    gi=home/'lessons/INDEX.md'; li=project/'docs/lessons/INDEX.md'
    rows=[x for x in gi.read_text(encoding='utf-8').splitlines() if re.match(r'^\| \[G\d+',x)] if gi.is_file() else []
    local=sum(bool(re.match(r'^\| \[L\d+',x)) for x in li.read_text(encoding='utf-8').splitlines()) if li.is_file() else 0
    if not rows and not local:return 0
    print(f'[Serendipity] Lesson ledger: {local} in this project, {len(rows)} across projects.')
    if rows:
        print('Across projects (each one hit independently in at least two projects):')
        for row in rows[:MAX]:
            m=re.match(r'^\| \[(G\d+)\]\([^)]*\) \| ([^|]*)\|',row)
            if m:print(f'  {m.group(1)} {m.group(2)}')
        if len(rows) > MAX:print(f'  ... and {len(rows) - MAX} more. Search with lessons.py list --tag <keyword>')
    print('If the task feels familiar, use the recall mode of se-epiphany. If the field is completely new, use se-acquire.')
    return 0
if __name__=='__main__':raise SystemExit(main())
