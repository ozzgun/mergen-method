#!/usr/bin/env python3
"""Report static instruction size; estimate only, NOT actual model tokens."""
import argparse, json, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parents[1]

def summarize(root=ROOT):
    paths=[*sorted((root/'skills').glob('*/SKILL.md')),*sorted((root/'instructions').glob('*.md'))]
    result=[]
    for p in paths:
        txt=p.read_text(encoding='utf-8'); words=len(re.findall(r'\S+',txt))
        result.append({'file':str(p.relative_to(root)).replace('\\','/'),'characters':len(txt),'words':words,'rough_tokens_4chars':(len(txt)+3)//4})
    return result

def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('--json',action='store_true');p.add_argument('--max-skill-chars',type=int,default=6000)
    a=p.parse_args(argv);rows=summarize();bad=[x for x in rows if x['file'].startswith('skills/') and x['characters']>a.max_skill_chars]
    if a.json:print(json.dumps({'files':rows,'over_budget':bad,'note':'4-character estimate is NOT actual model tokenizer usage'},indent=2))
    else:
        for r in rows:print(f"{r['characters']:>5} chars ~{r['rough_tokens_4chars']:>4} rough tokens  {r['file']}")
        print(f'{len(bad)} skills over budget; estimates exclude model/CLI overhead')
    return 1 if bad else 0
if __name__=='__main__':raise SystemExit(main())
