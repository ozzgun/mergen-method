"""End-to-end checks for the public CLI. Every destination is disposable."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.parent = Path(sandbox.name)
        self.home = self.parent / "personal"
        self.project = self.parent / "code with spaces"
        self.project.mkdir()
        self.home.mkdir()

    def cli(self, *args, status=0):
        env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home)}
        for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "COPILOT_HOME"):
            env.pop(key, None)
        result = subprocess.run([sys.executable, "-B", str(ROOT / "install.py"), *args],
                                cwd=self.project, capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout

    def test_require_explicit_scope(self):
        self.assertIn("--global", self.cli())
        self.cli("--targets", "codex", status=2)
        self.cli("--project", ".", "--global", status=2)
        self.cli("--global", "--home", self.home, "--project", ".", status=2)
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_scopes_share_resources_and_preserve_other_content(self):
        modes = [(self.project, ["--project", "."]), (self.home, ["--global", "--home", self.home])]
        snapshots = []
        for root, command in modes:
            opts = [*command, "--targets", "all", "--copy-skills", "--json"]
            self.cli(*opts, "--dry-run")
            self.assertEqual(list(root.iterdir()), [])
            self.cli(*opts)
            folder = root / ".agents/mergen"
            resources = {path.relative_to(folder): path.read_bytes() for path in folder.rglob("*")
                         if path.is_file() and ".install" not in path.parts and path.name != "manifest.json"}
            self.assertEqual(len(list((folder / "helpers").glob("*.py"))), 5)
            self.assertEqual((folder / "WORKING_CONTRACT.md").read_bytes(),
                             (ROOT / "instructions/WORKING_CONTRACT.md").read_bytes())
            self.assertTrue((folder / "templates/project/docs/adr/template.md").is_file())
            self.assertEqual(len(list((root / ".agents/skills").glob("*/SKILL.md"))), 12)
            self.assertTrue((root / ".claude/skills/mergen-change-planning/SKILL.md").is_file())
            # Exercise every adapter's actual entry point and delivered skill body.
            policy = (ROOT / "instructions/WORKING_CONTRACT.md").read_bytes().rstrip()
            entries = json.loads((folder / "manifest.json").read_bytes())["entries"]
            generated = [root / e["path"] for e in entries if e["method"] == "generated"]
            self.assertEqual(len(generated), 3)
            for entry in generated:
                if root == self.project:
                    links = re.findall(r"\]\(([^)]+WORKING_CONTRACT\.md)\)", entry.read_text(encoding="utf-8"))
                    self.assertIn((folder / "WORKING_CONTRACT.md").resolve(),
                                  [(entry.parent / link).resolve() for link in links])
                else:
                    self.assertIn(policy, entry.read_bytes())
            for source in (ROOT / "skills").glob("*/SKILL.md"):
                for dest in (".agents/skills", ".claude/skills"):
                    self.assertEqual((root / dest / source.parent.name / source.name).read_bytes(),
                                     source.read_bytes())
            self.assertTrue((folder / ".install/backups").is_dir())
            snapshots.append(resources)
            self.assertEqual(json.loads(self.cli(*command, "--json"))["changes"], [])
            check = json.loads(self.cli(*command, "--doctor", "--json"))
            self.assertEqual(check["integrity"], "ok")
            self.assertEqual(check["version"], (ROOT / "VERSION").read_text().strip())
            self.cli(*command, "--remove")
            self.assertFalse((folder / "manifest.json").exists())
            self.assertFalse((folder / "templates").exists())
            self.assertFalse((root / ".agents/skills/mergen-code-review").exists())
            self.assertTrue((folder / ".install/.gitignore").exists())
        self.assertEqual(*snapshots)

    def test_old_installation_is_not_adopted(self):
        for path, args in [(self.project / "AGENTS.md", ["--project", "."]),
                           (self.home / ".codex/AGENTS.md", ["--global", "--home", self.home])]:
            path.parent.mkdir(exist_ok=True)
            original = b"personal\n<!-- dev-agent-toolkit:begin -->\nprevious policy\n"
            path.write_bytes(original)
            self.cli(*args, status=1)
            self.assertEqual(path.read_bytes(), original)
        for root in [self.home, self.project]:
            self.assertFalse((root / ".agents/mergen").exists())

    def test_resource_drift_blocks_global_removal(self):
        args = ["--global", "--home", self.home]
        self.cli(*args)
        editable = self.home / ".agents/mergen/templates/project/docs/adr/template.md"
        editable.write_bytes(b"custom template")
        self.cli(*args, "--doctor", status=1)
        self.cli(*args, "--remove", status=1)
        self.assertEqual(editable.read_bytes(), b"custom template")

    def test_prior_manifests_are_never_claimed(self):
        for root, old, args in [
            (self.home, ".agents/dev-agent-toolkit/state.json", ["--global", "--home", self.home]),
            (self.project, ".toolkit/manifest.json", ["--project", "."]),
        ]:
            state = root / old
            state.parent.mkdir(parents=True)
            state.write_bytes(b"previous")
            self.cli(*args, status=1)
            self.cli(*args, "--remove")
            self.assertEqual(state.read_bytes(), b"previous")
            self.assertFalse((root / ".agents/mergen").exists())
