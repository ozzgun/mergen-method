"""Migration from the two releases with short skill names, in disposable roots."""
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'automation'))
import local_install as local
import shared_install as shared
import skill_lint
import skill_provenance


class NamespaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.docs = [shared.load(ROOT / 'adapters' / (name + '.json'))
                     for name in ('claude', 'codex', 'copilot')]

    def test_namespace_required(self):
        self.assertEqual(len(shared.skill_names()), 12)
        self.assertTrue(all(name.startswith('mergen-') for name in shared.skill_names()))
        folder = self.work / 'skills/code-review'
        folder.mkdir(parents=True)
        (folder / 'SKILL.md').write_text('---\nname: code-review\ndescription: Review the change.\n---\n')
        self.assertTrue(any('mergen-' in e for e in skill_lint.validate(self.work)[0]))

    def previous(self, scope, version='1.0.1', copies=True):
        # Use a small, independent old catalog. No Git history or downloads required.
        source = self.work / ('source-' + scope)
        for sub in ('instructions', 'integrations', 'automation', 'templates', 'adapters'):
            shutil.copytree(ROOT / sub, source / sub, ignore=shutil.ignore_patterns('__pycache__'))
        (source / 'VERSION').write_text(version)
        for name in ('adr-writing change-planning code-review database-migration dependency-security '
                     'documentation-management framework-best-practices knowledge-capture secure-coding '
                     'security-review systematic-debugging test-design').split():
            folder = source / 'skills' / name
            folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_bytes(f'---\nname: {name}\ndescription: Old {name}.\n---\n'.encode())
        (source / 'integrations/skill-hashes.json').write_bytes(
            shared.encoded({'algorithm': 'sha256', 'files': skill_provenance.hashes(source)}))
        root = self.work / scope
        root.mkdir()
        entry = root / ('AGENTS.md' if scope == 'project' else '.codex/AGENTS.md')
        entry.parent.mkdir(exist_ok=True)
        entry.write_bytes(b'Personal text\r\n')
        other = root / '.agents/skills/impeccable/SKILL.md'
        other.parent.mkdir(parents=True)
        other.write_bytes(b'Personal skill')
        with patch.object(skill_lint, 'validate', return_value=([], [], 12)):
            if scope == 'project':
                local.apply(local.plan(source, root, ['claude', 'copilot', 'codex'], copies))
            else:
                shared.apply(shared.plan(source, root, self.docs, copy_links=copies))
        return root, entry, other

    def test_migration_and_removal(self):
        for scope, version, api in [('project', '1.0.0', local), ('global', '1.0.1', shared)]:
            with self.subTest(scope=scope):
                root, entry, other = self.previous(scope, version)
                args = (ROOT, root) if api is local else (ROOT, root, self.docs)
                if scope == 'project':
                    skill = root / '.agents/skills/code-review/SKILL.md'
                    skill.write_bytes(skill.read_bytes().replace(b'\n', b'\r\n'))
                self.assertEqual(api.doctor(root)['integrity'], 'ok')
                before = shared.files(root)
                plan = api.plan(*args)
                self.assertEqual(shared.files(root), before)
                self.assertEqual(sum(c['after'] is None for c in plan['changes']), 24)
                api.apply(plan)
                self.assertEqual(api.doctor(root)['integrity'], 'ok')
                self.assertEqual(api.plan(*args)['changes'], [])
                for folder in ('.agents', '.claude'):
                    skills = root / folder / 'skills'
                    self.assertEqual(len(list(skills.glob('mergen-*/SKILL.md'))), 12)
                    self.assertFalse((skills / 'code-review').exists())
                self.assertIn(b'mergen-change-planning', entry.read_bytes())
                api.apply(api.plan(*args, remove=True))
                self.assertEqual(entry.read_bytes(), b'Personal text\r\n')
                self.assertEqual(other.read_bytes(), b'Personal skill')

    def test_conflict_and_drift_leave_previous_installation_intact(self):
        for scope, api in [('project', local), ('global', shared)]:
            root, _, _ = self.previous(scope)
            args = (ROOT, root) if api is local else (ROOT, root, self.docs)
            conflict = root / '.agents/skills/mergen-code-review'
            conflict.mkdir()
            before = shared.files(root)
            with self.assertRaisesRegex(ValueError, 'collision'):
                api.plan(*args)
            self.assertTrue(conflict.is_dir())
            self.assertEqual(shared.files(root), before)
            conflict.rmdir()
            (root / '.agents/skills/code-review/SKILL.md').write_bytes(b'Personal edit')
            with self.assertRaisesRegex(ValueError, 'drift'):
                api.plan(*args)
            self.assertTrue(shared.state_path(root).exists())

    def test_late_edit_blocks_retirement(self):
        root, _, _ = self.previous('global')
        skill = root / '.agents/skills/code-review/SKILL.md'
        retire = shared.retire_skills

        def edit_then_retire(*args):
            skill.write_bytes(b'Local edit during planning')
            retire(*args)

        with patch.object(shared, 'retire_skills', side_effect=edit_then_retire):
            with self.assertRaisesRegex(ValueError, 'drift'):
                shared.plan(ROOT, root, self.docs)
        self.assertEqual(skill.read_bytes(), b'Local edit during planning')
        self.assertFalse((root / '.agents/skills/mergen-code-review').exists())

    def test_fresh_install_and_removal_ignore_unowned_short_names(self):
        root = self.work / 'fresh'
        personal = root / '.agents/skills/code-review/SKILL.md'
        personal.parent.mkdir(parents=True)
        personal.write_bytes(b'Unrelated reviewer')
        local.apply(local.plan(ROOT, root))
        self.assertEqual(local.doctor(root)['integrity'], 'ok')
        local.apply(local.plan(ROOT, root, remove=True))
        self.assertEqual(personal.read_bytes(), b'Unrelated reviewer')

    def test_interrupted_upgrade_restores_old_names_and_links(self):
        root, entry, _ = self.previous('project', copies=False)
        before = entry.read_bytes()
        manifest = shared.state_path(root)
        original = manifest.read_bytes()
        plan = local.plan(ROOT, root)
        replace = shared.replace

        def stop_at_manifest(src, dest):
            if dest == manifest:
                raise KeyboardInterrupt()
            replace(src, dest)

        with patch.object(shared, 'replace', side_effect=stop_at_manifest):
            with self.assertRaises(KeyboardInterrupt):
                local.apply(plan)
        local.recover(root)
        self.assertEqual(local.doctor(root)['integrity'], 'ok')
        self.assertEqual(manifest.read_bytes(), original)
        self.assertEqual(entry.read_bytes(), before)
        self.assertTrue((root / '.claude/skills/code-review').is_symlink())
        self.assertFalse((root / '.agents/skills/mergen-code-review').exists())
        local.apply(local.plan(ROOT, root))
        self.assertTrue((root / '.claude/skills/mergen-code-review').samefile(
            root / '.agents/skills/mergen-code-review'))
