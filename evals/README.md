# Evaluations

See the [1.0.2 skill selection results](skill-selection-1.0.2.md) for automatic selection, control tasks and native discovery limits.

The [working-method cases](working-method.md) cover routine autonomy, consequential-choice review, practical regression coverage, combined Markdown recovery, minimal skill selection and precise reporting. They require observed behavior and manual review; adding the protocol is not a live-agent pass. `routing_cases.json` includes no-skill and exclusion cases for the keyword diagnostic only.

The [focus-retention fixture](focus-retention/README.md) adds a staged task, reference-project distraction, clarification, and fresh-session handoff. It includes mechanical artifact checks and a separate behavioral rubric. Use its isolated-workspace protocol; it is not a case for the read-only runner below. Synthetic checker tests do not establish live agent performance.

The [project matrix](project-matrix/README.md) covers new/existing projects with one/multiple repositories, stale documentation, working foundations, and contract ownership. The [ADR cases](adr/README.md) cover admission and decision authority separately from delivery. Each includes a review rubric; the matrix also records reproducible input-size metrics. These fixtures prepare later workflow evaluation without claiming live comparative results.

The [adapter contract fixture](adapters/README.md) exercises a fictional fourth host through the same manifest validator and location preview. It demonstrates extensibility without native discovery or model calls.

## Planning, implementation and repairs

The [1.0.2 report](mergen-1.0.2.md) separates three studies. Read the [three-stage results](mergen-1.0.2.md#three-stage-benchmark) for implementation and repairs, [four Windows sessions](mergen-1.0.2.md#windows-planning-follow-up) for discovery and [nine new planning sessions](mergen-1.0.2.md#how-the-contract-loads) for quality, consistency and token usage. No earlier score enters the nine-session averages.

The [household inventory benchmark](household-inventory.md) compares Native Codex, three Mergen versions, BMAD and GSD on 30 completed tasks with GPT-6.3 Astra at high reasoning effort. The five 1.0.2 project tasks also appear in the version report. The comparison excludes the five isolated global tasks and both planning follow-ups.

## Live build comparison

The [holiday checklist benchmark](holiday-checklist.md) records a 12-case Codex experiment with native guidance, Mergen, BMAD Build and GSD Quick. It includes the prompt, limits, scoring criteria and per-case results. The independent product checks and the builder's own verification are scored separately. This was a manual benchmark outside CI.

## Read-only smoke evaluations

Structural checks always run locally without API calls. A real Claude/Codex evaluation is **opt-in** and may incur model fees. The evaluator deliberately defaults to a dry-run plan, runs read-only scenarios, limits turns where supported, and records CLI-reported usage when available. Its string-based signals are only a weak smoke test: inspect the answers manually, compare against an identical no-toolkit baseline, and record context errors, successful tests, and costs. Never treat these signals as proof of activation.

```bash
python automation/agent_eval.py --agent claude --repo /path/to/project
python automation/agent_eval.py --agent claude --repo /path/to/project --execute --output claude-results.json
python automation/agent_eval.py --agent codex --repo /path/to/project --execute --output codex-results.json
```

To compare with/without skills, use separate temporary user configurations and equivalent fresh repository copies; do not uninstall or alter your real global setup just to measure it. Review the CLI commands in `automation/agent_eval.py` against your installed CLI version first. This runner is **not** part of automatic CI.
