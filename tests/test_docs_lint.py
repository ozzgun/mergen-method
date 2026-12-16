import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('docs_lint', ROOT / 'automation/docs_lint.py')
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


class DocumentationScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def test_dependencies_and_generated_trees_are_pruned_before_reading(self):
        self.write('README.md', '[guide](docs/guide.md)')
        self.write('docs/guide.md', '[missing](absent.md)')
        for directory in ('.git', '.venv', 'venv', 'node_modules', 'build', 'dist',
                          '.next', 'coverage', '.install', '__pycache__'):
            path = self.write(directory + '/nested/vendor.md', '')
            path.write_bytes(b'\xff')  # Unreadable files must never be opened.
        files, issues = lint.scan(self.root)
        self.assertEqual({p.relative_to(self.root).as_posix() for p in files}, {'README.md', 'docs/guide.md'})
        self.assertEqual(len(issues), 1)
        self.assertIn('docs/guide.md', issues[0].replace('\\', '/'))

    def test_custom_exclusion_keeps_other_hidden_project_docs(self):
        self.write('vendor-copy/broken.md', '[bad](missing.md)')
        keep = self.write('.project/guide.md', '[bad](missing.md)')
        files, issues = lint.scan(self.root, exclude_dirs=('vendor-copy',))
        self.assertEqual(files, [keep])
        self.assertEqual(len(issues), 1)

    def test_excluded_target_can_be_linked_and_explicitly_scanned(self):
        self.write('README.md', '[generated](dist/report.md)')
        report = self.write('dist/report.md', '[bad](missing.md)')
        self.assertEqual(lint.scan(self.root)[1], [])
        files, issues = lint.scan(self.root / 'dist')
        self.assertEqual(files, [report])
        self.assertEqual(len(issues), 1)

    def test_cli_opt_out_and_custom_exclusion(self):
        self.write('README.md', 'Project documentation')
        self.write('dist/report.md', '[bad](missing.md)')
        self.write('vendor-copy/report.md', '[bad](missing.md)')
        command = [sys.executable, '-B', str(ROOT / 'automation/docs_lint.py'), str(self.root),
                   '--exclude-dir', 'vendor-copy']
        normal = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertEqual(normal.returncode, 0, normal.stderr)
        self.assertIn('1 Markdown files checked', normal.stdout)
        audit = subprocess.run(command + ['--no-default-excludes'], capture_output=True, text=True, timeout=15)
        self.assertEqual(audit.returncode, 1, audit.stderr)
        self.assertIn('2 Markdown files checked', audit.stdout)
        self.assertIn('missing.md', audit.stderr)

    def test_discovered_symlinks_do_not_read_external_docs(self):
        self.write('README.md', 'Project')
        with tempfile.TemporaryDirectory() as outside:
            external = pathlib.Path(outside)
            (external / 'foreign.md').write_bytes(b'\xff')
            try:
                (self.root / 'linked-docs').symlink_to(external, target_is_directory=True)
                (self.root / 'linked.md').symlink_to(external / 'foreign.md')
            except OSError:
                self.skipTest('symlink creation unavailable')
            files, issues = lint.scan(self.root)
            self.assertEqual(files, [self.root / 'README.md'])
            self.assertEqual(issues, [])

    def test_unreadable_project_document_is_not_reported_as_a_pass(self):
        self.write('README.md', '').write_bytes(b'\xff')
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'automation/docs_lint.py'), str(self.root)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertIn('scan incomplete', result.stderr)
        self.assertNotIn('0 broken links', result.stdout)


if __name__ == '__main__':
    unittest.main()
