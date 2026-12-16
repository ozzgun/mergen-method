#!/usr/bin/env python3
"""Create or compare sha256 manifest for skill sources; does not certify trust."""
import argparse,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
def hashes(root=ROOT):
    return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'skills').rglob('*')) if p.is_file() and not p.is_symlink()}
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');p.add_argument('--manifest',default=str(ROOT/'integrations'/'skill-hashes.json'));a=p.parse_args(argv)
    target=pathlib.Path(a.manifest); current=hashes()
    if a.write:
        if target.exists():p.error('manifest exists; review and remove explicitly before regenerating')
        target.write_text(json.dumps({'algorithm':'sha256','files':current},indent=2)+'\n');print(target);return 0
    if not target.exists():print('No trusted manifest; verification NOT RUN',file=sys.stderr);return 2
    doc=json.loads(target.read_text(encoding='utf-8'))
    if doc.get('algorithm')!='sha256' or doc.get('files')!=current:
        print('Skill manifest mismatch: changed, missing, or unexpected files',file=sys.stderr);return 1
    print(f'OK: {len(current)} skill files match the bundled manifest (integrity only)');return 0
if __name__=='__main__':raise SystemExit(main())
