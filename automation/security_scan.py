#!/usr/bin/env python3
"""Run available scanners with structured status; never equate skipping with passing."""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys


def scan(repository, selected=('osv', 'trivy'), executor=subprocess.run, which=shutil.which):
    commands = {
        'osv': ['osv-scanner', 'scan', 'source', '--recursive', str(repository)],
        'trivy': ['trivy', 'fs', '--scanners', 'vuln,secret,misconfig', '--exit-code', '1', str(repository)],
    }
    output = []
    for name in selected:
        command = commands[name]
        path = which(command[0])
        if not path:
            output.append({'scanner': name, 'status': 'not-run', 'reason': f'{command[0]} not installed'})
            continue
        try:
            result = executor([path, *command[1:]], check=False, capture_output=True, text=True, timeout=600)
            # Nonzero exit status can mean findings or scanner failure; do not conflate them.
            status = 'completed' if result.returncode == 0 else 'needs-review'
            output.append({'scanner': name, 'status': status, 'exit_code': result.returncode,
                           'stdout': result.stdout[-16000:], 'stderr': result.stderr[-8000:]})
        except (OSError, subprocess.TimeoutExpired) as exc:
            output.append({'scanner': name, 'status': 'error', 'reason': str(exc)})
    return output


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repository', nargs='?', default='.')
    p.add_argument('--scanners', nargs='+', choices=['osv', 'trivy'], default=['osv', 'trivy'])
    p.add_argument('--report', type=pathlib.Path, help='Write JSON report to this path')
    args = p.parse_args(argv)
    repo = pathlib.Path(args.repository).resolve()
    if not repo.is_dir():
        p.error('repository must be an existing directory')
    results = scan(repo, selected=tuple(dict.fromkeys(args.scanners)))
    summary = {'repository': str(repo), 'results': results,
               'policy': 'fail-closed: only all completed/exit-zero means success'}
    rendered = json.dumps(summary, indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + '\n', encoding='utf-8')
        print(f'Report written: {args.report}')
    else:
        print(rendered)
    return 0 if all(x['status'] == 'completed' for x in results) else (2 if any(x['status'] in ('not-run', 'error') for x in results) else 1)


if __name__ == '__main__':
    sys.exit(main())
