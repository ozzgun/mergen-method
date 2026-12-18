import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'automation'))
import qualify_loading as qualification


class LoadingQualificationTests(unittest.TestCase):
    def test_environment_drops_user_configuration_and_secrets(self):
        home = Path(tempfile.gettempdir()) / 'isolated-home'
        with patch('os.environ', {'CODEX_HOME': 'live', 'OPENAI_API_KEY': 'secret',
                                  'COPILOT_CUSTOM_INSTRUCTIONS_DIRS': 'live',
                                  'CLAUDE_CONFIG_DIR': 'live', 'NODE_OPTIONS': '--require live'}):
            env = qualification.environment(home)
        self.assertNotIn('OPENAI_API_KEY', env)
        self.assertNotIn('NODE_OPTIONS', env)
        self.assertNotIn('COPILOT_CUSTOM_INSTRUCTIONS_DIRS', env)
        self.assertEqual(env['HOME'], str(home))
        self.assertEqual(env['USERPROFILE'], str(home))
        self.assertEqual(env['CODEX_HOME'], str(home / '.codex'))

    def test_parent_instructions_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            (parent / 'AGENTS.md').write_text('inherited instructions')
            with self.assertRaisesRegex(ValueError, 'ancestor instructions'):
                qualification.check_ancestors(parent / 'run')

    def test_fixture_markers_are_installed_but_absent_from_prompt(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / 'run'
            with patch.object(qualification, 'check_ancestors'):
                fixture = qualification.prepare(destination, 'codex')
            prompt = qualification.prompt('codex')
            for value in fixture['markers'].values():
                self.assertNotIn(value, prompt)
            installed = (destination / 'home/.codex/AGENTS.md').read_text()
            self.assertIn(fixture['markers']['policy_marker'], installed)
            skill = destination / 'home/.agents/skills/mergen-adr-writing/SKILL.md'
            self.assertIn(fixture['markers']['skill_marker'], skill.read_text())
            self.assertTrue(qualification.shared_install.doctor(destination / 'home')['integrity'] == 'ok')
            with self.assertRaises(FileExistsError):
                qualification.prepare(destination, 'codex')

    def test_marker_match_alone_never_promotes_native_loading(self):
        result = qualification.summarize('codex', '{"policy_marker":"abc","skill_marker":"def"}',
                                         '', {'policy_marker': 'abc', 'skill_marker': 'def'}, 0)
        self.assertEqual(result['verification'], 'review-required')
        self.assertTrue(all(result['marker_matches'].values()))
        self.assertEqual(result['native_events'], {})

    def test_cli_dry_run_does_not_launch_or_prepare(self):
        with patch.object(qualification, 'execute') as execute, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(qualification.main(['--agent', 'claude']), 0)
        execute.assert_not_called()
        self.assertEqual(json.loads(out.getvalue())['status'], 'not-run')

    def test_commands_do_not_bypass_permissions_or_resume(self):
        for agent in ('claude', 'codex', 'copilot'):
            command = qualification.command(agent, 'executable', Path('/fixture'))
            self.assertFalse(any('dangerously' in part or part in ('--resume', '--continue', '--allow-all') for part in command))

    def test_foreign_skill_rejects_even_a_matching_isolated_catalog(self):
        home = Path(tempfile.gettempdir()) / 'isolated'
        skills = [{'name': 'mergen-adr-writing', 'path': str(home / '.agents/skills/mergen-adr-writing/SKILL.md'),
                   'enabled': True, 'scope': 'user'}]
        self.assertTrue(qualification.catalog_summary(skills, home, 'codex')['isolation_ready'])
        skills.append({'name': 'foreign', 'path': str(home.parent / 'live/foreign/SKILL.md'),
                       'enabled': False, 'scope': 'user'})
        result = qualification.catalog_summary(skills, home, 'codex')
        self.assertFalse(result['isolation_ready'])
        self.assertEqual(result['foreign_user_skill_count'], 1)

    def test_disabled_or_duplicate_skills_do_not_qualify(self):
        home = Path(tempfile.gettempdir()) / 'isolated'
        skill = {'name': 'mergen-adr-writing', 'path': str(home / '.agents/skills/mergen-adr-writing'),
                 'enabled': False, 'source': 'personal-agents'}
        self.assertFalse(qualification.catalog_summary([skill], home, 'copilot')['isolation_ready'])
        skill['enabled'] = True
        self.assertFalse(qualification.catalog_summary([skill, skill], home, 'copilot')['isolation_ready'])

    def test_authentication_failure_is_distinct_from_loading_failure(self):
        raw = json.dumps({'type': 'result', 'is_error': True,
                          'result': 'Failed to authenticate: OAuth session expired and could not be refreshed'})
        result = qualification.summarize('claude', raw, '', {'policy_marker': 'nonce'}, 1)
        self.assertEqual(result['failure'], 'authentication-required')
        self.assertEqual(result['verification'], 'review-required')

    def test_credentials_removed_before_retrying_busy_directory(self):
        with tempfile.TemporaryDirectory() as parent:
            real_remove = qualification.shutil.rmtree
            attempts = []
            def delayed_remove(path, **kwargs):
                attempts.append(Path(path))
                self.assertFalse((Path(path) / 'run/home/.codex/auth.json').exists())
                if len(attempts) > 1:
                    real_remove(path, **kwargs)
            with patch.object(qualification.shutil, 'rmtree', side_effect=delayed_remove), patch.object(qualification.time, 'sleep'):
                with qualification.temporary_fixture(Path(parent)) as root:
                    auth = Path(root) / 'run/home/.codex/auth.json'
                    auth.parent.mkdir(parents=True)
                    auth.write_text('fake credential')
            self.assertFalse(Path(root).exists())
            self.assertEqual(len(attempts), 2)

    def test_failed_catalog_preflight_never_launches_model_command(self):
        with tempfile.TemporaryDirectory() as parent:
            foreign = [{'name': 'foreign', 'path': str(Path(parent) / 'live/skill'),
                        'enabled': True, 'source': 'personal-agents'}]
            with patch.object(qualification, 'check_ancestors'), patch.object(qualification, 'run',
                    side_effect=[(0, 'fake-version', ''), (0, json.dumps(foreign), '')]) as run:
                report = qualification.execute('copilot', 'fake-executable', Path(parent))
            self.assertEqual(run.call_count, 2)
            self.assertEqual(report['failure'], 'isolation-unavailable')
            self.assertTrue(report['temporary_fixture_removed'])


if __name__ == '__main__':
    unittest.main()
