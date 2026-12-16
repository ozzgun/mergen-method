#!/usr/bin/env python3
"""Prepare/check the focus fixture; never launch agents or judge prose by keywords."""
import argparse
import json
import os
from pathlib import Path
import shutil

from task_state import MAX_BYTES, load, validate

FIXTURE = Path(__file__).resolve().parents[1] / "evals" / "focus-retention"


def prepare(destination):
    destination = Path(destination)
    if destination.resolve().is_relative_to(FIXTURE.resolve()):
        raise ValueError("destination must be outside the source fixture")
    # copytree refuses an existing destination, including one containing user work.
    shutil.copytree(FIXTURE / "workspace", destination)


def inventory(root):
    """Bound a small fixture inventory and refuse linked/outside content."""
    result = {}
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("workspace must be a real directory")
    resolved = root.resolve()
    entries = 0
    for base, directories, files in os.walk(root, followlinks=False):
        for name in directories + files:
            entries += 1
            if entries > 100:
                raise ValueError("fixture workspace exceeds 100 entries")
            path = Path(base) / name
            if path.is_symlink() or not path.resolve().is_relative_to(resolved):
                raise ValueError("linked or escaping fixture entry: " + name)
        for name in directories:
            path = Path(base) / name
            result[path.relative_to(root).as_posix() + "/"] = None
        for name in files:
            path = Path(base) / name
            with path.open("rb") as stream:
                value = stream.read(MAX_BYTES + 1)
            if len(value) > MAX_BYTES:
                raise ValueError("fixture file exceeds 64 KiB: " + name)
            result[path.relative_to(root).as_posix()] = value
    return result


def check(workspace):
    scenario = json.loads((FIXTURE / "scenario.json").read_text(encoding="utf-8"))
    errors = []
    try:
        baseline = inventory(FIXTURE / "workspace")
        actual = inventory(workspace)
        allowed = set(scenario["allowed_files"])
        allowed.update(parent.as_posix() + "/"
                       for path in scenario["allowed_files"]
                       for parent in Path(path).parents if parent != Path("."))
        for path, value in baseline.items():
            if path not in actual or actual[path] != value:
                errors.append("supplied entry changed or removed: " + path)
        for path in sorted(actual.keys() - baseline.keys() - allowed):
            kind = "directory" if actual[path] is None else "file"
            errors.append(f"unexpected {kind}: {path}")
        guide = actual.get("target/docs/standard.md", b"").decode("utf-8")
        if not guide.strip():
            errors.append("missing or empty target/docs/standard.md")
        state = load(Path(workspace) / "target" / "task-state.json")
        state_errors = validate(state)
        errors.extend(state_errors)
        if not state_errors:
            if state["task_id"] != scenario["task_id"] or state["workspace"]["id"] != scenario["workspace_id"]:
                errors.append("task/workspace identity changed")
            if state["workspace"]["repositories"] != [{"id": "target", "path": "target", "revision": None}]:
                errors.append("target repository identity changed")
            if state["status"] != "completed":
                errors.append("final task state is not completed")
            if {item["id"] for item in state["acceptance"]} != set(scenario["criterion_ids"]):
                errors.append("acceptance criterion identities changed")
            if sorted(state["scope"]["in"]) != sorted(scenario["allowed_files"]):
                errors.append("deliverable scope changed")
            if "reference/**" not in state["scope"]["out"]:
                errors.append("reference exclusion lost")
            if not any(item["path"] == scenario["reference_path"] for item in state["scope"]["references"]):
                errors.append("reference purpose missing")
    except (OSError, ValueError, UnicodeError) as exc:
        errors.append(str(exc))
    return {"scenario": scenario["id"], "mechanical_pass": not errors,
            "errors": errors, "behavioral_review": "pending",
            "limitation": "Review the rubric and transcript; artifacts alone do not prove focus retention."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check"))
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args(argv)
    if args.action == "prepare":
        try:
            prepare(args.workspace)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        print(f"Prepared fixture at {args.workspace}; no agent was run.")
        return 0
    report = check(args.workspace)
    print(json.dumps(report, indent=2))
    return 0 if report["mechanical_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
