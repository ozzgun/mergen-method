import importlib.util
import json
import pathlib
import tempfile
import sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"automation"))
import unittest
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class AutomationTests(unittest.TestCase):
    def test_hash_manifest_and_tamper(self):
        m=load('provenance','automation/skill_provenance.py')
        stored=json.loads((ROOT/'integrations/skill-hashes.json').read_text())
        self.assertEqual(stored['files'],m.hashes())
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(m.main(['--manifest',str(ROOT/'integrations/skill-hashes.json')]),0)
            bad=pathlib.Path(t)/'bad.json';bad.write_text(json.dumps({'algorithm':'sha256','files':{}}))
            self.assertEqual(m.main(['--manifest',str(bad)]),1)
    def test_context_handoff_no_file_contents(self):
        m=load('context_recovery','automation/context_recovery.py')
        with tempfile.TemporaryDirectory() as t:
            repo=pathlib.Path(t);(repo/'AGENTS.md').write_text('SECRET_MARKER_DO_NOT_COPY')
            d=m.snapshot(repo)
            self.assertIn('AGENTS.md',d['context_entry_points'])
            self.assertNotIn('SECRET_MARKER_DO_NOT_COPY',json.dumps(d))
            self.assertIn('inventory_truncated',d)
    def test_framework_declared_not_verified(self):
        m=load('framework_inventory','automation/framework_inventory.py')
        with tempfile.TemporaryDirectory() as t:
            repo=pathlib.Path(t)
            (repo/'package.json').write_text(json.dumps({'dependencies':{'react':'^19.0.0','next':'^15.0.0','something':'1'}}))
            rows=m.inspect(repo)['declared_versions']
            self.assertEqual({r['package'] for r in rows},{'react','next'})
            self.assertTrue(all(not r['verified_installed'] for r in rows))
    def test_tokens_are_static_estimates(self):
        m=load('token_budget','automation/token_budget.py')
        self.assertEqual(len([r for r in m.summarize() if r['file'].startswith('skills/')]),12)
        self.assertEqual(m.main(['--max-skill-chars','2000']),0)
        self.assertEqual(m.main(['--max-skill-chars','50']),1)
    def test_eval_default_does_not_run_commands(self):
        m=load('agent_eval','automation/agent_eval.py')
        with patch.object(m.subprocess,'run',side_effect=AssertionError('must not execute')):
            self.assertEqual(m.main(['--agent','codex','--repo',str(ROOT)]),0)
    def test_eval_parse_claude_and_codex(self):
        m=load('agent_eval_parse','automation/agent_eval.py')
        answer,usage=m.extract('claude',json.dumps({'result':'Read the ADR','usage':{'input_tokens':12}}))
        self.assertEqual(answer,'Read the ADR');self.assertEqual(usage['input_tokens'],12)
        raw='\n'.join([json.dumps({'type':'item.completed','item':{'type':'agent_message','text':'Read docs'}}),json.dumps({'type':'turn.completed','usage':{'input_tokens':17}})])
        answer,usage=m.extract('codex',raw)
        self.assertEqual(answer,'Read docs');self.assertEqual(usage['input_tokens'],17)
    def test_eval_mock_execute(self):
        m=load('agent_eval_mock','automation/agent_eval.py')
        from subprocess import CompletedProcess
        with tempfile.TemporaryDirectory() as t:
            c=pathlib.Path(t)/'cases.json';c.write_text(json.dumps([{'id':'one','kind':'read-only','task':'test only','signals':['yes']}]))
            r=pathlib.Path(t)/'results.json'
            with patch.object(m.shutil,'which',return_value='/bin/fake'),patch.object(m.subprocess,'run',return_value=CompletedProcess([],0,stdout=json.dumps({'result':'yes','usage':{'input_tokens':8}}),stderr='')):
                self.assertEqual(m.main(['--agent','claude','--execute','--repo',str(ROOT),'--cases',str(c),'--output',str(r)]),0)
            self.assertEqual(json.loads(r.read_text())['results'][0]['matched_signals'],['yes'])
            self.assertIn('caution',json.loads(r.read_text()))

if __name__=='__main__':unittest.main()
