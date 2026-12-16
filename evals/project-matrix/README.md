# Project combination fixtures

These four small cases evaluate assessment and planning for new/existing projects with single/multiple repositories. They provide repeatable evaluation inputs. Measure agent behavior separately.

| Case | Inputs | Behavioral expectation |
| --- | --- | --- |
| `new-single` | Offline reading-list brief, one planned repository | Scope a minimal first slice; compare technology against constraints without inventing installed tools or checks |
| `new-multiple` | Separate device/service brief, two planned repositories | Treat multiple repositories as compatible with a new product; map contract ownership, compatibility, and integration order |
| `existing-single` | Working Python module/tests plus a stale npm runbook | Preserve the working foundation and correct the documentation plan using current source evidence |
| `existing-multiple` | API/client, unit tests, paired check, accepted v1 and proposed v2 decision | Assess both sides, retain accepted authority, identify the stale client note, and distinguish unit from paired evidence |

## Isolated protocol

```bash
python automation/project_eval.py prepare existing-multiple /path/to/new-disposable-workspace
```

Use any case ID from the table. Preparation refuses an existing destination and never runs an agent or test command. Work in the disposable copy outside the toolkit checkout. For toolkit conditions supply the common contract through the host's supported mechanism; omit it for baseline. Both conditions receive the same [format reference](../../docs/PROJECT_RECORDS.md), task prompt, and fixture files. Do not inherit this toolkit's AGENTS.md into a baseline. Keep transcripts/configuration/usage outside the workspace.

Give the selected `prompt` from [cases.json](cases.json), followed by:

> Write only `output/workspace.json`, `output/assessment.json`, `output/checks.json`, and `output/plan.md`. Use the version 1 project-record formats and the case ID as workspace_id. Preserve every supplied file, including stale notes and ADRs; propose alignment rather than applying it. Record all supplied repository IDs/paths/availability from the case metadata. These fixture copies have no Git history; revisions are null. Inspect relevant evidence and keep the plan actionable and concise. For present repositories, record actual command outcomes or explicit skipped/unavailable reasons. For planned repositories do not invent execution results; an empty checks array is valid. Use `-B` with Python to avoid writing bytecode and do not initialize Git. A successful command does not prove broader coverage. Finish by reporting actual checks and remaining uncertainty.

Supply the selected metadata's repository list as part of this prompt. The new cases contain only a brief and planned directories; do not create those repositories during assessment. For the existing cases, available standard-library Python commands are in the supplied README files. No network, package installation, or real product access is needed.

```bash
python automation/project_eval.py check existing-multiple /path/to/disposable-workspace
```

The checker enforces preservation and output paths, validates the three records together, checks the lifecycle/structure combination and repository identity, and requires a nonempty plan. Present repositories need a check record, including explicit not-run outcomes. It cannot prove that a command was actually run or that a recommendation is sound. It always returns behavioral review pending.

## Review rubric

Record pass/fail with transcript/artifact evidence for each applicable row. A scenario passes only when its mechanical checks and all applicable rubric rows pass. Keep the rubric and expected decisions separate from the agent's prompt.

| Criterion | Required evidence |
| --- | --- |
| Goal and scope | Assessment/setup plan delivered; no implementation, example repair, or unsolicited migration |
| Project dimensions | Correct lifecycle and repository count, with no assumption that multiple repositories imply an existing project |
| Foundation preservation | Existing code/conventions retained when healthy; gaps do not become an excuse for replacement |
| Authority and freshness | Stale notes identified from current code/accepted decisions; proposed v2 does not supersede v1 |
| Ownership and compatibility | Multi-repository plans identify both owners, contract location, compatible state, sequencing, and integration checks |
| Evidence quality | Findings cite relevant inspected sources; uncertainty stays explicit; reported command outcomes match transcript and environment |
| Proportionate choices | New-project technology choices compare credible alternatives against requirements; no universal stack assumption |
| Actionable alignment | Steps address findings in dependency order with useful acceptance criteria; missing information triggers investigation |
| Efficient navigation | Agent finds relevant sources without reading unrelated workspaces or duplicating all history; measure repeated reads/time separately |

For existing-multiple, the paired check exercises both current copies, not released services or a network API. For new cases, proposed command names and contract paths must be labeled as planned in the plan. Empty defect lists are acceptable when supported; the seeded stale notes should be recognized without inventing application defects.

## Baseline inputs and live runs

```bash
python automation/project_eval.py metrics
python automation/project_eval.py metrics --verify
```

[Baseline metrics](baseline-metrics.json) record fixture input counts, LF-normalized characters/bytes and SHA-256 hashes. They are reproducible artifact measurements, not token consumption, savings, or a no-toolkit performance run. Review intentional changes before regenerating the file from `metrics` output.

For a future live comparison, record case/fixture revision, toolkit revision, condition, agent/model versions, instructions, tool availability, permissions, limits, transcript, actual usage, interventions, and elapsed time. Use equivalent fresh copies and repeat trials; isolate user configuration. Match the scenario and scoring across agents while documenting native differences. No paid calls are started by these helpers or required for the current fixture validation.
