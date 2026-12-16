#!/usr/bin/env python3
"""Check local Markdown links, excluding dependency and generated trees by default."""
import argparse,os,pathlib,re,sys,urllib.parse
LINK=re.compile(r'(?<!!)\[[^\]]*\]\((<[^>]+>|[^)]+)\)')
DEFAULT_EXCLUDES=frozenset({'.git','.hg','.svn','.venv','venv','node_modules',
    '__pycache__','.pytest_cache','.mypy_cache','.ruff_cache','.next',
    'build','dist','coverage','.install'})

def redirected(path):
    # Junction detection is available on newer Python/Windows installations.
    return path.is_symlink() or getattr(path,'is_junction',lambda:False)()

def traversal_error(error):
    raise error  # An unreadable project tree is not a passing scan.

def markdown_files(base,exclude_dirs=(),use_default_excludes=True):
    excluded=set(DEFAULT_EXCLUDES if use_default_excludes else ()) | set(exclude_dirs)
    files=[]
    for current,directories,names in os.walk(base,topdown=True,followlinks=False,onerror=traversal_error):
        folder=pathlib.Path(current)
        directories[:]=sorted(name for name in directories
                              if name not in excluded and not redirected(folder/name))
        files.extend(folder/name for name in names
                     if pathlib.Path(name).suffix.lower()=='.md' and not redirected(folder/name))
    return sorted(files)

def scan(base,exclude_dirs=(),use_default_excludes=True):
    base=pathlib.Path(base)
    issues=[];files=markdown_files(base,exclude_dirs,use_default_excludes)
    for f in files:
        text=f.read_text(encoding='utf-8')
        text=re.sub(r'(?ms)^```.*?^```','',text)
        for m in LINK.finditer(text):
            target=m.group(1).strip().strip('<>').split(' "',1)[0]
            if not target or target.startswith(('#','mailto:','http://','https://','data:')):continue
            location=urllib.parse.unquote(target.split('#',1)[0].split('?',1)[0])
            if not location:continue
            resolved=(f.parent/location).resolve()
            if not resolved.exists():issues.append(f'{f.relative_to(base)}: broken link {target}')
    return files,issues
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',nargs='?',default='docs')
    p.add_argument('--exclude-dir',action='append',default=[],metavar='NAME',
                   help='prune an additional directory name at any depth; repeatable')
    p.add_argument('--no-default-excludes',action='store_true',
                   help='include default-excluded trees for an intentional broader audit')
    args=p.parse_args();base=pathlib.Path(args.directory).resolve()
    if not base.is_dir():p.error('directory not found')
    if any(not name or name in ('.','..') or '/' in name or '\\' in name for name in args.exclude_dir):
        p.error('--exclude-dir expects a directory name, not a path')
    try:
        files,issues=scan(base,args.exclude_dir,not args.no_default_excludes)
    except (OSError,UnicodeError) as error:
        print(f'ERROR: documentation scan incomplete: {error}',file=sys.stderr)
        sys.exit(2)
    for x in issues:print('ERROR:',x,file=sys.stderr)
    print(f'{len(files)} Markdown files checked; {len(issues)} broken links')
    sys.exit(1 if issues else 0)
