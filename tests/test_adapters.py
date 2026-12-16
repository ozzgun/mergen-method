import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "automation"))
import adapters
from task_state import load


def manifest(name="codex"):
    return load(ROOT / "adapters" / (name + ".json"))


class AdapterTests(unittest.TestCase):
    def test_catalog_and_evidence_references(self):
        paths = sorted((ROOT / "adapters").glob("*.json"))
        self.assertEqual({path.stem for path in paths}, {"claude", "codex", "copilot"})
        for path in paths:
            record = load(path)
            self.assertEqual(adapters.validate(record), [], path)
            for item in record["evidence"]:
                if item["kind"] != "official-docs":
                    self.assertTrue((ROOT / item["reference"]).is_file(), item)

    def test_preview_separates_home_and_config_and_has_no_side_effects(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("codex", "copilot"):
                report = adapters.preview(manifest(name), root / "home", root / "project", root / "config")
                self.assertEqual(Path(report["locations"]["user-skills"]), root / "home/.agents/skills")
                self.assertEqual(Path(report["locations"]["user-instructions"]).parent, root / "config")
                self.assertEqual(report["qualification"], "pending")
            claude = adapters.preview(manifest("claude"), root / "home", root / "project", root / "config")
            self.assertEqual(Path(claude["locations"]["user-skills"]), root / "config/skills")
            self.assertEqual(list(root.iterdir()), [])

    def test_default_roots_and_no_implicit_environment(self):
        with tempfile.TemporaryDirectory() as temp, patch("os.environ", {"CODEX_HOME": "unexpected"}):
            root = Path(temp)
            report = adapters.preview(manifest(), root, root)
            self.assertEqual(Path(report["locations"]["user-instructions"]), root / ".codex/AGENTS.md")
            with self.assertRaises(ValueError):
                adapters.preview(manifest(), "relative", root)

    def test_fourth_adapter_without_vendor_dispatch_or_policy_copy(self):
        record = load(ROOT / "evals/adapters/example-local.json")
        self.assertEqual(adapters.validate(record), [])
        record["adapter_id"] = "another-editor"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = adapters.preview(record, root, root)
            self.assertEqual(report["adapter_id"], "another-editor")
            self.assertEqual(Path(report["locations"]["global-policy"]), root / ".example-agent/POLICY.md")
            self.assertEqual(report["verification"]["level"], "not-run")
        self.assertNotIn("WORKING_CONTRACT", json.dumps(record))

    def test_no_filesystem_cannot_claim_local_delivery(self):
        record = load(ROOT / "evals/adapters/example-local.json")
        record["runtime"]["filesystem"] = "none"
        self.assertTrue(adapters.validate(record))
        record["locations"] = []
        record["delivery"] = dict(instructions="unavailable", skills="unavailable", instruction_target=None, skill_target=None)
        self.assertEqual(adapters.validate(record), [])

    def test_docs_and_fixtures_cannot_claim_native_discovery(self):
        for kind in ("official-docs", "fixture", "local-version"):
            record = manifest()
            evidence = next(row for row in record["evidence"] if row["kind"] == kind) if kind != "fixture" else dict(
                record["evidence"][-1], id="synthetic", kind="fixture")
            if kind == "fixture":
                record["evidence"].append(evidence)
            record["verification"].update(level="listed", evidence=[evidence["id"]])
            self.assertTrue(adapters.validate(record), kind)
            record["capabilities"][0].update(status="observed", evidence=[evidence["id"]])
            self.assertTrue(adapters.validate(record), kind)

    def test_native_evidence_must_match_version_platform_and_level(self):
        for key, value in (("version", "different"), ("platform", "linux"), ("level", "loaded"), ("level", "exercised")):
            record = manifest("copilot")
            # Keep this a listing-only fixture as the real catalog gains stronger evidence.
            record["verification"].update(level="listed", evidence=["local-skill-list"])
            record["verification"][key] = value
            self.assertTrue(adapters.validate(record), (key, value))
        record = manifest("copilot")
        record["evidence"][-1]["version"] = None
        self.assertTrue(adapters.validate(record))

    def test_delivery_requires_valid_targets_and_capabilities(self):
        for change in ("target", "kind", "scope", "link", "import", "unavailable"):
            record = manifest()
            if change == "target":
                record["delivery"]["skill_target"] = "absent"
            elif change == "kind":
                record["delivery"]["skill_target"] = "user-instructions"
            elif change == "scope":
                record["delivery"]["skill_target"] = "project-skills"
            elif change == "link":
                record["delivery"]["skills"] = "symlink"
                next(row for row in record["capabilities"] if row["id"] == "skill-symlinks")["status"] = "unknown"
            elif change == "import":
                record["delivery"]["instructions"] = "native-import"
            else:
                record["delivery"]["skills"] = "unavailable"
            self.assertTrue(adapters.validate(record), change)

    def test_malformed_records_and_duplicate_ids(self):
        original = manifest()
        for value in (None, [], {}, dict(original, schema_version=True), dict(original, adapter_version=0), dict(original, policy="copy")):
            self.assertTrue(adapters.validate(value))
        for field in ("locations", "capabilities", "evidence"):
            record = copy.deepcopy(original)
            record[field].append(record[field][0])
            self.assertTrue(adapters.validate(record), field)
        for field in ("runtime", "config", "delivery", "verification"):
            record = copy.deepcopy(original)
            record[field] = None
            self.assertTrue(adapters.validate(record), field)

    def test_paths_sources_dates_and_unknown_evidence(self):
        for path in ("../outside", "/absolute", "C:/outside", "a\\b", "a//b"):
            record = manifest()
            record["locations"][0]["path"] = path
            self.assertTrue(adapters.validate(record), path)
        for field, value in (("reference", "http://example.invalid"), ("reference", "https://[broken"), ("checked_on", "yesterday")):
            record = manifest()
            record["evidence"][0][field] = value
            self.assertTrue(adapters.validate(record))
        record = manifest()
        record["locations"][0]["evidence"] = ["missing"]
        self.assertTrue(adapters.validate(record))
        record = manifest()
        record["capabilities"][0]["evidence"] = ["local-version"]
        self.assertTrue(adapters.validate(record))

    def test_cli_validation_preview_errors_and_duplicate_catalog(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(temp)
            file = root / "adapter.json"
            file.write_text(json.dumps(manifest()), encoding="utf-8")
            self.assertEqual(adapters.main([str(file)]), 0)
            self.assertEqual(adapters.main([str(file), "--home", str(root), "--project", str(root)]), 0)
            (root / "duplicate.json").write_text(file.read_text(encoding="utf-8"), encoding="utf-8")
            with patch.object(adapters, "CATALOG", root):
                self.assertEqual(adapters.main([]), 1)
            file.write_text("null", encoding="utf-8")
            self.assertEqual(adapters.main([str(file)]), 1)
            file.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            self.assertEqual(adapters.main([str(file)]), 1)
            self.assertEqual(adapters.main([str(root / "missing.json")]), 2)


if __name__ == "__main__":
    unittest.main()
