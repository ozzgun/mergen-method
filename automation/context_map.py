#!/usr/bin/env python3
"""Bounded, read-only inventory of project entry points; no speculative architecture."""
import argparse, pathlib, os, sys
SKIP={'.git','node_modules','.venv','venv','dist','build','target','coverage','.next','.dart_tool','.idea','vendor','__pycache__','.gradle'}
MANIFESTS={'package.json','pnpm-lock.yaml','yarn.lock','package-lock.json','pubspec.yaml','pubspec.lock','Cargo.toml','Cargo.lock','pom.xml','build.gradle','build.gradle.kts','go.mod','go.sum','requirements.txt','pyproject.toml','uv.lock','CMakeLists.txt','vcpkg.json','conanfile.py','Dockerfile','compose.yaml','docker-compose.yml','Gemfile','Gemfile.lock'}
TASK_FILES = {'PLAN.md', 'TASK.md', 'PROGRESS.md'}
INSTRUCTIONS={'AGENTS.md','CLAUDE.md','README.md'} | TASK_FILES

def inventory(repo,max_files=12000,max_depth=5):
    items=[];truncated=False;seen=0
    for base,dirs,files in os.walk(repo, followlinks=False):
        relative=pathlib.Path(base).relative_to(repo);depth=len(relative.parts)
        dirs[:]=sorted(d for d in dirs if d not in SKIP and not d.startswith('.')) if depth<max_depth else []
        for file in sorted(files):
            seen+=1
            if seen>max_files:truncated=True;break
            if file in MANIFESTS|INSTRUCTIONS or (file.endswith('.md') and 'docs' in relative.parts and depth<=3):
                items.append((relative/file).as_posix())
        if truncated:break
    return items,seen,truncated

def report(repo,max_files=12000,max_depth=5):
    files,count,truncated=inventory(repo,max_files,max_depth)
    lines=['# Project evidence map','',f'Repository: `{repo}`','',f'Scanned file entries: {count} (limit {max_files}; max directory depth {max_depth})']
    if truncated:lines.append('**Incomplete inventory: file limit reached.**')
    def section(title,items,limit=40):
        lines.extend(['',f'## {title}'])
        if not items:lines.append('- None observed within bounds')
        else:
            lines.extend('- `'+name+'`' for name in items[:limit])
            if len(items)>limit:lines.append(f'- ... {len(items)-limit} additional entries omitted')
    section('Agent instructions', [f for f in files if f.endswith(('AGENTS.md','CLAUDE.md'))])
    section('Plans and progress', [f for f in files if pathlib.PurePosixPath(f).name in TASK_FILES])
    section('Build and dependency evidence',[f for f in files if pathlib.PurePosixPath(f).name in MANIFESTS])
    section('Documentation entry points',[f for f in files if f.startswith('docs/') and (f.endswith('README.md') or '/architecture/' in f or '/adr/' in f)],30)
    lines += ['', '## Next steps','- Read only instruction files relevant to the affected paths.','- Inspect manifests to establish exact installed versions.','- Find affected symbols and adjacent tests before editing.','- Consult applicable accepted ADRs; this inventory does **not** infer component ownership.','']
    return '\n'.join(lines)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('repository',nargs='?',default='.')
    p.add_argument('--max-files',type=int,default=12000)
    p.add_argument('--max-depth',type=int,default=5)
    p.add_argument('--out',help='Optional output Markdown path; default stdout')
    args=p.parse_args()
    repo=pathlib.Path(args.repository).resolve()
    if not repo.is_dir() or args.max_files<1 or args.max_depth<1:p.error('valid repo and positive bounds required')
    text=report(repo,args.max_files,args.max_depth)
    if args.out:
        out=pathlib.Path(args.out).resolve()
        if out.exists():p.error('output exists; refusing to overwrite')
        out.parent.mkdir(parents=True,exist_ok=True);out.write_text(text,encoding='utf-8')
        print(out)
    else:print(text)
    return 0
if __name__=='__main__':sys.exit(main())
