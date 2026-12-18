"""Release regressions across the CLI, Git checkout and installer boundaries."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'automation'))
import context_recovery
import local_install as local
import shared_install as shared


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.project = self.base / 'sample'
        self.project.mkdir()
        self.home = self.base / 'home'

    def git(self, *args, crlf=False):
        env = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
        for key in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            env.pop(key, None)
        subprocess.run(['git', '-c', 'core.autocrlf=' + str(crlf).lower(),
                        '-c', 'core.safecrlf=false', *args], cwd=self.project,
                       env=env, capture_output=True, check=True, timeout=30)

    def user_cli(self, *args, status=0):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc = shared.main(['--home', str(self.home), '--json', *args])
        self.assertEqual(rc, status, output.getvalue()[:200])
        return json.loads(output.getvalue())

    def test_global_removal_requires_entire_selection(self):
        self.user_cli('--targets', 'codex', 'copilot')
        before = shared.state_path(self.home).read_bytes()
        for args in (['--dry-run'], []):
            self.user_cli('--remove', '--targets', 'codex', *args, status=1)
            self.assertEqual(before, shared.state_path(self.home).read_bytes())
            self.assertEqual(shared.doctor(self.home)['integrity'], 'ok')
        self.user_cli('--remove', '--targets', 'copilot', 'codex')
        self.assertFalse(shared.state_path(self.home).exists())

    def test_git_checkout_round_trip_and_real_drift(self):
        (self.project / 'AGENTS.md').write_bytes(b'Personal line\nNo final newline')
        local.apply(local.plan(ROOT, self.project, ['codex', 'claude', 'copilot'], True))
        self.git('init', '-q')
        self.git('add', '.', crlf=True)
        for crlf in (False, True):
            with self.subTest(crlf=crlf):
                dest = self.base / ('windows' if crlf else 'unix')
                self.git('checkout-index', '--all', '--prefix=' + dest.as_posix() + '/', crlf=crlf)
                instructions = dest / 'AGENTS.md'
                self.assertEqual(b'\r\n' in instructions.read_bytes(), crlf)
                self.assertEqual(local.doctor(dest)['issues'], [])
                self.assertEqual(local.plan(ROOT, dest)['changes'], [])
                skill = dest / '.agents/skills/mergen-adr-writing/SKILL.md'
                for path in (skill, instructions):
                    old = path.read_bytes()
                    path.write_bytes(old.replace(b'Mergen Method', b'Changed') if path == instructions
                                     else old + b'edited')
                    with self.assertRaisesRegex(ValueError, 'drift'):
                        local.plan(ROOT, dest, remove=True)
                    path.write_bytes(old)
                local.apply(local.plan(ROOT, dest, remove=True))
                self.assertEqual(instructions.read_bytes(),
                                 b'Personal line' + (b'\r\n' if crlf else b'\n') + b'No final newline')

    def test_copilot_duplicate_before_and_after_install(self):
        for folder in ('.github', '.claude'):
            with self.subTest(folder=folder):
                project = self.base / ('test' + folder)
                skill = project / folder / 'skills/mergen-change-planning/SKILL.md'
                skill.parent.mkdir(parents=True)
                skill.write_text('custom')
                with self.assertRaisesRegex(ValueError, 'collision'):
                    local.plan(ROOT, project, ['copilot'])
                self.assertFalse(local.state_path(project).exists())
                shutil.rmtree(skill.parent)
                local.apply(local.plan(ROOT, project, ['copilot']))
                skill.parent.mkdir()
                skill.write_text('other')
                self.assertEqual(local.doctor(project)['integrity'], 'conflict')
                with self.assertRaisesRegex(ValueError, 'collision'):
                    local.plan(ROOT, project)
                local.apply(local.plan(ROOT, project, remove=True))
                self.assertEqual(skill.read_text(), 'other')

    def test_instruction_separator_preserves_trailing_personal_cr(self):
        path = self.project / 'AGENTS.md'
        path.write_bytes(b'Personal\r')
        local.apply(local.plan(ROOT, self.project))
        self.assertEqual(local.doctor(self.project)['integrity'], 'ok')
        local.apply(local.plan(ROOT, self.project, remove=True))
        self.assertEqual(path.read_bytes(), b'Personal\r')

    def test_missing_helper_and_manifest_record_are_detected(self):
        self.user_cli()
        local.apply(local.plan(ROOT, self.project))
        for installer, folder in ((local, self.project), (shared, self.home)):
            with self.subTest(scope=installer.__name__):
                path = installer.state_path(folder)
                state = json.loads(path.read_bytes())
                row = next(e for e in state['entries'] if e['path'].endswith('helpers'))
                del row['fingerprint']['files']['docs_lint.py']
                path.write_bytes(shared.encoded(state))
                (folder / '.agents/mergen/helpers/docs_lint.py').unlink()
                self.assertEqual(installer.doctor(folder)['integrity'], 'conflict')

    def test_incomplete_catalog_blocks_both_scopes(self):
        self.user_cli('--targets', 'codex', 'copilot')
        local.apply(local.plan(ROOT, self.project, ['copilot']))
        for installer, folder in ((local, self.project), (shared, self.home)):
            with self.subTest(scope=installer.__name__):
                path = installer.state_path(folder)
                state = json.loads(path.read_bytes())
                state['entries'] = [row for row in state['entries']
                                    if not row['path'].endswith('mergen-change-planning')]
                path.write_bytes(shared.encoded(state))
                shutil.rmtree(folder / '.agents/skills/mergen-change-planning')
                self.assertEqual(installer.doctor(folder)['integrity'], 'conflict')
                with self.assertRaises(ValueError):
                    installer.read_state(folder)

    def test_journal_write_interruption_allows_safe_retry(self):
        original = Path.write_bytes

        def interrupt(path, data):
            if path.name == 'journal.json':
                original(path, data[:10])
                raise KeyboardInterrupt()
            return original(path, data)

        for installer, folder in ((local, self.project), (shared, self.home)):
            with self.subTest(scope=installer.__name__):
                with patch.object(Path, 'write_bytes', interrupt), self.assertRaises(KeyboardInterrupt):
                    if installer is local:
                        local.apply(local.plan(ROOT, folder))
                    else:
                        self.user_cli()
                self.assertFalse((shared.metadata(folder) / 'transaction').exists())
                self.assertFalse(installer.state_path(folder).exists())
                if installer is local:
                    local.apply(local.plan(ROOT, folder))
                else:
                    self.user_cli()
                self.assertEqual(installer.doctor(folder)['integrity'], 'ok')

    def test_handoff_git_unavailable_is_distinct_from_clean(self):
        with patch.object(context_recovery, 'git', return_value=None):
            self.assertFalse(context_recovery.snapshot(self.project)['git_status_available'])
        self.git('init', '-q')
        self.assertTrue(context_recovery.snapshot(self.project)['git_status_available'])

    def test_handoff_preserves_git_columns_and_finds_plan(self):
        self.git('init', '-q')
        source = self.project / 'app.py'
        source.write_bytes(b'original\n')
        self.git('add', 'app.py')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'commit.gpgsign=false', 'commit', '-qm', 'fixture')
        source.write_bytes(b'edited\n')
        (self.project / 'PLAN.md').write_bytes(b'private text')
        (self.project / 'pending.py').write_bytes(b'private text')
        record = context_recovery.snapshot(self.project)
        self.assertEqual(record['tracked_changes'], [' M app.py'])
        self.assertIn('?? pending.py', record['untracked_changes'])
        self.assertIn('PLAN.md', record['context_entry_points'])
        self.assertNotIn('private text', json.dumps(record))
        self.assertTrue(context_recovery.snapshot(self.project, max_entries=1)['untracked_changes_truncated'])
