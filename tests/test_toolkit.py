import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

def load(name, rel):
    spec=importlib.util.spec_from_file_location(name,ROOT/rel)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class ToolkitTests(unittest.TestCase):
    def test_skill_lint(self):
        m=load('skill_lint','automation/skill_lint.py')
        errors,warnings,count=m.validate(ROOT)
        self.assertEqual(errors,[])
        self.assertEqual(count,12)

    def test_router_cases(self):
        import json
        m=load('skill_route','automation/skill_route.py')
        cases=json.loads((ROOT/'evals/routing_cases.json').read_text())
        for case in cases:
            with self.subTest(case=case['query']):
                found = [name for _, name in m.suggest(case['query'])]
                self.assertEqual(found[0] if found else None, case['expected'])
                self.assertFalse(set(found) & set(case.get('excluded', [])))

    def test_context_map_bounded_no_inferred_architecture(self):
        m=load('context_map','automation/context_map.py')
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'AGENTS.md').write_text('hello')
            (root/'package.json').write_text('{}')
            (root/'node_modules').mkdir();(root/'node_modules'/'package.json').write_text('{}')
            output=m.report(root)
            self.assertIn('AGENTS.md',output)
            self.assertEqual(output.count('`package.json`'),1)
            self.assertIn('does **not** infer component ownership',output)

    def test_docs_lint(self):
        m=load('docs_lint','automation/docs_lint.py')
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'a.md').write_text('[ok](b.md) [bad](missing.md)')
            (root/'b.md').write_text('exists')
            _,issues=m.scan(root)
            self.assertEqual(len(issues),1)
            self.assertIn('missing.md',issues[0])

    def test_security_report_no_scanner_is_not_success(self):
        m=load('security_scan_test','automation/security_scan.py')
        with tempfile.TemporaryDirectory() as t:
            result=m.scan(pathlib.Path(t),which=lambda _: None)
            self.assertEqual([r['status'] for r in result],['not-run','not-run'])

    def test_security_report_nonzero_needs_review(self):
        m=load('security_scan_exit','automation/security_scan.py')
        from subprocess import CompletedProcess
        result=m.scan(ROOT, selected=('trivy',),which=lambda _: '/bin/mock',
                      executor=lambda *a,**kw: CompletedProcess(a[0],1,stdout='finding',stderr=''))
        self.assertEqual(result[0]['status'],'needs-review')
