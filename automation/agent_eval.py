#!/usr/bin/env python3
"""Opt-in real-CLI read-only evaluation. Model calls may cost money; never auto-run in CI."""
import argparse,datetime,json,pathlib,shutil,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[1]

def commands(agent,task):
    if agent=='claude':return ['claude','-p',task,'--output-format','json','--max-turns','3','--permission-mode','plan']
    # Codex read-only sandbox; CLI version-specific options should be verified by user.
    return ['codex','exec','--sandbox','read-only','--json',task]

def extract(agent,raw):
    if agent=='claude':
        try:
            doc=json.loads(raw)
            return (str(doc.get('result','')),doc.get('usage',{}))
        except ValueError:return raw,{}
    pieces=[];usage={}
    for line in raw.splitlines():
        try: obj=json.loads(line)
        except ValueError:continue
        if obj.get('type')=='item.completed':
            item=obj.get('item',{})
            if item.get('type')=='agent_message':pieces.append(item.get('text',''))
        if obj.get('type')=='turn.completed':usage=obj.get('usage',{})
    return '\n'.join(pieces),usage

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--agent',choices=['claude','codex'],required=True)
    p.add_argument('--repo',default='.')
    p.add_argument('--execute',action='store_true',help='Consent to model calls and their possible charges')
    p.add_argument('--cases',default=str(ROOT/'evals'/'agent_cases.json'))
    p.add_argument('--output',help='JSON report; refuse overwrite')
    p.add_argument('--timeout',type=int,default=180)
    a=p.parse_args(argv);repo=pathlib.Path(a.repo).resolve();cases=json.loads(pathlib.Path(a.cases).read_text(encoding='utf-8'))
    if not repo.is_dir() or a.timeout<1:p.error('invalid repo or timeout')
    if not a.execute:
        print(json.dumps({'status':'not-run','agent':a.agent,'repo':str(repo),'cases':[x['id'] for x in cases],
           'reason':'dry run; pass --execute to authorize local CLI model calls'},indent=2));return 0
    if not shutil.which(a.agent):
        print(f'{a.agent} CLI not installed or not on PATH',file=sys.stderr);return 2
    results=[]
    for case in cases:
        if case.get('kind')!='read-only':p.error('unsafe case type; only read-only supported')
        cmd=commands(a.agent,case['task']);start=time.monotonic()
        try:
            cp=subprocess.run(cmd,cwd=repo,capture_output=True,text=True,timeout=a.timeout,check=False)
            output,usage=extract(a.agent,cp.stdout)
            signals=[s for s in case.get('signals',[]) if s.lower() in output.lower()]
            results.append({'id':case['id'],'exit_code':cp.returncode,'elapsed_seconds':round(time.monotonic()-start,2),
                'matched_signals':signals,'signals_total':len(case.get('signals',[])),
                'usage_reported_by_cli':usage,'answer_excerpt':output[:1200],
                'stderr_excerpt':cp.stderr[:350],
                'warning':'Signal matching is a weak diagnostic, not proof of skill activation or correctness.'})
        except subprocess.TimeoutExpired:
            results.append({'id':case['id'],'status':'timeout','elapsed_seconds':a.timeout})
    report={'agent':a.agent,'repo':str(repo),'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'mode':'read-only','results':results,'caution':'No skill activation trace is validated; output signals are not performance certification.'}
    out=json.dumps(report,indent=2)+'\n'
    if a.output:
        dest=pathlib.Path(a.output)
        if dest.exists():p.error('report already exists; refuse overwrite')
        dest.write_text(out,encoding='utf-8');print(dest)
    else:print(out)
    return 1 if any('exit_code' not in x or x['exit_code'] for x in results) else 0
if __name__=='__main__':raise SystemExit(main())
