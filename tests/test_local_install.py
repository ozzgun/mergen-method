import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'automation'))
import local_install as local
import shared_install as shared


class LocalInstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name) / 'project with spaces'
        self.project.mkdir()

    def install(self, **kwargs):
        plan = local.plan(ROOT, self.project, **kwargs)
        local.apply(plan)
        return plan

    def source(self):
        source = Path(self.temp.name) / 'source'
        for name in ('skills', 'instructions', 'automation', 'templates', 'integrations', 'adapters'):
            shutil.copytree(ROOT / name, source / name, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copyfile(ROOT / 'VERSION', source / 'VERSION')
        return source

    def test_preview_complete_install_idempotent_and_no_home_writes(self):
        plan = local.plan(ROOT, self.project)
        self.assertEqual(list(self.project.iterdir()), [])
        self.assertTrue(all(Path(c['path']).is_relative_to(self.project) for c in plan['changes']))
        local.apply(plan)
        self.assertTrue((self.project / '.agents/mergen/helpers/context_recovery.py').is_file())
        self.assertTrue((self.project / '.agents/mergen/templates/project/docs/adr/template.md').is_file())
        self.assertEqual(len(list((self.project / '.agents/skills').iterdir())), 12)
        self.assertFalse((self.project / 'PLAN.md').exists())
        self.assertEqual(local.plan(ROOT, self.project)['changes'], [])
        self.assertEqual(local.doctor(self.project)['integrity'], 'ok')

    def test_existing_instructions_and_unrelated_skill_survive_upgrade_remove(self):
        agents = self.project / 'AGENTS.md'
        personal = b'# Existing instructions\r\nKeep this text exactly'
        agents.write_bytes(personal)
        unrelated = self.project / '.agents/skills/personal/SKILL.md'
        unrelated.parent.mkdir(parents=True)
        unrelated.write_bytes(b'personal skill')
        self.install()
        agents.write_bytes(agents.read_bytes() + b'\nNew human note')
        source = self.source()
        with (source / 'instructions/WORKING_CONTRACT.md').open('ab') as f:
            f.write(b'\nUpdated policy.\n')
        local.apply(local.plan(source, self.project))
        self.assertTrue(agents.read_bytes().startswith(personal))
        self.assertTrue(agents.read_bytes().endswith(b'\nNew human note'))
        local.apply(local.plan(source, self.project, remove=True))
        self.assertEqual(agents.read_bytes(), personal + b'\nNew human note')
        self.assertEqual(unrelated.read_bytes(), b'personal skill')
        self.assertFalse(local.state_path(self.project).exists())
        self.assertEqual((local.transaction_base(self.project) / '.gitignore').read_bytes(), b'*\n')

    def test_foreign_and_edited_artifacts_block_all_changes(self):
        skill = self.project / '.agents/skills/mergen-change-planning/SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_bytes(b'unowned')
        with self.assertRaisesRegex(ValueError, 'unowned'):
            local.plan(ROOT, self.project)
        self.assertFalse((self.project / '.agents/mergen').exists())
        shutil.rmtree(self.project / '.agents')
        self.install()
        skill.write_bytes(b'customized')
        for remove in (False, True):
            with self.assertRaisesRegex(ValueError, 'drift'):
                local.plan(ROOT, self.project, remove=remove)
        self.assertEqual(local.doctor(self.project)['integrity'], 'conflict')
        self.assertEqual(skill.read_bytes(), b'customized')

    def test_ordinary_failure_rolls_back_upgrade(self):
        self.install()
        manifest = local.state_path(self.project).read_bytes()
        contract = self.project / '.agents/mergen/WORKING_CONTRACT.md'
        previous = contract.read_bytes()
        source = self.source()
        with (source / 'instructions/WORKING_CONTRACT.md').open('ab') as f:
            f.write(b'\nNew version\n')
        prepared = local.plan(source, self.project)
        replace = shared.replace
        def fail(src, dest):
            if src.parent.name == 'new' and dest == local.state_path(self.project):
                raise OSError('simulated failed manifest replacement')
            return replace(src, dest)
        with patch.object(shared, 'replace', side_effect=fail):
            with self.assertRaises(OSError):
                local.apply(prepared)
        self.assertEqual(contract.read_bytes(), previous)
        self.assertEqual(local.state_path(self.project).read_bytes(), manifest)
        self.assertEqual(local.doctor(self.project)['integrity'], 'ok')

    def test_interrupted_install_recovery_and_conflicting_post_crash_edit(self):
        replace = shared.replace
        changed = []
        def crash(src, dest):
            result = replace(src, dest)
            if src.parent.name == 'new' and dest.name == 'WORKING_CONTRACT.md':
                changed.append(dest)
                raise KeyboardInterrupt()
            return result
        with patch.object(shared, 'replace', side_effect=crash):
            with self.assertRaises(KeyboardInterrupt):
                self.install()
        with self.assertRaisesRegex(ValueError, 'unfinished'):
            local.plan(ROOT, self.project)
        with self.assertRaisesRegex(ValueError, 'same installation scope'):
            shared.recover(self.project)
        saved = changed[0].read_bytes()
        changed[0].write_bytes(b'post-crash edit')
        with self.assertRaisesRegex(ValueError, 'recovery conflict'):
            local.recover(self.project)
        self.assertEqual(changed[0].read_bytes(), b'post-crash edit')
        changed[0].write_bytes(saved)
        local.recover(self.project)
        self.assertFalse(changed[0].exists())
        self.install()
        self.assertEqual(local.doctor(self.project)['integrity'], 'ok')

    def test_relative_snapshot_survives_relocation_and_helpers_run(self):
        self.install(selected=['codex', 'claude', 'copilot'], copy_skills=True)
        moved = self.project.with_name('relocated')
        self.project.rename(moved)
        self.project = moved
        self.assertEqual(local.doctor(moved)['integrity'], 'ok')
        self.assertEqual(local.plan(ROOT, moved)['changes'], [])
        for helper in ('docs_lint.py', 'framework_inventory.py', 'context_map.py', 'context_recovery.py'):
            r = subprocess.run([sys.executable, str(moved / '.agents/mergen/helpers' / helper), str(moved)],
                               cwd=moved, capture_output=True, text=True, timeout=20)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(local.doctor(moved)['integrity'], 'ok')
        self.assertFalse((moved / '.copilot').exists())

    def test_overrides_changed_targets_and_unowned_trial_manifest(self):
        override = self.project / 'AGENTS.override.md'
        override.write_text('override')
        with self.assertRaisesRegex(ValueError, 'precedence'):
            local.plan(ROOT, self.project)
        override.unlink()
        self.install()
        with self.assertRaisesRegex(ValueError, 'selection changed'):
            local.plan(ROOT, self.project, selected=['claude'])
        local.state_path(self.project).write_text('{"mode":"local-trial-snapshot"}')
        with self.assertRaisesRegex(ValueError, 'unsupported'):
            local.plan(ROOT, self.project)

    def test_manifest_traversal_is_refused(self):
        self.install()
        path = local.state_path(self.project)
        state = json.loads(path.read_text())
        state['entries'][0]['path'] = '../outside'
        path.write_text(json.dumps(state))
        with self.assertRaisesRegex(ValueError, 'invalid project-relative'):
            local.plan(ROOT, self.project)

    def test_redirected_skill_root_is_refused_and_relative_links_relocate(self):
        outside = Path(self.temp.name) / 'outside'
        outside.mkdir()
        link = self.project / '.agents'
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest('symlink privilege unavailable')
        with self.assertRaisesRegex(ValueError, 'redirected'):
            local.plan(ROOT, self.project)
        self.assertEqual(list(outside.iterdir()), [])
        link.unlink()
        self.install(selected=['claude'])
        moved = self.project.with_name('linked-move')
        self.project.rename(moved)
        self.assertEqual(local.doctor(moved)['integrity'], 'ok')
        self.assertEqual((moved / '.claude/skills/mergen-change-planning/SKILL.md').read_bytes(),
                         (moved / '.agents/skills/mergen-change-planning/SKILL.md').read_bytes())

    def test_cli_preview_doctor_and_project_confined_destinations(self):
        result = subprocess.run([sys.executable, str(ROOT / 'install.py'), '--project', str(self.project), '--dry-run'],
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'preview')
        self.assertEqual(list(self.project.iterdir()), [])
        self.install()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(local.main(['--project', str(self.project), '--doctor']), 0)
        self.assertEqual(json.loads(output.getvalue())['native_loading'], 'not-run')


if __name__ == '__main__':
    unittest.main()
