#!/usr/bin/env python3
"""Validate adapter metadata and preview locations; never launch or install agents."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlparse

from project_records import Validator
from task_state import load

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "adapters"


def validate(document):
    v = Validator()
    fields = ("schema_version", "adapter_id", "adapter_version", "display_name", "runtime",
              "config", "locations", "capabilities", "delivery", "evidence", "verification")
    if not v.record(document, fields, "adapter"):
        return v.errors
    if type(document["schema_version"]) is not int or document["schema_version"] != 1:
        v.error("schema_version", "only integer version 1 is supported")
    if type(document["adapter_version"]) is not int or document["adapter_version"] < 1:
        v.error("adapter_version", "expected positive integer")
    v.text(document["adapter_id"], "adapter_id", True)
    v.text(document["display_name"], "display_name")
    runtime = document["runtime"]
    if v.record(runtime, ("interface", "filesystem", "executable", "version_args"), "runtime"):
        v.text(runtime["interface"], "runtime.interface", True)
        v.choice(runtime["filesystem"], ("local", "none"), "runtime.filesystem")
        if runtime["executable"] is not None:
            v.text(runtime["executable"], "runtime.executable")
        v.texts(runtime["version_args"], "runtime.version_args")
        if runtime["executable"] is None and runtime["version_args"]:
            v.error("runtime", "version arguments require an executable")
    config = document["config"]
    if v.record(config, ("home_env", "default_dir"), "config"):
        if config["home_env"] is not None and (
                not isinstance(config["home_env"], str)
                or not re.fullmatch(r"[A-Z][A-Z0-9_]*", config["home_env"])):
            v.error("config.home_env", "expected environment variable name or null")
        v.path(config["default_dir"], "config.default_dir")
    for row, at in v.rows(document["locations"], ("id", "kind", "scope", "base", "path", "evidence"), "locations"):
        v.choice(row["kind"], ("instructions", "skills"), at + ".kind")
        v.choice(row["scope"], ("user", "project"), at + ".scope")
        v.choice(row["base"], ("home", "config", "project"), at + ".base")
        v.path(row["path"], at + ".path")
        v.texts(row["evidence"], at + ".evidence", True, True)
        if (row["scope"] == "project") != (row["base"] == "project"):
            v.error(at, "project scope and base must agree")
    for row, at in v.rows(document["capabilities"], ("id", "status", "evidence", "notes"), "capabilities", True):
        v.choice(row["status"], ("documented", "observed", "unsupported", "unknown"), at + ".status")
        v.texts(row["evidence"], at + ".evidence", row["status"] != "unknown", True)
        v.text(row["notes"], at + ".notes")
    for row, at in v.rows(document["evidence"], ("id", "kind", "reference", "checked_on", "version", "platform"), "evidence", True):
        v.choice(row["kind"], ("official-docs", "local-version", "native-list", "native-load", "behavior", "fixture"), at + ".kind")
        v.text(row["reference"], at + ".reference")
        if row["kind"] == "official-docs":
            if isinstance(row["reference"], str):
                try:
                    parsed = urlparse(row["reference"])
                    valid_url = parsed.scheme == "https" and bool(parsed.hostname)
                except ValueError:
                    valid_url = False
                if not valid_url:
                    v.error(at, "official docs require an HTTPS source")
        else:
            v.path(row["reference"], at + ".reference")
        try:
            if not isinstance(row["checked_on"], str) or date.fromisoformat(row["checked_on"]).isoformat() != row["checked_on"]:
                raise ValueError()
        except ValueError:
            v.error(at, "checked_on must be YYYY-MM-DD")
        for field in ("version", "platform"):
            if row[field] is not None:
                v.text(row[field], at + "." + field)
        if row["kind"] in ("local-version", "native-list", "native-load", "behavior") and (
                row["version"] is None or row["platform"] is None):
            v.error(at, "native evidence requires version and platform")
    delivery = document["delivery"]
    if v.record(delivery, ("instructions", "skills", "instruction_target", "skill_target"), "delivery"):
        v.choice(delivery["instructions"], ("generated", "native-import", "unavailable"), "delivery.instructions")
        v.choice(delivery["skills"], ("native", "symlink", "unavailable"), "delivery.skills")
        for field in ("instruction_target", "skill_target"):
            if delivery[field] is not None:
                v.text(delivery[field], "delivery." + field, True)
    verification = document["verification"]
    if v.record(verification, ("level", "version", "platform", "evidence"), "verification"):
        v.choice(verification["level"], ("not-run", "version-only", "listed", "loaded", "exercised"), "verification.level")
        v.texts(verification["evidence"], "verification.evidence", verification["level"] != "not-run", True)
        for field in ("version", "platform"):
            if verification["level"] != "not-run":
                v.text(verification[field], "verification." + field)
            elif verification[field] is not None:
                v.error("verification", "not-run requires null version/platform")
    if v.errors:
        return v.errors
    evidence = {row["id"]: row for row in document["evidence"]}
    locations = {row["id"]: row for row in document["locations"]}
    capabilities = {row["id"]: row for row in document["capabilities"]}
    for row in [*document["locations"], *document["capabilities"], verification]:
        if not set(row["evidence"]) <= evidence.keys():
            v.error("evidence", "unknown evidence reference")
    if v.errors:
        return v.errors
    for row in document["capabilities"]:
        kinds = {evidence[key]["kind"] for key in row["evidence"]}
        if row["status"] == "documented" and "official-docs" not in kinds:
            v.error(row["id"], "documented capability needs official documentation")
        if row["status"] == "observed" and not kinds.intersection(("native-list", "native-load", "behavior")):
            v.error(row["id"], "observed capability needs native discovery/behavior evidence")
    required = {"version-only": "local-version", "listed": "native-list", "loaded": "native-load", "exercised": "behavior"}
    if verification["level"] in required:
        if not any(evidence[key]["kind"] == required[verification["level"]]
                   and evidence[key]["version"] == verification["version"]
                   and evidence[key]["platform"] == verification["platform"] for key in verification["evidence"]):
            v.error("verification", "level requires matching native evidence, not docs or fixtures")
    for kind, target in (("instructions", "instruction_target"), ("skills", "skill_target")):
        location = locations.get(delivery[target])
        if delivery[kind] == "unavailable":
            if delivery[target] is not None:
                v.error("delivery", "unavailable delivery requires null target")
        elif location is None or location["kind"] != kind or location["scope"] != "user":
            v.error("delivery", "target must identify a user location of the right kind")
    for mode, capability in (("symlink", "skill-symlinks"), ("native-import", "instruction-imports")):
        if mode in (delivery["skills"], delivery["instructions"]) and capabilities.get(capability, {}).get("status") not in ("documented", "observed"):
            v.error("delivery", mode + " needs supporting capability evidence")
    if runtime["filesystem"] == "none" and (
            document["locations"] or delivery["instructions"] != "unavailable" or delivery["skills"] != "unavailable"):
        v.error("runtime", "no local filesystem requires unavailable local delivery and no locations")
    return v.errors


def preview(document, home, project, config_home=None):
    """Resolve declared candidates only, with explicit roots; no filesystem inspection."""
    errors = validate(document)
    if errors:
        raise ValueError("; ".join(errors))
    home, project = Path(home), Path(project)
    config = Path(config_home) if config_home is not None else home / document["config"]["default_dir"]
    if not all(path.is_absolute() for path in (home, project, config)):
        raise ValueError("home, project and config-home must be absolute paths for this OS")
    roots = {"home": home, "project": project, "config": config}
    return {"adapter_id": document["adapter_id"], "locations": {
        row["id"]: str(roots[row["base"]] / row["path"]) for row in document["locations"]},
        "verification": document["verification"], "qualification": "pending",
        "scope": "declared candidates only; no scan, install, native load or model call"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="?", type=Path, help="omit to validate the bundled catalog")
    parser.add_argument("--home", type=Path)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--config-home", type=Path, help="explicit native config override; environment is not read")
    args = parser.parse_args(argv)
    if any(value is not None for value in (args.home, args.project, args.config_home)) and not (args.manifest and args.home and args.project):
        parser.error("preview requires a manifest, --home and --project")
    try:
        paths = [args.manifest] if args.manifest else sorted(CATALOG.glob("*.json"))
        if not paths:
            raise ValueError("adapter catalog is empty")
        reports, ids = [], set()
        for path in paths:
            document = load(path)
            errors = validate(document)
            if not errors:
                if document["adapter_id"] in ids:
                    errors.append("duplicate adapter_id")
                ids.add(document["adapter_id"])
            reports.append({"manifest": path.name, "valid": not errors, "errors": errors})
            if not errors and args.home:
                reports[-1]["preview"] = preview(document, args.home, args.project, args.config_home)
        print(json.dumps(reports, indent=2))
        return 0 if all(row["valid"] for row in reports) else 1
    except OSError as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}))
        return 2
    except (ValueError, UnicodeError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
