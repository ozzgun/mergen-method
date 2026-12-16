# Changelog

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
