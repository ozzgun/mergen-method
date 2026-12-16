#!/usr/bin/env python3
"""Create a bounded session handoff from repository metadata, without source contents."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

# Keep bytecode out of the installed helper catalog.
sys.dont_write_bytecode = True
from context_map import inventory, TASK_FILES


def git(repo, *args):
    try:
        result = subprocess.run(['git', '--no-optional-locks', '-C', str(repo), *args],
                                capture_output=True, text=True, encoding='utf-8',
                                errors='replace', timeout=12, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    # In porcelain format the first two columns encode index and worktree state.
    return result.stdout.rstrip('\r\n') if result.returncode == 0 else None


def bounded(rows, limit):
    selected = []
    remaining = 8000
    for row in rows:
        if len(selected) >= limit or len(row) > remaining:
            return selected, True
        selected.append(row)
        remaining -= len(row)
    return selected, False


def snapshot(repo, max_entries=35):
    repo = Path(repo).resolve()
    if not repo.is_dir():
        raise ValueError('repository does not exist')
    files, _, truncated = inventory(repo, max_files=3000, max_depth=4)
    status = git(repo, 'status', '--porcelain=v1', '--untracked-files=normal')
    rows = (status or '').splitlines()
    tracked, more_tracked = bounded((r for r in rows if not r.startswith('?? ')), max_entries)
    untracked, more_untracked = bounded((r for r in rows if r.startswith('?? ')), max_entries)
    points = [f for f in files if Path(f).name in TASK_FILES or
              f.endswith(('AGENTS.md', 'CLAUDE.md')) or
              f.startswith(('docs/adr/', 'docs/architecture/'))]
    points.sort(key=lambda f: f not in TASK_FILES)
    entries, more_entries = bounded(points, max_entries)
    return {
        'schema_version': 1, 'generated_at': datetime.now(timezone.utc).isoformat(),
        'repository': str(repo), 'branch': git(repo, 'branch', '--show-current'),
        'head': git(repo, 'rev-parse', '--short', 'HEAD'),
        'git_status_available': status is not None,
        'tracked_changes': tracked, 'tracked_changes_truncated': more_tracked,
        'untracked_changes': untracked, 'untracked_changes_truncated': more_untracked,
        'context_entry_points': entries, 'inventory_truncated': truncated or more_entries,
        'next_session': 'Read relevant instructions and the current plan. Verify tracked and untracked work before resuming.'
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', nargs='?', default='.')
    parser.add_argument('--output', help='New JSON destination')
    args = parser.parse_args(argv)
    raw = json.dumps(snapshot(args.repo), indent=2) + '\n'
    if args.output:
        try:
            with Path(args.output).open('x', encoding='utf-8') as stream:
                stream.write(raw)
        except FileExistsError:
            parser.error('destination exists; refuse overwrite')
        print(args.output)
    else:
        print(raw, end='')
    return 0


if __name__ == '__main__':
    sys.exit(main())
