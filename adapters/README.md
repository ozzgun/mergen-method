# Agent discovery and compatibility

Reviewed 2026-11-15. [Contract v1](../docs/ADAPTER_CONTRACT.md) defines the machine-readable manifests and evidence levels. These are candidate integrations for a generic standard, not a complete support matrix. Observed versions are not minimum versions or qualified ranges.

| Adapter | Native Windows observation | User instructions | Installation route |
| --- | --- | --- | --- |
| [Claude](claude.json) | 2.1.234; all 12 linked skills listed; body loading unverified | Config root `CLAUDE.md` | Per-skill links; body loading remains unqualified |
| [Codex](codex.json) | 0.167.1; environment-home isolation failed native listing | Config root `AGENTS.md` | Shared-root path documented; isolated Windows loading unqualified |
| [Copilot](copilot.json) | 1.0.77; policy and one skill body loaded in a fresh isolated session | Config root `copilot-instructions.md` | Native shared `~/.agents/skills`; all 12 listed |

These observations describe specific host versions during adapter development. A later [Codex CLI 0.177.4 project check](../evals/holiday-checklist.md) verified access to the installed contract and skill files in a restricted Windows session. That observation is specific to the tested revision and scope. See [installation](../docs/INSTALLATION.md) for paths and the [qualification protocol](../docs/ADAPTER_CONTRACT.md#native-qualification-protocol) for independent checks.

## Claude

Personal/project skill directories and per-skill symlinks are documented; explicit invocation uses `/skill-name`. Direct shared-root discovery is unestablished. [Official skill documentation](https://code.claude.com/docs/en/skills).

Instructions use `CLAUDE.md` or `.claude/CLAUDE.md`; native imports differ from ordinary links. The installed release predates direct `AGENTS.md` support introduced in 2.1.277. Newer releases still depend on settings and other instruction files. Retain a native wrapper/import path for older versions. Use `/memory` for instruction inspection in a future isolated session. [Official instruction documentation](https://code.claude.com/docs/en/memory).

`CLAUDE_CONFIG_DIR` changes the native configuration root; redirected skill/instruction loading still needs qualification. [Official configuration documentation](https://code.claude.com/docs/en/settings).

## Codex

User skills use the shared home path; repository skills use `.agents/skills` along the working-directory-to-root path. Symlink support is documented. Use `/skills` and `$skill-name`; duplicate names must be investigated. [Official skill documentation](https://learn.chatgpt.com/docs/build-skills).

`CODEX_HOME` relocates global instructions, not the shared home skill root. `AGENTS.override.md` can shadow `AGENTS.md`; project discovery combines root-to-working-directory files within a configurable byte limit. Restart when validating instruction changes. Native import support is unestablished, so the adapter generates content. [Official instruction documentation](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

## Copilot

The documented project roots include `.github/skills`, `.claude/skills`, and `.agents/skills`; personal roots include `.copilot/skills` and `.agents/skills`. Native `copilot skill list --json` reported an enabled shared-root skill locally. Use `/skill-name`; `/skills` provides session inspection. Symlink loading remains unverified. [Official skill documentation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills).

`COPILOT_HOME` relocates user instructions. Repository and agent instruction files can be combined without a general precedence order; `/instructions` inspects session sources. Modular and additional directories are outside this curated manifest. Do not assume changing the configuration home isolates every skill root. [Official instruction documentation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions).

## Limits

Recheck native loading when host versions, settings or discovery paths change. The Codex Windows inventory did not isolate the host user skill directory through environment variables alone. Use separate OS accounts or disposable machines for strict isolation. Authentication, instruction limits and plug-ins can affect the result.

The manifest validator does not execute the commands stored in metadata.
