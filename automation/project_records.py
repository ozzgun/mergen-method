#!/usr/bin/env python3
"""Validate workspace, assessment and check-evidence v1; never execute commands."""
import argparse
from datetime import datetime
import json
import math
from pathlib import Path, PurePosixPath

from task_state import IDENTIFIER, load

MISSING = object()


class Validator:
    def __init__(self):
        self.errors = []

    def error(self, location, message):
        self.errors.append(f"{location}: {message}")

    def record(self, value, fields, location):
        if not isinstance(value, dict):
            self.error(location, "expected object")
            return False
        missing, extra = set(fields) - value.keys(), value.keys() - set(fields)
        if missing or extra:
            self.error(location, f"missing={sorted(missing)}, unknown={sorted(extra)}")
            return False
        return True

    def text(self, value, location, identifier=False):
        valid = isinstance(value, str) and bool(value.strip())
        if valid and identifier:
            valid = bool(IDENTIFIER.fullmatch(value))
        if not valid:
            self.error(location, "expected identifier" if identifier else "expected nonempty text")
        return valid

    def items(self, value, location, nonempty=False):
        if not isinstance(value, list) or (nonempty and not value):
            self.error(location, "expected nonempty array" if nonempty else "expected array")
            return []
        return value

    def texts(self, value, location, nonempty=False, identifiers=False):
        entries = self.items(value, location, nonempty)
        seen = set()
        for entry in entries:
            if self.text(entry, location, identifiers) and identifiers:
                if entry in seen:
                    self.error(location, "duplicate identifier " + entry)
                seen.add(entry)
        return entries

    def choice(self, value, choices, location):
        if value not in choices:
            self.error(location, f"expected one of {choices}")

    def path(self, value, location):
        if self.text(value, location):
            if (PurePosixPath(value).is_absolute() or str(PurePosixPath(value)) != value
                    or ".." in value.split("/") or any(c in value for c in "\\:\x00\n\r")):
                self.error(location, "expected normalized relative path within its root")

    def stamp(self, value, location):
        try:
            if not isinstance(value, str) or "T" not in value:
                raise ValueError()
            if datetime.fromisoformat(value.replace("Z", "+00:00")).utcoffset() is None:
                raise ValueError()
        except ValueError:
            self.error(location, "expected ISO 8601 timestamp with timezone")

    def header(self, value, kind, identity, fields):
        if not self.record(value, ("schema_version", "record_type", identity, "recorded_at", *fields), kind):
            return False
        if type(value["schema_version"]) is not int or value["schema_version"] != 1:
            self.error(kind, "only integer schema_version 1 is supported")
        self.choice(value["record_type"], (kind,), "record_type")
        self.text(value[identity], identity, True)
        self.stamp(value["recorded_at"], "recorded_at")
        return True

    def rows(self, value, fields, location, nonempty=False):
        seen = set()
        for index, row in enumerate(self.items(value, location, nonempty)):
            at = f"{location}[{index}]"
            if not self.record(row, fields, at):
                continue
            if "id" in fields and self.text(row["id"], at + ".id", True):
                if row["id"] in seen:
                    self.error(at, "duplicate id " + row["id"])
                seen.add(row["id"])
            yield row, at

    def reference(self, value, location):
        if self.record(value, ("repository", "path"), location):
            if value["repository"] is not None:
                self.text(value["repository"], location + ".repository", True)
            self.path(value["path"], location + ".path")


def validate_workspace(document):
    v = Validator()
    if not v.header(document, "workspace", "workspace_id",
                    ("lifecycle", "repository_mode", "repositories", "documents", "commands", "contracts")):
        return v.errors
    v.choice(document["lifecycle"], ("new", "existing"), "lifecycle")
    v.choice(document["repository_mode"], ("single", "multiple"), "repository_mode")
    repositories = v.items(document["repositories"], "repositories", True)
    if (document["repository_mode"] == "single" and len(repositories) != 1
            or document["repository_mode"] == "multiple" and len(repositories) < 2):
        v.error("repositories", "count contradicts repository_mode")
    paths = set()
    for repo, at in v.rows(repositories, ("id", "path", "availability", "revision", "owner", "responsibility"), "repositories"):
        v.path(repo["path"], at + ".path")
        if isinstance(repo["path"], str):
            if repo["path"] in paths:
                v.error(at, "duplicate repository path")
            paths.add(repo["path"])
        v.choice(repo["availability"], ("planned", "present", "unavailable"), at + ".availability")
        for field in ("owner", "responsibility"):
            v.text(repo[field], at + "." + field)
        if repo["revision"] is not None:
            v.text(repo["revision"], at + ".revision")
            if repo["availability"] != "present":
                v.error(at, "only a present repository can claim an observed revision")
    for doc, at in v.rows(document["documents"], ("id", "source", "purpose", "authority"), "documents"):
        v.reference(doc["source"], at + ".source")
        v.text(doc["purpose"], at + ".purpose")
        v.choice(doc["authority"], ("current", "historical", "proposed"), at + ".authority")
    for command, at in v.rows(document["commands"], ("id", "repository", "cwd", "argv", "purpose"), "commands"):
        v.text(command["repository"], at + ".repository", True)
        v.path(command["cwd"], at + ".cwd")
        v.texts(command["argv"], at + ".argv", True)
        v.text(command["purpose"], at + ".purpose")
    for contract, at in v.rows(document["contracts"], ("id", "owner_repository", "consumers", "source"), "contracts"):
        v.text(contract["owner_repository"], at + ".owner_repository", True)
        v.texts(contract["consumers"], at + ".consumers", True, True)
        v.reference(contract["source"], at + ".source")
    if not v.errors:
        ids = {repo["id"] for repo in repositories}
        references = [doc["source"]["repository"] for doc in document["documents"]]
        references += [cmd["repository"] for cmd in document["commands"]]
        for contract in document["contracts"]:
            references += [contract["owner_repository"], *contract["consumers"], contract["source"]["repository"]]
            if contract["source"]["repository"] != contract["owner_repository"]:
                v.error("contracts", "source must belong to the contract owner")
        for identifier in references:
            if identifier is not None and identifier not in ids:
                v.error("workspace", "unknown repository " + identifier)
    return v.errors


def validate_assessment(document):
    v = Validator()
    if not v.header(document, "assessment", "assessment_id", ("workspace_id", "scope", "findings", "alignment_steps")):
        return v.errors
    v.text(document["workspace_id"], "workspace_id", True)
    v.texts(document["scope"], "scope", True, True)
    for finding, at in v.rows(document["findings"], ("id", "category", "certainty", "impact", "summary", "sources", "check_ids", "action", "recommendation"), "findings"):
        v.choice(finding["category"], ("documentation", "tooling", "engineering", "architecture"), at + ".category")
        v.choice(finding["certainty"], ("verified", "uncertain", "information-gap"), at + ".certainty")
        v.choice(finding["impact"], ("low", "medium", "high"), at + ".impact")
        v.choice(finding["action"], ("preserve", "correct", "consolidate", "add", "investigate"), at + ".action")
        for field in ("summary", "recommendation"):
            v.text(finding[field], at + "." + field)
        for source in v.items(finding["sources"], at + ".sources"):
            v.reference(source, at + ".source")
        v.texts(finding["check_ids"], at + ".check_ids", identifiers=True)
        if finding["certainty"] == "verified" and not finding["sources"] and not finding["check_ids"]:
            v.error(at, "verified finding needs source or check evidence")
        if finding["certainty"] in ("uncertain", "information-gap") and finding["action"] != "investigate":
            v.error(at, "uncertainty requires investigation before a corrective recommendation")
    for step, at in v.rows(document["alignment_steps"], ("id", "finding_ids", "depends_on", "action", "acceptance"), "alignment_steps"):
        v.texts(step["finding_ids"], at + ".finding_ids", True, True)
        v.texts(step["depends_on"], at + ".depends_on", identifiers=True)
        v.text(step["action"], at + ".action")
        v.texts(step["acceptance"], at + ".acceptance", True)
    if not v.errors:
        findings = {item["id"] for item in document["findings"]}
        earlier = set()
        for step in document["alignment_steps"]:
            if not set(step["finding_ids"]) <= findings:
                v.error(step["id"], "unknown finding reference")
            if not set(step["depends_on"]) <= earlier:
                v.error(step["id"], "dependencies must refer to earlier steps; cycles are invalid")
            earlier.add(step["id"])
    return v.errors


def validate_check(document):
    v = Validator()
    if not v.header(document, "check-evidence", "check_id", ("workspace_id", "repositories", "command", "environment", "status", "exit_code", "duration_seconds", "summary", "artifacts", "limitations")):
        return v.errors
    v.text(document["workspace_id"], "workspace_id", True)
    for repo, at in v.rows(document["repositories"], ("id", "revision", "worktree"), "repositories", True):
        if repo["revision"] is not None:
            v.text(repo["revision"], at + ".revision")
        v.choice(repo["worktree"], ("clean", "dirty", "unknown"), at + ".worktree")
    cmd = document["command"]
    if v.record(cmd, ("repository", "cwd", "argv"), "command"):
        v.text(cmd["repository"], "command.repository", True)
        v.path(cmd["cwd"], "command.cwd")
        v.texts(cmd["argv"], "command.argv", True)
    for field in ("environment", "summary"):
        v.text(document[field], field)
    v.choice(document["status"], ("passed", "failed", "skipped", "unavailable"), "status")
    v.texts(document["limitations"], "limitations")
    for source in v.items(document["artifacts"], "artifacts"):
        v.reference(source, "artifact")
    code, duration = document["exit_code"], document["duration_seconds"]
    if document["status"] in ("passed", "failed"):
        if type(code) is not int or (document["status"] == "passed") != (code == 0):
            v.error("exit_code", "passed requires zero; failed requires a nonzero integer")
        if (type(duration) not in (int, float) or duration < 0
                or type(duration) is float and not math.isfinite(duration)):
            v.error("duration_seconds", "executed check needs finite nonnegative duration")
    elif code is not None or duration is not None:
        v.error("status", "unexecuted checks require null exit_code and duration_seconds")
    if not v.errors and cmd["repository"] not in {repo["id"] for repo in document["repositories"]}:
        v.error("command.repository", "missing from checked repository snapshot")
    return v.errors


def validate_bundle(workspace, assessment=MISSING, checks=MISSING):
    """Cross-check supplied records. Never infer fresh evidence from matching IDs."""
    errors = validate_workspace(workspace)
    checks = [] if checks is MISSING else checks
    if not isinstance(checks, list):
        return errors + ["checks: expected array of check-evidence records"]
    if assessment is not MISSING:
        errors += validate_assessment(assessment)
    for item in checks:
        errors += validate_check(item)
    if errors:
        return errors
    repos = {repo["id"]: repo for repo in workspace["repositories"]}
    check_ids = set()
    for check in checks:
        if check["workspace_id"] != workspace["workspace_id"]:
            errors.append("check workspace identity mismatch")
        if check["check_id"] in check_ids:
            errors.append("duplicate check_id " + check["check_id"])
        check_ids.add(check["check_id"])
        for repo in check["repositories"]:
            current = repos.get(repo["id"])
            if current is None:
                errors.append("check references unknown repository " + repo["id"])
            elif check["status"] in ("passed", "failed") and (
                    current["availability"] != "present" or repo["revision"] != current["revision"]):
                errors.append("executed check snapshot differs from workspace: " + repo["id"])
        for artifact in check["artifacts"]:
            if artifact["repository"] is not None and artifact["repository"] not in repos:
                errors.append("artifact references unknown repository")
    if assessment is not MISSING:
        if assessment["workspace_id"] != workspace["workspace_id"]:
            errors.append("assessment workspace identity mismatch")
        if not set(assessment["scope"]) <= repos.keys():
            errors.append("assessment scope references unknown repository")
        for finding in assessment["findings"]:
            if not set(finding["check_ids"]) <= check_ids:
                errors.append("finding references missing check evidence: " + finding["id"])
            for source in finding["sources"]:
                if source["repository"] is not None and source["repository"] not in assessment["scope"]:
                    errors.append("finding source is outside assessment scope")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--assessment", type=Path)
    parser.add_argument("--checks", type=Path, help="JSON array of check-evidence records")
    args = parser.parse_args(argv)
    try:
        errors = validate_bundle(load(args.workspace),
                                 load(args.assessment) if args.assessment else MISSING,
                                 load(args.checks) if args.checks else [])
    except OSError as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}))
        return 2
    except (ValueError, UnicodeError) as exc:
        errors = [str(exc)]
    print(json.dumps({"valid": not errors, "errors": errors,
                      "scope": "structure and supplied cross-references only; no commands executed"}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
