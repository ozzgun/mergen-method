---
type: reference
status: implemented
updated: 2026-11-15
---

# Combined task state and optional JSON format

Default to one readable combined plan/progress record per substantial task. Reuse the project's Markdown or issue tracker; the [existing handoff template](../templates/project/docs/knowledge/session-handoff.template.md) now serves both purposes. Small tasks can stay in the conversation. Keep concurrent task records separate.

The record holds the objective and criteria, a short ordered plan with its current step, established facts/choices, evidence links, next action and human dependencies. Split a detailed plan only when its size or independent use warrants it. A handoff updates the same record; it does not create another memory store.

Task-state v1 is the existing optional UTF-8 JSON representation for tooling and evaluations. The [example](../templates/task-state.example.json) is fictitious. The validator checks JSON only, not Markdown or trackers. Do not maintain both representations independently. V1's free-text `checkpoint` can retain a short plan/current step or link an existing detailed plan; no new required fields or schema migration are introduced here.

## Fields

When choosing JSON v1, all fields below are required. This requirement does not apply to Markdown or imply that every task needs a record. Use empty arrays when there are no items. Unknown fields and unsupported schema versions are rejected to expose misspellings and incompatible producers.

| Field | Meaning |
| --- | --- |
| `schema_version` | Integer `1` |
| `task_id` | Stable lowercase kebab-case identifier for this task |
| `objective` | User's intended outcome; preserve it through clarifications unless explicitly replaced |
| `status` | `active`, `blocked`, `paused`, or `completed` |
| `updated_at` | ISO 8601 timestamp with timezone, recording when this checkpoint was reconciled |
| `workspace` | `id` and `repositories`; each repository has a unique `id`, a workspace-relative `path`, and `revision` (observed revision or `null` if unavailable/unversioned) |
| `scope` | `in` lists deliverables or work boundaries; `out` lists exclusions; `references` contains `path` and `purpose` pairs explaining why examples are relevant |
| `acceptance` | Nonempty list of unique criterion `id`, `description`, `status` (`pending` or `met`), and `evidence` references |
| `checkpoint` | What is established now, short plan/current step (or detailed-plan link), and connection to the objective |
| `next_action` | One concrete action, or `null` only when completed |
| `blockers` | Items with `need`, `blocks`, and `owner`; `owner` names the human, agent, or external dependency able to resolve the need |
| `deferred` | Unrelated findings with `finding` and `source`; recording one does not authorize acting on it |

Repository paths use `/`, allow `.` for the workspace root, and stay within that root. They need not exist yet for a new project. Reference and evidence strings can identify repository paths, commands/results, or external records; validation does not open or execute them. Keep secrets and full logs out of state.

## Consistency rules

- A `met` criterion needs at least one evidence reference. `completed` requires every criterion to be met, no blockers, and a null next action.
- An unfinished task needs a next action. A `blocked` task needs a recorded blocker; an `active` task may have a blocked dependent action while independent work proceeds.
- Use `paused` for an actual requested pause. State is descriptive, not an instruction to stop an authorized task automatically.
- Preserve task identity across sessions and clarifications. Update scope/criteria when the user changes requirements. Explicit replacement should be recorded as a new task with an evidence link to the prior task where useful.
- Reconcile conflicting updates before writing; do not silently overwrite another session's newer state. This version has no concurrency or atomic-update mechanism.
- On resume, compare repository identity/revision and relevant worktree changes, including untracked work. A matching revision alone does not prove fresh evidence. The timestamp is not a freshness guarantee.
- Update at meaningful checkpoints and replace obsolete current statements. Keep durable architecture and detailed historical evidence in their authoritative homes.

## Validation

```bash
python automation/task_state.py templates/task-state.example.json
python automation/task_state.py /path/to/task-state.json
```

The dependency-free validator checks structure, identifiers, timezone-bearing timestamps, portable repository paths, and the consistency rules above. It refuses files over 64 KiB, duplicate JSON keys, and nonstandard numeric values. It returns 0 for valid state, 1 for invalid content, and 2 for unreadable input. This is a state-record limit, not a model token budget.

The validator does not prove that the objective is correct, evidence is true, a decision was authorized, or files are current. Those require source verification and behavioral review. The complementary [workspace, assessment, and check-evidence formats](PROJECT_RECORDS.md) hold shared context and detailed evidence without expanding the active task record into a history log.
