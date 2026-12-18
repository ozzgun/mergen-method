# Agent discovery and compatibility

Reviewed 2026-11-15. Windows Codex and Copilot follow-up 2026-12-19. [Contract v1](../docs/ADAPTER_CONTRACT.md) defines the machine-readable manifests and evidence levels. These are candidate integrations for a generic standard, not a complete support matrix. Observed versions are not minimum versions or qualified ranges.

| Adapter | Native Windows observation | User instructions | Installation route |
| --- | --- | --- | --- |
| [Claude](claude.json) | 2.1.234; all 12 linked skills listed; body loading unverified | Config root `CLAUDE.md` | Per-skill links; body loading remains unqualified |
| [Codex](codex.json) | 0.177.4, project and normal global discovery verified on one profile | Config root `AGENTS.md` | Shared `~/.agents/skills`. [Windows test limits](#windows-codex-discovery) |
| [Copilot](copilot.json) | 1.0.121, normal global catalog and automatic planning selection verified | Config root `copilot-instructions.md` | Native shared `~/.agents/skills`; all 12 listed |

These observations describe specific host versions during adapter development. A later [Codex CLI 0.177.4 project check](../evals/holiday-checklist.md) verified access to the installed contract and skill files in a restricted Windows session. That observation is specific to the tested revision and scope. See [installation](../docs/INSTALLATION.md) for paths and the [qualification protocol](../docs/ADAPTER_CONTRACT.md#native-qualification-protocol) for independent checks.

## Claude

Personal/project skill directories and per-skill symlinks are documented; explicit invocation uses `/skill-name`. Direct shared-root discovery is unestablished. [Official skill documentation](https://code.claude.com/docs/en/skills).

Instructions use `CLAUDE.md` or `.claude/CLAUDE.md`; native imports differ from ordinary links. The installed release predates direct `AGENTS.md` support introduced in 2.1.277. Newer releases still depend on settings and other instruction files. Retain a native wrapper/import path for older versions. Use `/memory` for instruction inspection in a future isolated session. [Official instruction documentation](https://code.claude.com/docs/en/memory).

`CLAUDE_CONFIG_DIR` changes the native configuration root; redirected skill/instruction loading still needs qualification. [Official configuration documentation](https://code.claude.com/docs/en/settings).

## Codex

User skills use the shared home path; repository skills use `.agents/skills` along the working-directory-to-root path. Symlink support is documented. Use `/skills` and `$skill-name`; duplicate names must be investigated. [Official skill documentation](https://learn.chatgpt.com/docs/build-skills).

`CODEX_HOME` relocates global instructions, not the shared home skill root. `AGENTS.override.md` can shadow `AGENTS.md`; project discovery combines root-to-working-directory files within a configurable byte limit. Restart when validating instruction changes. Native import support is unestablished, so the adapter generates content. [Official instruction documentation](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

### Windows Codex discovery

On 19 December we upgraded an existing Windows account from 1.0.1 to 1.0.2 with the standard global installer. Python's home matched the Windows user profile. The installer preserved unrelated skills and personal instructions. With no project guidance, both Codex CLI 0.177.4 executables (desktop bundle and npm) listed all 12 Mergen skills under the user profile. Restricted reads matched the release hashes for the contract and all 12 skills. No extra links were needed.

With the same version installed in both scopes, Codex listed 24 entries for 12 names. One ordinary planning request opened the project copy. Prefer one scope unless the project needs its own version. Verify the selected path when scopes overlap.

In an offline 1.0.2 control, redirecting `HOME`, `USERPROFILE` and `CODEX_HOME` changed Python's home while the Windows profile stayed the same. Personal skills were excluded. The installer and doctor found all 12 skills. The native prompt contained the temporary contract and zero Mergen skills. A project install with the same CLI exposed all 12. After removal it exposed none.

The earlier [isolated global benchmark](../evals/mergen-1.0.2.md) used temporary links. The [Windows follow-up](../evals/mergen-1.0.2.md#windows-planning-follow-up) verified normal discovery on an upgraded profile. A first install on a brand-new Windows account remains a separate case. Follow the [installation checks](../docs/INSTALLATION.md#using-the-installation).

## Copilot

The documented project roots include `.github/skills`, `.claude/skills`, and `.agents/skills`; personal roots include `.copilot/skills` and `.agents/skills`. On the upgraded account, `copilot skill list --json` listed 12 Mergen skills from the shared user root. With both scopes installed it listed 12 project entries. Copilot Auto selected Luna and invoked the planning skill on an ordinary household inventory request. Use `/skill-name`; `/skills` provides session inspection. Symlink loading remains unverified. [Official skill documentation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills).

`COPILOT_HOME` relocates user instructions. Repository and agent instruction files can be combined without a general precedence order; `/instructions` inspects session sources. Modular and additional directories are outside this curated manifest. Do not assume changing the configuration home isolates every skill root. [Official instruction documentation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions).

## Limits

Recheck native loading when host versions, settings or discovery paths change. The Codex Windows inventory did not isolate the host user skill directory through environment variables alone. Use separate OS accounts or disposable machines for strict isolation. Authentication, instruction limits and plug-ins can affect the result.

The manifest validator does not execute the commands stored in metadata.
