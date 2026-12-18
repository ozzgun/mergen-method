import json
import contextlib
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'automation'))
import shared_install as shared


class SharedInstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name) / 'home'
        self.documents = [json.loads(p.read_text()) for p in sorted((ROOT / 'adapters').glob('*.json'))]

    def plan(self, **kwargs):
        return shared.plan(ROOT, self.home, self.documents, **kwargs)

    def install(self, **kwargs):
        plan = self.plan(**kwargs)
        shared.apply(plan)
        return plan

    def test_preview_clean_repeat_and_one_canonical_body(self):
        plan = self.plan()
        self.assertFalse(self.home.exists())
        shared.apply(plan)
        skill = self.home / '.agents/skills/mergen-adr-writing'
        link = self.home / '.claude/skills/mergen-adr-writing'
        self.assertTrue(link.is_symlink())
        # Windows may spell the same temporary directory with an 8.3 alias.
        self.assertTrue(link.samefile(skill))
        self.assertFalse((self.home / '.copilot/skills').exists())
        self.assertEqual(self.plan()['changes'], [])
        self.assertEqual(shared.doctor(self.home)['integrity'], 'ok')
        self.assertEqual(shared.doctor(self.home)['native_loading'], 'not-run')

    def test_personal_bytes_survive_update_and_remove(self):
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True)
        original = b'Personal preferences\r\nNo final newline'
        path.write_bytes(original)
        self.install()
        path.write_bytes(path.read_bytes() + b'\r\nLater personal note')
        self.assertEqual(self.plan()['changes'], [])
        shared.apply(self.plan(remove=True))
        self.assertEqual(path.read_bytes(), original + b'\r\nLater personal note')
        self.assertFalse((self.home / '.agents/skills/mergen-adr-writing').exists())

    def test_foreign_skill_and_unowned_marker_block_all_writes(self):
        path = self.home / '.agents/skills/mergen-adr-writing'
        path.mkdir(parents=True)
        (path / 'SKILL.md').write_text('personal')
        with self.assertRaisesRegex(ValueError, 'unowned'):
            self.plan()
        self.assertFalse((self.home / '.agents/mergen').exists())
        shutil.rmtree(path)
        policy = self.home / '.codex/AGENTS.md'
        policy.parent.mkdir()
        policy.write_bytes(shared.BEGIN + b'foreign' + shared.END)
        with self.assertRaisesRegex(ValueError, 'marker'):
            self.plan()

    def test_drift_blocks_update_and_removal(self):
        self.install()
        path = self.home / '.agents/skills/mergen-adr-writing/SKILL.md'
        path.write_text('local customization')
        self.assertEqual(shared.doctor(self.home)['integrity'], 'conflict')
        for remove in (False, True):
            with self.assertRaisesRegex(ValueError, 'drift'):
                self.plan(remove=remove)
        self.assertEqual(path.read_text(), 'local customization')

    def test_modified_block_preserved(self):
        self.install()
        path = self.home / '.codex/AGENTS.md'
        path.write_bytes(path.read_bytes().replace(b'Keep the outcome', b'Change the outcome'))
        with self.assertRaisesRegex(ValueError, 'drift'):
            self.plan(remove=True)

    def test_link_failure_rolls_back_and_copy_is_explicit(self):
        with patch.object(Path, 'symlink_to', side_effect=OSError('links unavailable')):
            with self.assertRaises(OSError):
                self.install()
        self.assertFalse((self.home / '.agents/skills/mergen-adr-writing').exists())
        self.assertFalse(shared.state_path(self.home).exists())
        self.install(copy_links=True)
        self.assertFalse((self.home / '.claude/skills/mergen-adr-writing').is_symlink())
        self.assertIn('copy', {e['method'] for e in shared.read_state(self.home)['entries']})

    @unittest.skipUnless(sys.platform == 'win32', 'Windows ACLs')
    def test_access_failure_restores_instructions_and_rolls_back(self):
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'personal')
        original = shared.windows_access

        def fail(target, previous):
            if target == path:
                raise PermissionError('denied setting access')
            original(target, previous)

        with patch.object(shared, 'windows_access', side_effect=fail):
            with self.assertRaisesRegex(PermissionError, 'denied setting access'):
                self.install(copy_links=True)
        self.assertEqual(path.read_bytes(), b'personal')
        self.assertFalse(shared.state_path(self.home).exists())
        self.assertFalse((self.home / '.agents/skills/mergen-adr-writing').exists())
        self.assertFalse((shared.metadata(self.home) / 'transaction').exists())

    def test_failure_mid_commit_rolls_back_all_targets(self):
        replace = shared.replace
        calls = 0
        def fail(source, target):
            nonlocal calls
            if source.parent.name == 'new':
                calls += 1
                if calls == 3:
                    raise OSError('injected failure')
            return replace(source, target)
        with patch.object(shared, 'replace', side_effect=fail):
            with self.assertRaises(OSError):
                self.install()
        self.assertFalse(shared.state_path(self.home).exists())
        self.assertFalse((self.home / '.agents/skills/mergen-adr-writing').exists())
        self.install()

    def test_interruption_requires_recovery(self):
        replace = shared.replace
        def interrupt(source, target):
            result = replace(source, target)
            if source.parent.name == 'new':
                raise KeyboardInterrupt()
            return result
        with patch.object(shared, 'replace', side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.install()
        with self.assertRaisesRegex(ValueError, 'recover'):
            self.plan()
        shared.recover(self.home)
        self.install()

    def test_upgrade_failure_restores_old_release_then_upgrade_succeeds(self):
        self.install(copy_links=True)
        before = shared.state_path(self.home).read_bytes()
        policy_path = self.home / '.codex/AGENTS.md'
        previous_policy = policy_path.read_bytes()
        source = Path(self.temp.name) / 'release'
        for folder in ('skills', 'instructions', 'automation', 'integrations', 'templates'):
            shutil.copytree(ROOT / folder, source / folder)
        shutil.copyfile(ROOT / 'VERSION', source / 'VERSION')
        with (source / 'instructions/WORKING_CONTRACT.md').open('ab') as output:
            output.write(b'\nNew release guidance.\n')
        upgrade = shared.plan(source, self.home, self.documents)
        replace = shared.replace
        def fail(source, target):
            if source.parent.name == 'new' and target == shared.state_path(self.home):
                raise OSError('state commit failed')
            return replace(source, target)
        with patch.object(shared, 'replace', side_effect=fail):
            with self.assertRaises(OSError):
                shared.apply(upgrade)
        self.assertEqual(shared.state_path(self.home).read_bytes(), before)
        self.assertEqual(policy_path.read_bytes(), previous_policy)
        shared.apply(upgrade)
        self.assertIn(b'New release guidance.', policy_path.read_bytes())
        self.assertEqual(shared.doctor(self.home)['integrity'], 'ok')

    def test_recovery_refuses_post_crash_edits(self):
        replace = shared.replace
        changed = []
        def interrupt(source, target):
            result = replace(source, target)
            if source.parent.name == 'new':
                changed.append(target)
                raise KeyboardInterrupt()
            return result
        with patch.object(shared, 'replace', side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.install(copy_links=True)
        edited = changed[0] / 'docs_lint.py'
        edited.write_text('post-crash customization')
        with self.assertRaisesRegex(ValueError, 'recovery conflict'):
            shared.recover(self.home)
        self.assertEqual(edited.read_text(), 'post-crash customization')

    def test_cli_removal_preview_and_json_doctor(self):
        self.install(copy_links=True)
        before = shared.state_path(self.home).read_bytes()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(shared.main(['--home', str(self.home), '--remove', '--dry-run', '--json']), 0)
        self.assertEqual(json.loads(output.getvalue())['status'], 'preview')
        self.assertEqual(shared.state_path(self.home).read_bytes(), before)
        override = self.home / '.codex/AGENTS.override.md'
        override.write_text('new override')
        self.assertEqual(shared.doctor(self.home)['integrity'], 'conflict')

    def test_helpers_run_from_installed_location(self):
        self.install()
        helpers = self.home / '.agents/mergen/helpers'
        project = Path(self.temp.name) / 'project'
        project.mkdir()
        (project / 'README.md').write_text('hello')
        for helper in ('docs_lint.py', 'framework_inventory.py'):
            result = subprocess.run([sys.executable, '-B', str(helpers / helper), str(project)],
                                    cwd=project, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run([sys.executable, '-B', str(helpers / 'security_scan.py'), '--help'],
                                cwd=project, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_fourth_adapter_and_explicit_config_root(self):
        self.documents = [json.loads((ROOT / 'evals/adapters/example-local.json').read_text())]
        config = Path(self.temp.name) / 'custom config'
        self.install(copy_links=True, config_roots={'example-local': config})
        self.assertTrue((config / 'POLICY.md').exists())
        self.assertTrue((config / 'workflows/mergen-adr-writing/SKILL.md').exists())
        shared.apply(self.plan(remove=True))
        self.assertFalse((config / 'POLICY.md').exists())

    def test_redirected_parent_and_shadowing_are_conflicts(self):
        outside = Path(self.temp.name) / 'outside'
        outside.mkdir()
        self.home.mkdir()
        (self.home / '.agents').symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'redirect'):
            self.plan()
        (self.home / '.agents').unlink()
        override = self.home / '.codex/AGENTS.override.md'
        override.parent.mkdir()
        override.write_text('overrides global policy')
        with self.assertRaisesRegex(ValueError, 'override'):
            self.plan()

    def test_changed_after_preview_is_not_overwritten(self):
        plan = self.plan()
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True)
        path.write_text('arrived after preview')
        with self.assertRaisesRegex(ValueError, 'changed'):
            shared.apply(plan)
        self.assertEqual(path.read_text(), 'arrived after preview')

    def test_unrelated_skill_survives_and_alternative_collision_is_reported(self):
        other = self.home / '.agents/skills/personal/SKILL.md'
        other.parent.mkdir(parents=True)
        other.write_text('personal skill')
        self.install(copy_links=True)
        collision = self.home / '.copilot/skills/mergen-adr-writing/SKILL.md'
        collision.parent.mkdir(parents=True)
        collision.write_text('legacy copy')
        with self.assertRaisesRegex(ValueError, 'alternative skill collision'):
            self.plan()
        self.assertEqual(shared.doctor(self.home)['integrity'], 'conflict')
        shared.apply(self.plan(remove=True))
        self.assertEqual(other.read_text(), 'personal skill')
        self.assertEqual(collision.read_text(), 'legacy copy')

    def test_codex_config_override_keeps_one_user_skill_root(self):
        expected = {f.parent.name for f in (ROOT / 'skills').glob('mergen-*/SKILL.md')}
        self.assertEqual(len(expected), 12)
        for custom in (False, True):
            home = self.home / ('custom' if custom else 'default')
            config = home / ('custom config' if custom else '.codex')
            env = {'CODEX_HOME': str(config)} if custom else {}
            with self.subTest(custom=custom), patch.object(Path, 'home', return_value=home), \
                    patch('os.environ', env), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(shared.main(['--targets', 'codex', '--json']), 0)
                self.assertTrue((config / 'AGENTS.md').is_file())
                self.assertFalse((config / 'skills').exists())
                self.assertFalse((home / '.codex/skills').exists())
                actual = {p.parent.name for p in (home / '.agents/skills').glob('*/SKILL.md')}
                self.assertEqual(actual, expected)
                self.assertEqual(shared.doctor(home)['integrity'], 'ok')

    def test_explicit_home_ignores_live_environment(self):
        with patch('os.environ', {'CODEX_HOME': str(Path(self.temp.name) / 'live')}):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                result = shared.main(['--home', str(self.home), '--targets', 'codex', '--dry-run', '--json'])
        self.assertEqual(result, 0)
        paths = [row['path'] for row in json.loads(output.getvalue())['changes']]
        self.assertIn(str(self.home / '.codex/AGENTS.md'), paths)
        self.assertFalse(self.home.exists())

    def test_managed_copy_drift_and_unavailable_adapter(self):
        self.install(copy_links=True)
        (self.home / '.claude/skills/mergen-adr-writing/SKILL.md').write_text('custom copy')
        with self.assertRaisesRegex(ValueError, 'drift'):
            self.plan()
        other_home = Path(self.temp.name) / 'unavailable'
        document = dict(self.documents[0])
        document['delivery'] = {**document['delivery'], 'instructions': 'native-import'}
        with self.assertRaisesRegex(ValueError, 'unsupported delivery'):
            shared.plan(ROOT, other_home, [document])
        self.assertFalse(other_home.exists())

    def test_redirected_source_skill_is_not_imported(self):
        source = Path(self.temp.name) / 'release'
        source.mkdir()
        (source / 'skills').symlink_to(ROOT / 'skills', target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'redirected'):
            shared.files(source / 'skills')

    def test_existing_instruction_permissions_are_preserved(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX permission bits; Windows ACL qualification remains separate')
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True)
        path.write_text('private preferences')
        path.chmod(0o600)
        self.install(copy_links=True)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)


if __name__ == '__main__':
    unittest.main()
