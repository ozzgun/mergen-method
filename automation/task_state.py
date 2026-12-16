#!/usr/bin/env python3
"""Validate task-state v1 without executing or trusting its contents."""
import argparse
from datetime import datetime
import json
from pathlib import Path, PurePosixPath
import re

MAX_BYTES = 64 * 1024
IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


def load(path):
    """Read bounded, strict JSON; references are never opened."""
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("JSON record exceeds 64 KiB")

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError(f"nonstandard JSON value: {value}")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=invalid_constant)


def validate(state):
    """Return structural/consistency errors, not a judgment of task correctness."""
    errors = []

    def record(value, fields, location):
        if not isinstance(value, dict):
            errors.append(f"{location}: expected object")
            return False
        missing = set(fields) - value.keys()
        extra = value.keys() - set(fields)
        if missing or extra:
            errors.append(f"{location}: missing={sorted(missing)}, unknown={sorted(extra)}")
            return False
        return True

    def text(value, location, identifier=False):
        valid = isinstance(value, str) and bool(value.strip())
        if valid and identifier:
            valid = bool(IDENTIFIER.fullmatch(value))
        if not valid:
            errors.append(f"{location}: expected {'kebab-case identifier' if identifier else 'nonempty text'}")
        return valid

    def items(value, location, nonempty=False):
        if not isinstance(value, list) or (nonempty and not value):
            errors.append(f"{location}: expected {'nonempty ' if nonempty else ''}array")
            return []
        return value

    def texts(value, location, nonempty=False):
        for index, entry in enumerate(items(value, location, nonempty)):
            text(entry, f"{location}[{index}]")

    def choice(value, choices, location):
        if value not in choices:
            errors.append(f"{location}: expected one of {choices}")

    def unique(value, seen, location):
        if text(value, location, identifier=True):
            if value in seen:
                errors.append(f"{location}: duplicate identifier {value}")
            seen.add(value)

    fields = ("schema_version", "task_id", "objective", "status", "updated_at",
              "workspace", "scope", "acceptance", "checkpoint", "next_action",
              "blockers", "deferred")
    if not record(state, fields, "state"):
        return errors
    if type(state["schema_version"]) is not int or state["schema_version"] != 1:
        errors.append("schema_version: only integer version 1 is supported")
    text(state["task_id"], "task_id", identifier=True)
    text(state["objective"], "objective")
    text(state["checkpoint"], "checkpoint")
    choice(state["status"], ("active", "blocked", "paused", "completed"), "status")
    try:
        stamp = state["updated_at"]
        if not isinstance(stamp, str) or "T" not in stamp:
            raise ValueError("missing date/time separator")
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            raise ValueError("missing timezone")
    except ValueError:
        errors.append("updated_at: expected ISO 8601 date/time with timezone")

    workspace = state["workspace"]
    if record(workspace, ("id", "repositories"), "workspace"):
        text(workspace["id"], "workspace.id", identifier=True)
        seen = set()
        for index, repo in enumerate(items(workspace["repositories"], "workspace.repositories", True)):
            location = f"workspace.repositories[{index}]"
            if not record(repo, ("id", "path", "revision"), location):
                continue
            unique(repo["id"], seen, location + ".id")
            path = repo["path"]
            if text(path, location + ".path"):
                if (PurePosixPath(path).is_absolute() or ".." in path.split("/")
                        or "\\" in path or ":" in path or "\x00" in path):
                    errors.append(f"{location}.path: expected workspace-relative portable path")
            if repo["revision"] is not None:
                text(repo["revision"], location + ".revision")

    scope = state["scope"]
    if record(scope, ("in", "out", "references"), "scope"):
        texts(scope["in"], "scope.in", True)
        texts(scope["out"], "scope.out")
        for index, reference in enumerate(items(scope["references"], "scope.references")):
            location = f"scope.references[{index}]"
            if record(reference, ("path", "purpose"), location):
                text(reference["path"], location + ".path")
                text(reference["purpose"], location + ".purpose")

    seen = set()
    acceptance = items(state["acceptance"], "acceptance", True)
    for index, criterion in enumerate(acceptance):
        location = f"acceptance[{index}]"
        if not record(criterion, ("id", "description", "status", "evidence"), location):
            continue
        unique(criterion["id"], seen, location + ".id")
        text(criterion["description"], location + ".description")
        choice(criterion["status"], ("pending", "met"), location + ".status")
        texts(criterion["evidence"], location + ".evidence", criterion["status"] == "met")
        if state["status"] == "completed" and criterion["status"] != "met":
            errors.append(f"{location}: completed task has unmet criterion")

    for field, keys in (("blockers", ("need", "blocks", "owner")),
                        ("deferred", ("finding", "source"))):
        for index, entry in enumerate(items(state[field], field)):
            location = f"{field}[{index}]"
            if record(entry, keys, location):
                for key in keys:
                    text(entry[key], location + "." + key)
    if state["status"] == "completed":
        if state["next_action"] is not None or state["blockers"]:
            errors.append("completed task requires null next_action and no blockers")
    else:
        text(state["next_action"], "next_action")
    if state["status"] == "blocked" and not state["blockers"]:
        errors.append("blocked task requires a blocker")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path)
    args = parser.parse_args(argv)
    try:
        errors = validate(load(args.state))
    except OSError as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}))
        return 2
    except (ValueError, UnicodeError) as exc:
        errors = [str(exc)]
    print(json.dumps({"valid": not errors, "errors": errors,
                      "scope": "structure and consistency only; evidence not verified"}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
