# Mergen Method automation

- `shared_install.py` provides global installation, the common resource catalog and transaction handling. Use the public `install.py` entry point.

- `local_install.py`: complete project-local snapshots via `install.py --project`, with owned updates, doctor, recovery and removal; reuses the shared transaction engine and never changes user-home configuration.

- `context_map.py`: bounded, read-only discovery of project entry points.
- `context_recovery.py`: bounded JSON handoff of Git status and document paths, including plans and progress. The two Git status columns retain staging information. Untracked directories are grouped. Check availability and truncation flags before relying on the list. No source content is copied. Keep reports private because filenames can be sensitive.
- `framework_inventory.py`: inspect selected declared framework versions (not resolved dependencies).
- `token_budget.py`: instruction size and coarse 4-char/token estimate (not measured model tokens).
- `skill_provenance.py`: verify packaged skill SHA-256 hashes (integrity, not authenticity).
- `skill_lint.py`, `docs_lint.py`, `skill_route.py`: structural checks and diagnostic routing.
- `security_scan.py`: optional local scanners, explicit skipped/error states.
- `skill_safety.py`: optional NVIDIA SkillSpector wrapper; no auto-download.
- `qualify_loading.py`: native discovery probe. Defaults to a preview. Read [security guidance](../SECURITY.md) before any live check.
- `agent_eval.py`: opt-in paid CLI calls; read-only evaluations, never run in CI by default.
- `task_state.py`: bounded, read-only validation of [task-state v1](../docs/TASK_STATE.md); does not verify evidence truth.
- `focus_eval.py`: prepare a new disposable [focus fixture](../evals/focus-retention/README.md) or check final artifacts; never runs an agent and always leaves behavioral review pending.
- `project_records.py`: validate [workspace, assessment, and check evidence](../docs/PROJECT_RECORDS.md), including supplied cross-references; never executes recorded commands.
- `project_eval.py`: prepare/check the [four project combinations](../evals/project-matrix/README.md), check [ADR classifications](../evals/adr/README.md), and verify static input metrics. Behavioral review remains separate; no model calls.
- `adapters.py`: validate the [adapter contract](../docs/ADAPTER_CONTRACT.md) and preview declared locations with explicit roots; no filesystem scan, native process, configuration change, or installation.

None of these scripts silently install third-party dependencies or make model calls.
