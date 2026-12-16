# Mergen Method

**Switch agents. Keep your engineering standards.**

Mergen gives coding agents a shared working agreement and 12 focused skills. Use it to start a project, join an existing codebase or coordinate work across repositories. Claude Code, Codex CLI and GitHub Copilot CLI have installation adapters. The method lives in plain Markdown and works independently of any one agent.

[Read the Mergen Method](docs/METHOD.md) · [Compare BMAD, Mergen and GSD](docs/METHOD.md#how-mergen-compares-with-bmad-and-gsd)

## What changes in practice

> Checkout sometimes creates two orders when a customer retries. Find out why and propose a fix. Wait before editing.

The agent should follow the retry through the application and database, explain how to reproduce the duplicate, and propose a test that checks the final order count. It should stop at the requested review point.

```mermaid
flowchart LR
    A[Your request] --> B[Project rules and shared contract]
    B --> C[Relevant skills]
    C --> D[Work within scope]
    D --> E[Verify and report]
```

You can ask in ordinary language. The host chooses which skills to load. Mergen has no background service.

## Choose your agent

| Agent | Install option | Discovery and verification |
|---|---|---|
| Codex CLI | `--targets codex` (default) | Uses `.agents/skills`. Windows project file reads verified in a restricted Codex session. |
| Claude Code | `--targets claude` | Links under `.claude/skills`. Use `--copy-skills` if links are unavailable. Earlier testing verified listing only. |
| GitHub Copilot CLI | `--targets copilot` | Uses `.agents/skills`. Earlier Windows testing loaded the contract and one skill. |

See [tested versions and limits](adapters/README.md). These observations predate this release. Confirm the loaded paths in a fresh session. Other agents can use the [contract](instructions/WORKING_CONTRACT.md) and [skills](skills/) directly.

## Try it in one project

Use Python 3.9 or newer. Run these commands from the repository root or an extracted release. Replace the example path with an existing project folder. Use `py -3` on Windows if needed.

```sh
python install.py --project ../my-project --dry-run
python install.py --project ../my-project
python install.py --project ../my-project --doctor
```

Add your chosen option to both the preview and install commands. Use `--targets all` for all three agents. Open a **fresh agent session** in the target project.

> Read the project guidance. Assess the existing code and tests for this change. Explain any decisions I need to make, recommend a first increment and wait before implementing.

For a new project, try this instead.

> Help me plan a tool for [users] to [goal]. Clarify the platforms, important constraints and external dependencies. Recommend a small first milestone and show me the tradeoffs before choosing a stack.

See [troubleshooting](docs/INSTALLATION.md#troubleshooting) and [updates, removal and recovery](docs/INSTALLATION.md#updates-removal-and-interruptions).

## Or install for your user

To share one installation across projects, choose your agents explicitly. This example selects Codex and Copilot.

```sh
python install.py --global --targets codex copilot --dry-run
python install.py --global --targets codex copilot
python install.py --global --doctor
```

Running `python install.py` by itself shows help. Neither mode installs dependencies, starts an agent, changes system settings or sends project data. A same-name unmanaged skill or an edited managed resource blocks replacement. Other skills stay in place.

| What gets installed | Project | User |
|---|---|---|
| Contract, five helpers, templates, ownership and recovery | `.agents/mergen/` | `~/.agents/mergen/` |
| Discoverable skills | `.agents/skills/` | `~/.agents/skills/` |
| Agent instructions | Project entry files | Selected agent configuration files |

Host-specific locations let each agent discover the shared skills. The installer preserves personal instructions outside its marked block. Use a single scope where practical. For a shared snapshot, review the project files before committing. Keep `.agents/mergen/.install/` private. Use `--copy-skills` if your team cannot rely on Git symlinks.

## What the skills cover

| When you need to… | Skills |
|---|---|
| Plan a change or capture a consequential decision | [Change planning](skills/change-planning/SKILL.md) · [ADR writing](skills/adr-writing/SKILL.md) |
| Investigate a bug and prevent regressions | [Debugging](skills/systematic-debugging/SKILL.md) · [Test design](skills/test-design/SKILL.md) |
| Check an implementation or upgrade | [Code review](skills/code-review/SKILL.md) · [Framework practices](skills/framework-best-practices/SKILL.md) · [Database migration](skills/database-migration/SKILL.md) |
| Protect data and assess dependencies | [Secure coding](skills/secure-coding/SKILL.md) · [Security review](skills/security-review/SKILL.md) · [Dependency security](skills/dependency-security/SKILL.md) |
| Keep decisions and progress easy to find | [Documentation](skills/documentation-management/SKILL.md) · [Knowledge capture](skills/knowledge-capture/SKILL.md) |

The [working contract](instructions/WORKING_CONTRACT.md) ties these together. It favors small verified changes, one current plan, explicit tradeoffs and human review of consequential decisions. Templates are optional. Routine tasks can stay in the conversation.

## Verify and contribute

`--doctor` checks the installed catalog and files. Your host controls permissions, instruction loading and skill selection.

[Adapter notes](adapters/README.md) · [Automation](automation/README.md) · [Evaluation cases](evals/README.md) · [Three-stage benchmark](evals/household-inventory.md) · [Holiday checklist benchmark](evals/holiday-checklist.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

Mergen Method is distributed under the [Apache License 2.0](LICENSE).
