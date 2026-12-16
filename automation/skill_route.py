#!/usr/bin/env python3
"""Explainable keyword-based skill routing diagnostic; NOT agent runtime routing."""
import argparse,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]
# A trailing * explicitly allows word suffixes; other phrases match whole words.
KEYWORDS={
'adr-writing':['adr','architecture decision','supersed*','contract decision'],
'systematic-debugging':['debug*','fails','failing','root cause','crash*','regression*'],
'change-planning':['plan','cross-service','cross-module','redesign','milestone*',
                   'choose a tech stack','select a technology stack','product brief'],
'code-review':['review','pull request','diff','pr feedback'],
'test-design':['unit test','integration test','test cases','coverage','tests for'],
'secure-coding':['authorization','permission*','sanitiz*','encrypt*'],
'security-review':['threat model','security review','audit endpoint','attack surface'],
'dependency-security':['vulnerable dependenc*','advisories','lockfile*','cve*','supply chain scan'],
'documentation-management':['documentation','runbook','markdown','broken links','docs update'],
'knowledge-capture':['verified recurring','remember finding','knowledge','next session'],
'framework-best-practices':['react api','framework version','installed version','deprecated api','migration guide'],
'database-migration':['database schema migration','schema migration','data migration','expand contract'],
}
PRODUCT_GOAL = re.compile(
    r'\b(?:(?:build|make|create|deliver|implement) (?:me |us )?'
    r'(?:an? |(?:the |our )?(?:complete|full|entire|new) )|'
    r'complete (?:the|our) |idea for an? )'
    r'(?:(?!(?:of|in|for|existing|release|with)\b)[\w-]+,? ){0,5}'
    r'(?:product|app|application|platform|tool)\b'
    r'(?! (?:name|label|title|icon|button)\b)'
)

def suggest(query):
    q=query.lower();scores=[]
    for name,phrases in KEYWORDS.items():
        score=sum(2 if ' ' in p else 1 for p in phrases
                  if re.search(r'(?<!\w)' + re.escape(p.rstrip('*'))
                               + ('' if p.endswith('*') else r'(?!\w)'), q))
        if name=='change-planning' and PRODUCT_GOAL.search(q):score+=2
        if score:scores.append((score,name))
    return sorted(scores,key=lambda x:(-x[0],x[1]))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='*');p.add_argument('--eval',action='store_true');args=p.parse_args()
    if args.eval:
        cases=json.loads((ROOT/'evals'/'routing_cases.json').read_text(encoding='utf-8'))
        ok=0
        for case in cases:
            found=[x[1] for x in suggest(case['query'])]
            passed=((found[0] if found else None)==case['expected']
                    and not (set(found) & set(case.get('excluded', []))))
            ok+=passed
            if not passed:print('MISS:',case['expected'], '=>',found[:2], '|',case['query'])
        print(f'{ok}/{len(cases)} diagnostic cases matched (top-1/no-match and exclusions)')
        return 0 if ok==len(cases) else 1
    if not args.query:p.error('provide a query or --eval')
    print('Diagnostic candidates only; hosts choose skills independently. Do not load every match.')
    for score,name in suggest(' '.join(args.query))[:3]:print(f'{name} (keyword score {score})')
    return 0
if __name__=='__main__':raise SystemExit(main())
