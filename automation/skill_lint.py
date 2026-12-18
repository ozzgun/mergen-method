#!/usr/bin/env python3
"""Validate portable skills: metadata, references, bounded size and description overlap."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]

def validate(root=ROOT):
    errors=[]; warnings=[]; descriptions={}
    for folder in sorted((root/'skills').iterdir()):
        if not folder.is_dir(): continue
        file=folder/'SKILL.md'
        if not file.is_file(): errors.append(f'{folder.name}: missing SKILL.md');continue
        value=file.read_text(encoding='utf-8')
        match=re.match(r'\A---\n(.*?)\n---\n',value,re.S)
        if not match: errors.append(f'{folder.name}: invalid YAML-style front matter');continue
        fields={}
        for line in match.group(1).splitlines():
            if ':' not in line: errors.append(f'{folder.name}: malformed metadata {line!r}');continue
            key, val=line.split(':',1);fields[key.strip()]=val.strip().strip('"\'')
        name=fields.get('name','');desc=fields.get('description','')
        if name!=folder.name or not re.fullmatch(r'mergen-[a-z0-9]+(?:-[a-z0-9]+)*',name):errors.append(f'{folder.name}: expected matching mergen- skill name')
        if not desc or len(desc)>250:errors.append(f'{folder.name}: description must be 1-250 characters')
        if len(value.splitlines())>90:errors.append(f'{folder.name}: over 90 lines')
        for target in re.findall(r'\]\(([^)]+)\)',value):
            if target.startswith(('http:','https:','#')):continue
            path=(folder/target.split('#',1)[0]).resolve()
            if not path.is_relative_to(folder.resolve()) or not path.exists():errors.append(f'{folder.name}: unresolved/untrusted relative link {target}')
        if desc in descriptions:errors.append(f'{folder.name}: identical trigger description to {descriptions[desc]}')
        descriptions[desc]=folder.name
    names=list(descriptions.items())
    stop={'for','with','and','the','or','to','of','not','a','an','code','project','before','change','changes','when','in','on'}
    for i,(desc_a,name_a) in enumerate(names):
        aa=set(re.findall(r'[a-z]{4,}',desc_a.lower()))-stop
        for desc_b,name_b in names[i+1:]:
            bb=set(re.findall(r'[a-z]{4,}',desc_b.lower()))-stop
            if len(aa&bb)>=5 and len(aa&bb)/max(1,min(len(aa),len(bb)))>.6:
                warnings.append(f'{name_a} / {name_b}: possibly overlapping descriptions')
    return errors,warnings,len(names)

if __name__=='__main__':
    errors,warnings,count=validate()
    for item in warnings: print('WARN:',item)
    for item in errors: print('ERROR:',item,file=sys.stderr)
    print(f'{count} skills checked; {len(errors)} errors, {len(warnings)} warnings')
    sys.exit(1 if errors else 0)
