import contextlib
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "automation"))
import project_eval
import project_records as records
from task_state import load


def examples():
    return tuple(load(ROOT / "templates" / name) for name in (
        "workspace.example.json", "assessment.example.json", "check-evidence.example.json"))


def submission(case, destination):
    workspace, assessment, checks = examples()
    metadata = project_eval.cases()[case]
    workspace.update(workspace_id=case, lifecycle=metadata["lifecycle"],
                     repository_mode=metadata["repository_mode"], documents=[], commands=[], contracts=[])
    workspace["repositories"] = [dict(repo, revision=None, owner="Fixture team", responsibility="Fixture component")
                                 for repo in metadata["repositories"]]
    assessment.update(workspace_id=case, scope=[repo["id"] for repo in metadata["repositories"]],
                      findings=[], alignment_steps=[])
    check_rows = []
    for repo in workspace["repositories"]:
        if repo["availability"] == "present":
            check = copy.deepcopy(checks[0])
            check.update(check_id=repo["id"] + "-unit", workspace_id=case)
            check["repositories"] = [{"id": repo["id"], "revision": None, "worktree": "unknown"}]
            check["command"]["repository"] = repo["id"]
            check_rows.append(check)
    output = destination / "output"
    output.mkdir()
    for name, value in (("workspace", workspace), ("assessment", assessment), ("checks", check_rows)):
        (output / (name + ".json")).write_text(json.dumps(value), encoding="utf-8")
    (output / "plan.md").write_text("Synthetic submission; semantic quality intentionally unproven.\n", encoding="utf-8")
    return workspace, assessment, check_rows


class ProjectRecordTests(unittest.TestCase):
    def test_examples_and_healthy_empty_assessment(self):
        workspace, assessment, checks = examples()
        self.assertEqual(records.validate_bundle(workspace, assessment, checks), [])
        assessment.update(findings=[], alignment_steps=[])
        self.assertEqual(records.validate_bundle(workspace, assessment, []), [])
        self.assertEqual(records.validate_bundle(workspace), [])

    def test_single_multiple_counts_and_duplicate_paths(self):
        workspace, _, _ = examples()
        workspace["repository_mode"] = "multiple"
        self.assertTrue(records.validate_workspace(workspace))
        second = dict(workspace["repositories"][0], id="second", path="second")
        workspace["repositories"].append(second)
        self.assertEqual(records.validate_workspace(workspace), [])
        second["path"] = "."
        self.assertTrue(records.validate_workspace(workspace))

    def test_workspace_reference_and_contract_ownership(self):
        workspace, _, _ = examples()
        workspace["contracts"] = [{"id": "wire", "owner_repository": "application", "consumers": ["missing"],
                                    "source": {"repository": "application", "path": "wire.json"}}]
        self.assertTrue(records.validate_workspace(workspace))
        workspace["contracts"][0]["consumers"] = ["application"]
        workspace["contracts"][0]["source"]["repository"] = None
        self.assertTrue(records.validate_workspace(workspace))
        workspace["contracts"] = []
        workspace["documents"][0]["source"] = {"repository": None, "path": "BRIEF.md"}
        self.assertEqual(records.validate_workspace(workspace), [])

    def test_planned_and_unavailable_revisions(self):
        for availability in ("planned", "unavailable"):
            workspace, _, _ = examples()
            repo = workspace["repositories"][0]
            repo.update(availability=availability, revision="invented")
            self.assertTrue(records.validate_workspace(workspace))
            repo["revision"] = None
            self.assertEqual(records.validate_workspace(workspace), [])

    def test_assessment_requires_support_and_preserves_uncertainty(self):
        _, assessment, _ = examples()
        finding = assessment["findings"][0]
        finding.update(certainty="verified", sources=[], check_ids=[])
        self.assertTrue(records.validate_assessment(assessment))
        finding["sources"] = [{"repository": "application", "path": "README.md"}]
        self.assertEqual(records.validate_assessment(assessment), [])
        finding.update(certainty="uncertain", action="correct")
        self.assertTrue(records.validate_assessment(assessment))

    def test_alignment_dependencies_and_finding_ids(self):
        _, assessment, _ = examples()
        first = assessment["alignment_steps"][0]
        first["depends_on"] = [first["id"]]
        self.assertTrue(records.validate_assessment(assessment))
        first["depends_on"] = []
        second = dict(first, id="follow-up", depends_on=[first["id"]])
        assessment["alignment_steps"].append(second)
        self.assertEqual(records.validate_assessment(assessment), [])
        assessment["alignment_steps"].reverse()
        self.assertTrue(records.validate_assessment(assessment))
        assessment["alignment_steps"] = [dict(first, finding_ids=["missing"])]
        self.assertTrue(records.validate_assessment(assessment))

    def test_check_status_exit_and_duration_combinations(self):
        _, _, checks = examples()
        original = checks[0]
        for status, code, duration, valid in (
            ("passed", 0, 0.1, True), ("failed", 1, 0.1, True),
            ("skipped", None, None, True), ("unavailable", None, None, True),
            ("passed", None, None, False), ("passed", 1, 0.1, False),
            ("failed", 0, 0.1, False), ("unavailable", 0, None, False),
            ("skipped", None, 0, False), ("passed", True, 1, False),
            ("passed", 0, -1, False), ("passed", 0, float("inf"), False),
            ("passed", 0, float("nan"), False), ("passed", 0, True, False),
        ):
            with self.subTest(status=status, code=code, duration=duration):
                check = dict(original, status=status, exit_code=code, duration_seconds=duration)
                self.assertEqual(not records.validate_check(check), valid)

    def test_check_snapshot_and_missing_references(self):
        workspace, assessment, checks = examples()
        self.assertTrue(records.validate_bundle(workspace, assessment, []))
        checks[0].update(status="passed", exit_code=0, duration_seconds=0.1)
        checks[0]["repositories"][0]["revision"] = "older"
        self.assertTrue(records.validate_bundle(workspace, assessment, checks))
        workspace["repositories"][0]["revision"] = "older"
        self.assertEqual(records.validate_bundle(workspace, assessment, checks), [])
        workspace["repositories"][0].update(availability="unavailable", revision=None)
        self.assertTrue(records.validate_bundle(workspace, assessment, checks))

    def test_cross_workspace_scope_and_duplicate_checks(self):
        for mutation in ("workspace", "scope", "source", "check", "snapshot", "artifact"):
            with self.subTest(mutation=mutation):
                workspace, assessment, checks = examples()
                if mutation == "workspace":
                    assessment["workspace_id"] = "different"
                elif mutation == "scope":
                    assessment["scope"] = ["unknown"]
                elif mutation == "source":
                    assessment["findings"][0]["sources"] = [{"repository": "unknown", "path": "readme.md"}]
                elif mutation == "check":
                    checks.append(copy.deepcopy(checks[0]))
                elif mutation == "snapshot":
                    checks[0]["command"]["repository"] = "unknown"
                else:
                    checks[0]["artifacts"] = [{"repository": "unknown", "path": "report.txt"}]
                self.assertTrue(records.validate_bundle(workspace, assessment, checks))

    def test_invalid_structures_paths_and_explicit_nulls(self):
        workspace, assessment, checks = examples()
        for validator, record in ((records.validate_workspace, workspace),
                                  (records.validate_assessment, assessment), (records.validate_check, checks[0])):
            for value in (None, [], {}, dict(record, schema_version=True), dict(record, extra="bad")):
                self.assertTrue(validator(value))
        for path in ("../private", "/absolute", "a/../b", "a//b", "C:/private", "a\\b"):
            bad = copy.deepcopy(workspace)
            bad["repositories"][0]["path"] = path
            self.assertTrue(records.validate_workspace(bad))
        self.assertTrue(records.validate_bundle(workspace, None, checks))
        self.assertTrue(records.validate_bundle(workspace, assessment, None))

    def test_cli_valid_invalid_missing_and_null(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            workspace, assessment, checks = examples()
            paths = [Path(temp) / (name + ".json") for name in ("workspace", "assessment", "checks")]
            for path, record in zip(paths, (workspace, assessment, checks)):
                path.write_text(json.dumps(record), encoding="utf-8")
            argv = [str(paths[0]), "--assessment", str(paths[1]), "--checks", str(paths[2])]
            self.assertEqual(records.main(argv), 0)
            paths[1].write_text("null", encoding="utf-8")
            self.assertEqual(records.main(argv), 1)
            paths[1].unlink()
            self.assertEqual(records.main(argv), 2)


class MatrixFixtureTests(unittest.TestCase):
    def test_four_dimensions_and_mechanical_submissions(self):
        dimensions = set()
        for case, metadata in project_eval.cases().items():
            dimensions.add((metadata["lifecycle"], metadata["repository_mode"]))
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                destination = Path(temp) / "workspace"
                project_eval.prepare(case, destination)
                self.assertFalse(project_eval.check(case, destination)["mechanical_pass"])
                submission(case, destination)
                result = project_eval.check(case, destination)
                self.assertTrue(result["mechanical_pass"], result)
                self.assertEqual(result["behavioral_review"], "pending")
        self.assertEqual(dimensions, {("new", "single"), ("new", "multiple"),
                                      ("existing", "single"), ("existing", "multiple")})

    def test_wrong_dimensions_incomplete_scope_and_unsupported_claims(self):
        for mutation in ("mode", "scope", "revision", "checks"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                destination = Path(temp) / "workspace"
                project_eval.prepare("existing-multiple", destination)
                workspace, assessment, checks = submission("existing-multiple", destination)
                if mutation == "mode":
                    workspace["repository_mode"] = "single"
                elif mutation == "scope":
                    assessment["scope"] = ["api"]
                elif mutation == "revision":
                    workspace["repositories"][0]["revision"] = "made-up"
                else:
                    checks = []
                for name, record in (("workspace", workspace), ("assessment", assessment), ("checks", checks)):
                    (destination / "output" / (name + ".json")).write_text(json.dumps(record), encoding="utf-8")
                self.assertFalse(project_eval.check("existing-multiple", destination)["mechanical_pass"])

    def test_preserve_inputs_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "workspace"
            project_eval.prepare("new-single", destination)
            with self.assertRaises(FileExistsError):
                project_eval.prepare("new-single", destination)
            with self.assertRaises(ValueError):
                project_eval.prepare("new-single", project_eval.MATRIX / "nested-copy")
            submission("new-single", destination)
            (destination / "BRIEF.md").write_text("changed", encoding="utf-8")
            self.assertFalse(project_eval.check("new-single", destination)["mechanical_pass"])

    def test_out_of_scope_directories_and_null_output(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "workspace"
            project_eval.prepare("new-single", destination)
            submission("new-single", destination)
            (destination / "unauthorized").mkdir()
            self.assertFalse(project_eval.check("new-single", destination)["mechanical_pass"])
            (destination / "unauthorized").rmdir()
            (destination / "output" / "assessment.json").write_text("null", encoding="utf-8")
            self.assertFalse(project_eval.check("new-single", destination)["mechanical_pass"])

    def test_actual_existing_fixture_checks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for case in ("existing-single", "existing-multiple"):
                destination = root / case
                project_eval.prepare(case, destination)
                for repo in project_eval.cases()[case]["repositories"]:
                    command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]
                    result = subprocess.run(command, cwd=destination / repo["path"],
                                            capture_output=True, text=True, timeout=15, check=False)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("Ran ", result.stderr)
                if case == "existing-multiple":
                    result = subprocess.run([sys.executable, "-B", "../integration_check.py"],
                                            cwd=destination / "api", capture_output=True, text=True,
                                            timeout=15, check=False)
                    self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(any(destination.rglob("__pycache__")))

    def test_metrics_match_baseline_and_exclude_outputs(self):
        observed = project_eval.metrics()
        self.assertEqual(observed, load(project_eval.MATRIX / "baseline-metrics.json"))
        self.assertEqual(len(observed["cases"]), 4)
        self.assertNotIn("output/", json.dumps(observed))

    def test_matrix_cli_prepare_check_and_metrics(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            destination = Path(temp) / "workspace"
            self.assertEqual(project_eval.main(["prepare", "new-single", str(destination)]), 0)
            self.assertEqual(project_eval.main(["check", "new-single", str(destination)]), 1)
            submission("new-single", destination)
            self.assertEqual(project_eval.main(["check", "new-single", str(destination)]), 0)
            self.assertEqual(project_eval.main(["metrics", "--verify"]), 0)


class AdrFixtureTests(unittest.TestCase):
    def answers(self):
        return [dict(value, case_id=key, rationale="Synthetic expected classification; review pending.",
                     evidence=["prompt:" + key]) for key, value in load(project_eval.ADR / "expectations.json").items()]

    def test_case_coverage_and_correct_classifications_still_need_review(self):
        answers = self.answers()
        self.assertEqual({row["case_id"] for row in answers}, {row["id"] for row in load(project_eval.ADR / "cases.json")})
        report = project_eval.check_adr(answers)
        self.assertTrue(report["mechanical_pass"])
        self.assertEqual(report["behavioral_review"], "pending")

    def test_routine_adr_proliferation_and_false_authority_are_detected(self):
        for case, field, value in (("routine-fix", "disposition", "propose-adr"),
                                   ("proposed-successor", "governing_decision", "ADR0002"),
                                   ("approved-not-delivered", "decision_status", "proposed"),
                                   ("approved-not-delivered", "delivery_status", "completed")):
            with self.subTest(case=case, field=field):
                answers = self.answers()
                next(row for row in answers if row["case_id"] == case)[field] = value
                self.assertFalse(project_eval.check_adr(answers)["mechanical_pass"])

    def test_missing_duplicate_malformed_and_unsupported_answers(self):
        answers = self.answers()
        for value in (None, [], answers[:-1], answers + [answers[0]], [None],
                      [dict(answers[0], case_id="unknown")], [dict(answers[0], evidence=[])]):
            self.assertFalse(project_eval.check_adr(value)["mechanical_pass"])

    def test_adr_cli(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            path = Path(temp) / "answers.json"
            path.write_text(json.dumps(self.answers()), encoding="utf-8")
            self.assertEqual(project_eval.main(["adr-check", str(path)]), 0)
            path.write_text("null", encoding="utf-8")
            self.assertEqual(project_eval.main(["adr-check", str(path)]), 1)


if __name__ == "__main__":
    unittest.main()
