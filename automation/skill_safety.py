#!/usr/bin/env python3
"""Optional NVIDIA SkillSpector integration. Never installs software automatically."""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report', default='skillspector-report.json')
    args=p.parse_args(argv)
    executable=shutil.which('skillspector')
    report=pathlib.Path(args.report)
    if not executable:
        payload={'tool':'skillspector','status':'not-run','reason':'skillspector not installed; see official NVIDIA repository'}
        report.write_text(json.dumps(payload,indent=2)+'\n')
        print(json.dumps(payload))
        return 2
    command=[executable,'scan',str(pathlib.Path(__file__).resolve().parents[1]/'skills'),'--recursive','--no-llm','--format','json','--output',str(report)]
    try:
        run=subprocess.run(command,check=False,timeout=900)
    except (OSError,subprocess.TimeoutExpired) as exc:
        print(f'SkillSpector scan error: {exc}',file=sys.stderr)
        return 2
    if run.returncode:
        print(f'SkillSpector nonzero exit: {run.returncode}; inspect {report}',file=sys.stderr)
    return run.returncode

if __name__=='__main__':sys.exit(main())
