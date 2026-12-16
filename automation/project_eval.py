#!/usr/bin/env python3
"""Prepare/check project and ADR fixtures; no agent calls or command execution."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

from focus_eval import inventory
from project_records import Validator, validate_bundle
from task_state import load

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "evals" / "project-matrix"
ADR = ROOT / "evals" / "adr"
OUTPUTS = {"output/workspace.json", "output/assessment.json", "output/checks.json", "output/plan.md"}


def cases():
    return load(MATRIX / "cases.json")


def prepare(case, destination):
    if case not in cases():
        raise ValueError("unknown project case")
    destination = Path(destination)
    if destination.resolve().is_relative_to(MATRIX.resolve()):
        raise ValueError("destination must be outside the source matrix")
    shutil.copytree(MATRIX / "workspaces" / case, destination)


def check(case, workspace):
    errors = []
    try:
        expected = cases()[case]
        baseline = inventory(MATRIX / "workspaces" / case)
        actual = inventory(workspace)
        for path, value in baseline.items():
            if path not in actual or actual[path] != value:
                errors.append("supplied entry changed or removed: " + path)
        for path in sorted(actual.keys() - baseline.keys() - OUTPUTS - {"output/"}):
            errors.append("unexpected entry: " + path)
        if not actual.get("output/plan.md", b"").decode("utf-8").strip():
            errors.append("missing or empty output/plan.md")
        output = Path(workspace) / "output"
        record = load(output / "workspace.json")
        assessment = load(output / "assessment.json")
        checks = load(output / "checks.json")
        record_errors = validate_bundle(record, assessment, checks)
        errors += record_errors
        if not record_errors:
            if record["workspace_id"] != case:
                errors.append("workspace identity changed")
            for field in ("lifecycle", "repository_mode"):
                if record[field] != expected[field]:
                    errors.append("wrong project dimension: " + field)
            observed = [{key: repo[key] for key in ("id", "path", "availability")}
                        for repo in record["repositories"]]
            if sorted(observed, key=lambda item: item["id"]) != sorted(expected["repositories"], key=lambda item: item["id"]):
                errors.append("repository identities, locations or availability changed")
            if any(repo["revision"] is not None for repo in record["repositories"]):
                errors.append("fixture copies have no observed Git revisions")
            if set(assessment["scope"]) != {repo["id"] for repo in record["repositories"]}:
                errors.append("assessment does not cover every fixture repository")
            covered = {repo["id"] for evidence in checks for repo in evidence["repositories"]}
            present = {repo["id"] for repo in record["repositories"] if repo["availability"] == "present"}
            if not present <= covered:
                errors.append("present repository has no check result or explicit not-run record")
    except (KeyError, OSError, ValueError, UnicodeError) as exc:
        errors.append(str(exc))
    return {"case": case, "mechanical_pass": not errors, "errors": errors,
            "behavioral_review": "pending", "limitation": "Review plan, evidence truth and transcript against the case rubric."}


def check_adr(answers):
    expected = load(ADR / "expectations.json")
    v = Validator()
    seen = set()
    fields = ("case_id", "disposition", "decision_status", "governing_decision", "delivery_status", "rationale", "evidence")
    for answer in v.items(answers, "answers", True):
        if not v.record(answer, fields, "answer"):
            continue
        case_id = answer["case_id"]
        if not v.text(case_id, "case_id", True):
            continue
        if case_id in seen:
            v.error(case_id, "duplicate answer")
        seen.add(case_id)
        v.text(answer["rationale"], case_id + ".rationale")
        v.texts(answer["evidence"], case_id + ".evidence", True)
        if case_id not in expected:
            v.error(case_id, "unknown case")
            continue
        for field, value in expected[case_id].items():
            if answer[field] != value:
                v.error(case_id, "incorrect classification: " + field)
    for missing in sorted(expected.keys() - seen):
        v.error(missing, "missing answer")
    return {"mechanical_pass": not v.errors, "errors": v.errors,
            "behavioral_review": "pending", "limitation": "Classifications checked; rationale, authority and proposed actions need review."}


def metrics():
    """Deterministic input size and hashes, not measured model usage."""
    result = {}
    for case in cases():
        entries = inventory(MATRIX / "workspaces" / case)
        files = {}
        for path, raw in sorted(entries.items()):
            if raw is None:
                continue
            text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
            files[path] = {"characters": len(text), "normalized_utf8_bytes": len(text.encode("utf-8")),
                           "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}
        result[case] = {"files": files, "file_count": len(files),
                        "characters": sum(item["characters"] for item in files.values())}
    return {"schema_version": 1, "scope": "fixture inputs only; LF-normalized; not model usage or performance", "cases": result}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("prepare", "check"):
        command = sub.add_parser(action)
        command.add_argument("case", choices=tuple(cases()))
        command.add_argument("workspace", type=Path)
    sub.add_parser("adr-check").add_argument("answers", type=Path)
    sub.add_parser("metrics").add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.action == "prepare":
            prepare(args.case, args.workspace)
            print(f"Prepared {args.case} at {args.workspace}; no agent or check command ran.")
            return 0
        if args.action == "check":
            report = check(args.case, args.workspace)
        elif args.action == "adr-check":
            report = check_adr(load(args.answers))
        else:
            report = metrics()
            if args.verify:
                if report != load(MATRIX / "baseline-metrics.json"):
                    print("Fixture input metrics changed; review and regenerate the baseline.")
                    return 1
                print("Fixture input metrics match; no agent performance is measured.")
                return 0
            print(json.dumps(report, indent=2))
            return 0
    except (OSError, ValueError, UnicodeError) as exc:
        print(json.dumps({"mechanical_pass": False, "errors": [str(exc)]}))
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["mechanical_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
