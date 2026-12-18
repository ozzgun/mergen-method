# Changelog

## 1.0.2 — 18 December 2026

- Explain the [six MERGEN principles](docs/METHOD.md#the-mergen-principles) through a checkout retry example.
- Prefix all 12 skill names with `mergen-` so hosts can keep their own commands, including `code-review` and `security-review`. Update explicit prompts and scripts to use the [new names](docs/INSTALLATION.md#upgrading-from-100-or-101).
- Upgrade managed 1.0.0 and 1.0.1 installations in place. Check ownership and content before retiring old names. Keep personal skills and instructions.
- Shorten the skill instructions. Keep the common working contract unchanged.
- Update the [three-stage comparison](evals/household-inventory.md) with 1.0.2 scores and coverage. Report [global results and additional failure checks](evals/mergen-1.0.2.md#three-stage-benchmark) separately.
- **19 December documentation update.** Add [Windows discovery evidence](evals/mergen-1.0.2.md#windows-planning-follow-up) and [nine planning runs](evals/mergen-1.0.2.md#how-the-contract-loads) comparing scores and token usage. Installation behavior is unchanged.

## 1.0.1

- Apply planning guidance automatically to new projects and consequential changes. A small, well-defined task can use a brief internal plan. Resolve consequential gaps before implementation.
- Verify material risks through the affected callers, saved state, downstream behavior and recovery where relevant. Report unresolved risks and their impact.
- Fix Windows access to newly installed guidance while preserving protected personal instructions and private installer records. See [installation and recovery](docs/INSTALLATION.md) for existing installations.
- Clarify skill selection and add examples covering proportional planning, routine edits and failure handling.
- Document the [Mergen Method](docs/METHOD.md), the [household inventory benchmark covering planning, implementation and repairs](evals/household-inventory.md) with GPT-6.3 Astra at high reasoning effort, and an [earlier build benchmark](evals/holiday-checklist.md).
- Fix the Python 3.9 CI runner selection and Windows link identity checks.

## 1.0.0

First Mergen Method distribution.

- Shared working contract, 12 portable skills, five helpers and optional templates.
- Explicit project and user installation with a common `.agents/mergen/` resource directory, previews, integrity checks, recovery and managed removal.
- Discovery adapters for Claude Code, Codex CLI and GitHub Copilot CLI.
- Synthetic evaluation scenarios for new and existing projects across one or more repositories.

See [installation and migration](docs/INSTALLATION.md) and [adapter limitations](adapters/README.md).
