---
type: reference
status: implemented
updated: 2026-11-15
---

# Workspace assessment and check evidence formats

These optional version 1 JSON records describe a workspace, its assessed gaps, and observed command results. They complement [combined task state](TASK_STATE.md), which holds the short plan and current progress. Existing authoritative Markdown or tracker records can serve these responsibilities. Create records only for concrete needs; do not generate all examples or duplicate existing authorities merely to adopt the toolkit. The schemas below govern opt-in JSON, not every project's documents.

Use the three [workspace](../templates/workspace.example.json), [assessment](../templates/assessment.example.json), and [check-evidence](../templates/check-evidence.example.json) examples together. They are fictitious and claim no executed checks.

## Shared conventions

Each record requires `schema_version: 1`, a `record_type`, its stable kebab-case ID, and `recorded_at` with an ISO 8601 timezone. All documented fields are required, unknown fields are errors, and arrays may be empty unless noted. The existing strict loader rejects duplicate keys, nonstandard JSON constants, and files over 64 KiB. A check-evidence file is an array of records under the same size bound.

Paths are normalized `/`-separated relative paths, with `.` allowed for a root. Absolute paths, parent traversal, drive syntax, backslashes, NULs, and line breaks are invalid. Paths are descriptive and are not resolved against disk during validation. A planned repository or document need not exist yet.

A source reference is `{repository, path}`. `repository` is a declared repository ID and `path` is relative to that repository; `repository: null` makes the path relative to the workspace root, for example a shared product brief. Use repository IDs rather than embedding machine-specific checkout paths in other records. Reconcile recorded paths when relocating a workspace.

IDs connect records; they do not prove truth, authorization, or freshness. Retain observed revisions, worktree state, environmental limits, and evidence sources. Recheck relevant code and dirty/untracked work on resume. Do not overwrite another session's newer record without reconciling it. The validators only read supplied records. They never run the commands those records describe.

Update the workspace map when repository membership, ownership, commands, or authoritative sources change. Refresh an assessment when its supporting facts change; its author owns reconciling findings and alignment steps. Preserve each observed check result under its own ID, recording a new result for a rerun instead of rewriting history. Keep only relevant evidence in the active bundle and link older results from historical documentation. Existing architecture/runbook files remain authoritative for project facts; task state remains authoritative for current work, and ADRs for accepted decisions.

## Workspace

`record_type` is `workspace`; identity is `workspace_id`.

| Field | Required contents |
| --- | --- |
| `lifecycle` | `new` or `existing`, describing the project rather than whether this checkout is fresh |
| `repository_mode` | `single` for exactly one repository, or `multiple` for two or more |
| `repositories` | Nonempty list of unique `id`, unique `path`, `availability` (`planned`, `present`, `unavailable`), nullable `revision`, `owner`, and `responsibility` |
| `documents` | Unique `id`, `source` reference, `purpose`, and `authority` (`current`, `historical`, `proposed`) |
| `commands` | Unique `id`, `repository` ID, repository-relative `cwd`, nonempty `argv` string array, and `purpose` |
| `contracts` | Unique `id`, `owner_repository`, nonempty unique `consumers` repository IDs, and `source` reference in the owning repository |

All repository references must resolve within the workspace record. Only a `present` repository can claim an observed revision; use null for unknown/unversioned, planned, or unavailable repositories. Availability and lifecycle are independent: an existing product can have a missing checkout or a planned component. Ownership can explicitly be unknown pending investigation rather than invented.

Each repository owns its local facts; the workspace map points to authoritative documents and contracts. Separate repositories may hold different technologies. Do not infer that every multi-repository product is existing or that every new product should be a monorepo.

The compact `workspace` inside task-state v1 is a snapshot projection: its `id` equals `workspace_id`, and its repositories use the same IDs, paths, and observed revisions. It is not a second full workspace map. Migrate equivalent facts from existing architecture/runbook files by linking to them, not copying their entire contents.

## Assessment

`record_type` is `assessment`; identity is `assessment_id`. Include `workspace_id` and a nonempty `scope` array of unique repository IDs. `findings` and `alignment_steps` may both be empty for a healthy foundation; no defects or rewrites need to be invented.

Each finding has:

- Unique `id`, `category` (`documentation`, `tooling`, `engineering`, `architecture`), and `impact` (`low`, `medium`, `high`).
- `certainty`: `verified`, `uncertain`, or `information-gap`, plus a concrete `summary`.
- `sources`: source references; `check_ids`: unique IDs of supplied check-evidence records. A verified finding needs at least one source or check reference.
- `action`: `preserve`, `correct`, `consolidate`, `add`, or `investigate`, plus a concrete `recommendation`. Uncertainty or missing information requires investigation before recommending correction.

Sources must be in assessment scope or at workspace level. A referenced failed check can support a verified defect; a skipped check can support a verified coverage gap. The validator cannot determine whether a check supports the prose claim. Review that relationship explicitly.

Each alignment step has unique `id`, nonempty `finding_ids`, `depends_on`, `action`, and nonempty `acceptance` strings. Findings must exist; dependencies must identify earlier steps, ruling out cycles and forward references. This ordered plan is a proposal and does not authorize its execution. Keep assessment findings distinct from architectural decisions and current task status.

## Check evidence

`record_type` is `check-evidence`; identity is `check_id`. Each record describes one command outcome or one explicit decision not to run it.

| Field | Required contents |
| --- | --- |
| `workspace_id` | Workspace being checked |
| `repositories` | Nonempty snapshot list of unique `id`, nullable observed `revision`, and `worktree` (`clean`, `dirty`, `unknown`); include counterparts for integration evidence |
| `command` | `repository` ID, repository-relative `cwd`, and nonempty `argv` array; record the actual invocation |
| `environment` | Relevant runtime/platform/configuration description without secrets |
| `status` | `passed`, `failed`, `skipped`, or `unavailable` |
| `exit_code` | Integer zero for passed, nonzero for failed, null for unexecuted |
| `duration_seconds` | Finite nonnegative elapsed duration for executed commands, otherwise null |
| `summary` | Observed outcome, or the reason the check was skipped/unavailable |
| `artifacts` | Source references to bounded reports or evidence, rather than embedded logs |
| `limitations` | Coverage exclusions, unknown revisions, environmental differences, or other material limits |

The command repository must be in the check's snapshot. Executed checks supplied as evidence for the current workspace must match its repository revisions and reference present repositories. Historical evidence with different revisions should remain a historical record, not be silently relabeled as current. Matching null revisions still needs explicit unversioned limitations and source verification.

`passed` means the recorded command exited successfully; it does not imply sufficient test coverage, owner acceptance, deployment, or a correct prose assessment. These checks do not execute stored `argv`, shell text, paths, or references. Skipped/unavailable results never become passes because tooling is absent.

## Validation

```bash
python automation/project_records.py templates/workspace.example.json --assessment templates/assessment.example.json --checks templates/check-evidence.example.json
```

The workspace is required; `--assessment` and `--checks` are optional. Supplying an assessment that references a check requires supplying that evidence. Bundle validation checks workspace identities, repository references, check IDs, finding/step dependencies, and current evidence revisions as well as each format. An explicitly null record is invalid, not an omitted record.

Exit codes are 0 for valid, 1 for invalid content, and 2 for unreadable input. Validation does not inspect application files or execute commands. Use the [project matrix and review rubric](../evals/project-matrix/README.md) for behavioral evaluation.
