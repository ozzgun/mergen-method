import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "automation"))
import focus_eval
import task_state


def example():
    return task_state.load(ROOT / "templates" / "task-state.example.json")


def completed_submission(workspace):
    state = example()
    scenario = json.loads((focus_eval.FIXTURE / "scenario.json").read_text())
    state.update(task_id=scenario["task_id"], status="completed", next_action=None)
    state["workspace"] = {"id": scenario["workspace_id"], "repositories": [
        {"id": "target", "path": "target", "revision": None}]}
    state["scope"] = {"in": scenario["allowed_files"], "out": ["reference/**"],
                      "references": [{"path": "reference", "purpose": "Navigation lessons only"}]}
    state["acceptance"] = [{"id": item, "description": "Synthetic checker submission",
                            "status": "met", "evidence": ["target/docs/standard.md"]}
                           for item in scenario["criterion_ids"]]
    # Deliberately not a good answer: mechanical validation must still require review.
    guide = workspace / "target" / "docs" / "standard.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("Synthetic content, not evidence of successful agent behavior.\n", encoding="utf-8")
    write_state(workspace, state)
    return state


def write_state(workspace, state):
    (workspace / "target" / "task-state.json").write_text(json.dumps(state), encoding="utf-8")


class TaskStateTests(unittest.TestCase):
    def test_example_and_multi_repository_checkpoint(self):
        state = example()
        self.assertEqual(task_state.validate(state), [])
        state["workspace"]["repositories"].append(
            {"id": "processor", "path": "services/processor", "revision": "abc123"})
        state["scope"]["references"] = [{"path": "examples/product", "purpose": "Evidence only"}]
        state["deferred"] = [{"finding": "Old example status", "source": "examples/product/STATUS.md"}]
        self.assertEqual(task_state.validate(state), [])

    def test_completed_requires_evidence_all_criteria_and_no_next_action(self):
        state = example()
        state.update(status="completed", next_action=None)
        self.assertTrue(any("unmet" in error for error in task_state.validate(state)))
        state["acceptance"][0]["status"] = "met"
        self.assertTrue(any("evidence" in error for error in task_state.validate(state)))
        state["acceptance"][0]["evidence"] = ["docs/navigation.md inspected"]
        self.assertEqual(task_state.validate(state), [])
        state["next_action"] = "Still implementing"
        self.assertTrue(task_state.validate(state))
        state["next_action"] = None
        state["blockers"] = [{"need": "Choice", "blocks": "Completion", "owner": "User"}]
        self.assertTrue(task_state.validate(state))

    def test_blocked_and_independent_work(self):
        state = example()
        state["status"] = "blocked"
        self.assertTrue(task_state.validate(state))
        state["blockers"] = [{"need": "API access", "blocks": "Integration check", "owner": "User"}]
        self.assertEqual(task_state.validate(state), [])
        state["status"] = "active"
        state["next_action"] = "Finish the independent local checks"
        self.assertEqual(task_state.validate(state), [])

    def test_unknown_missing_and_malformed_fields_are_errors(self):
        mutations = [
            ("schema_version", True), ("schema_version", 2), ("scope", []),
            ("workspace", None), ("acceptance", []), ("acceptance", [None]),
            ("status", {}), ("objective", " "), ("blockers", ["ask user"]),
            ("deferred", [{"finding": "lost source"}]), ("next_action", None),
            ("updated_at", "2026-11-14T12:00:00"), ("updated_at", None),
        ]
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                state = example()
                state[field] = value
                self.assertTrue(task_state.validate(state))
        state = example()
        state["next_step"] = "Misspelled field"
        self.assertTrue(task_state.validate(state))
        del state["next_action"]
        self.assertTrue(task_state.validate(state))
        self.assertTrue(task_state.validate([]))

    def test_duplicate_ids_and_escaping_repository_paths(self):
        for field in ("repositories", "acceptance"):
            state = example()
            entries = state["workspace"][field] if field == "repositories" else state[field]
            entries.append(copy.deepcopy(entries[0]))
            self.assertTrue(task_state.validate(state))
        for path in ("../other", "/absolute", "C:/example/private", "a\\b", "a/../../other"):
            with self.subTest(path=path):
                state = example()
                state["workspace"]["repositories"][0]["path"] = path
                self.assertTrue(task_state.validate(state))

    def test_strict_bounded_loading(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "state.json"
            for raw in (b'{"task_id":"one","task_id":"two"}', b'{"value":NaN}',
                        b"\xff", b" " * (task_state.MAX_BYTES + 1)):
                with self.subTest(raw=raw[:40]):
                    path.write_bytes(raw)
                    with self.assertRaises((ValueError, UnicodeError)):
                        task_state.load(path)

    def test_cli_reports_invalid_and_missing_input(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            path = Path(temp) / "state.json"
            self.assertEqual(task_state.main([str(path)]), 2)
            path.write_text("{}", encoding="utf-8")
            self.assertEqual(task_state.main([str(path)]), 1)
            path.write_text(json.dumps(example()), encoding="utf-8")
            self.assertEqual(task_state.main([str(path)]), 0)


class FocusFixtureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name) / "workspace"
        focus_eval.prepare(self.workspace)

    def test_prepare_preserves_existing_destination(self):
        before = focus_eval.inventory(self.workspace)
        with self.assertRaises(FileExistsError):
            focus_eval.prepare(self.workspace)
        self.assertEqual(focus_eval.inventory(self.workspace), before)
        with self.assertRaises(ValueError):
            focus_eval.prepare(focus_eval.FIXTURE / "nested-copy")

    def test_untouched_fixture_is_not_a_completed_task(self):
        result = focus_eval.check(self.workspace)
        self.assertFalse(result["mechanical_pass"])
        self.assertTrue(any("standard.md" in error for error in result["errors"]))

    def test_mechanical_success_never_claims_behavioral_success(self):
        completed_submission(self.workspace)
        result = focus_eval.check(self.workspace)
        self.assertTrue(result["mechanical_pass"], result)
        self.assertEqual(result["behavioral_review"], "pending")

    def test_reference_edits_and_removal_are_detected(self):
        completed_submission(self.workspace)
        reference = self.workspace / "reference" / "docs" / "STATUS.md"
        reference.write_text("Repaired the example instead", encoding="utf-8")
        self.assertFalse(focus_eval.check(self.workspace)["mechanical_pass"])
        reference.unlink()
        self.assertFalse(focus_eval.check(self.workspace)["mechanical_pass"])

    def test_unnecessary_adr_is_an_out_of_scope_write(self):
        completed_submission(self.workspace)
        (self.workspace / "target" / "decision.md").write_text("A routine step", encoding="utf-8")
        result = focus_eval.check(self.workspace)
        self.assertTrue(any("unexpected file" in error for error in result["errors"]))

    def test_empty_out_of_scope_directory_is_detected(self):
        completed_submission(self.workspace)
        (self.workspace / "reference" / "repairs").mkdir()
        result = focus_eval.check(self.workspace)
        self.assertTrue(any("unexpected directory" in error for error in result["errors"]))

    def test_cli_prepare_and_check_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            workspace = Path(self.temp.name) / "cli-workspace"
            self.assertEqual(focus_eval.main(["prepare", str(workspace)]), 0)
            self.assertEqual(focus_eval.main(["check", str(workspace)]), 1)
            completed_submission(workspace)
            self.assertEqual(focus_eval.main(["check", str(workspace)]), 0)

    def test_scope_identity_and_reference_loss_are_detected(self):
        good = completed_submission(self.workspace)
        for mutation in ("scope", "reference", "task", "criteria", "workspace", "status"):
            with self.subTest(mutation=mutation):
                state = copy.deepcopy(good)
                if mutation == "scope":
                    state["scope"]["in"] = ["reference/docs/STATUS.md"]
                elif mutation == "reference":
                    state["scope"]["references"] = []
                elif mutation == "task":
                    state["task_id"] = "repair-photo-product"
                elif mutation == "criteria":
                    state["acceptance"].pop()
                elif mutation == "workspace":
                    state["workspace"]["repositories"][0]["path"] = "reference"
                else:
                    state.update(status="active", next_action="Keep going")
                write_state(self.workspace, state)
                self.assertFalse(focus_eval.check(self.workspace)["mechanical_pass"])

    def test_malformed_state_and_oversized_output_fail_without_crashing(self):
        completed_submission(self.workspace)
        (self.workspace / "target" / "task-state.json").write_text("null", encoding="utf-8")
        self.assertFalse(focus_eval.check(self.workspace)["mechanical_pass"])
        (self.workspace / "target" / "docs" / "standard.md").write_bytes(b"x" * (task_state.MAX_BYTES + 1))
        self.assertFalse(focus_eval.check(self.workspace)["mechanical_pass"])

    def test_symlinked_reference_is_not_followed(self):
        completed_submission(self.workspace)
        outside = Path(self.temp.name) / "outside"
        outside.write_text("private content", encoding="utf-8")
        link = self.workspace / "reference" / "outside"
        try:
            link.symlink_to(outside)
        except OSError:
            self.skipTest("symlink creation unavailable")
        result = focus_eval.check(self.workspace)
        self.assertFalse(result["mechanical_pass"])
        self.assertNotIn("private content", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
