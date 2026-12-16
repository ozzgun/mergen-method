#!/usr/bin/env python3
"""Detect declared framework constraints from local manifests only; no network or unsafe execution."""
import argparse,json,pathlib,re

def inspect(repo):
    root=pathlib.Path(repo).resolve(); out=[]
    pkg=root/'package.json'
    if pkg.is_file() and pkg.stat().st_size<=1024*1024:
        try:
            d=json.loads(pkg.read_text(encoding='utf-8'))
            for typ in ('dependencies','devDependencies'):
                for name,version in d.get(typ,{}).items():
                    if name in {'react','react-dom','next','typescript','vite','vue','angular','@angular/core','eslint'}:
                        out.append({'ecosystem':'npm','package':name,'declared':str(version),'source':'package.json','verified_installed':False})
        except (ValueError,UnicodeError):pass
    pub=root/'pubspec.yaml'
    if pub.is_file() and pub.stat().st_size<=1024*1024:
        for m in re.finditer(r'(?m)^\s{2}(flutter|flutter_bloc|riverpod|flutter_riverpod|go_router):\s*([^#\n]*)',pub.read_text(encoding='utf-8'),re.I):
            out.append({'ecosystem':'dart','package':m.group(1),'declared':m.group(2).strip(),'source':'pubspec.yaml','verified_installed':False})
    return {'repository':str(root),'declared_versions':out,'caution':'Manifest declarations are not resolved installed versions. Inspect lockfiles/toolchain and version-specific official docs before recommending changes.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('repo',nargs='?',default='.');a=p.parse_args()
    print(json.dumps(inspect(a.repo),indent=2));return 0
if __name__=='__main__':raise SystemExit(main())
