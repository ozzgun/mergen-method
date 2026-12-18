# Mergen Method

**Switch agents. Keep your engineering standards.**

Mergen gives coding agents a shared working agreement and 12 focused skills. Use it to start a project, join an existing codebase or coordinate work across repositories. Claude Code, Codex CLI and GitHub Copilot CLI have installation adapters. The method lives in plain Markdown and works independently of any one agent.

**MERGEN** brings six engineering habits together. **Map** the outcome, **Examine** the project, **Resolve** key decisions, **Grow** in working increments, **Evaluate** the result and **Note** what matters next.

[See the six principles in practice](docs/METHOD.md#the-mergen-principles) · [Benchmark results](#benchmark-results) · [Compare BMAD, Mergen and GSD](docs/METHOD.md#how-mergen-compares-with-bmad-and-gsd)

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

You can ask in ordinary language. The host chooses which skills to load. Mergen has no background service. See the [automatic selection checks](evals/skill-selection-1.0.2.md).

**Upgrading from 1.0.0 or 1.0.1?** All 12 skill names now start with `mergen-`. [Preview the migration](docs/INSTALLATION.md#upgrading-from-100-or-101) before installing.

## Choose your agent

| Agent | Install option | Discovery and verification |
|---|---|---|
| Codex CLI | `--targets codex` (default) | Uses `.agents/skills`. Windows project and global reads verified on one account. See [global discovery checks](adapters/README.md#windows-codex-discovery). |
| Claude Code | `--targets claude` | Links under `.claude/skills`. Use `--copy-skills` if links are unavailable. Earlier testing verified listing only. |
| GitHub Copilot CLI | `--targets copilot` | Uses `.agents/skills`. Windows global discovery and automatic planning selection verified with Auto. |

See [tested versions and limits](adapters/README.md). Confirm the loaded paths in a fresh session. Other agents can use the [contract](instructions/WORKING_CONTRACT.md) and [skills](skills/) directly.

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
| Plan a change or capture a consequential decision | [Change planning](skills/mergen-change-planning/SKILL.md) · [ADR writing](skills/mergen-adr-writing/SKILL.md) |
| Investigate a bug and prevent regressions | [Debugging](skills/mergen-systematic-debugging/SKILL.md) · [Test design](skills/mergen-test-design/SKILL.md) |
| Check an implementation or upgrade | [Code review](skills/mergen-code-review/SKILL.md) · [Framework practices](skills/mergen-framework-best-practices/SKILL.md) · [Database migration](skills/mergen-database-migration/SKILL.md) |
| Protect data and assess dependencies | [Secure coding](skills/mergen-secure-coding/SKILL.md) · [Security review](skills/mergen-security-review/SKILL.md) · [Dependency security](skills/mergen-dependency-security/SKILL.md) |
| Keep decisions and progress easy to find | [Documentation](skills/mergen-documentation-management/SKILL.md) · [Knowledge capture](skills/mergen-knowledge-capture/SKILL.md) |

The [working contract](instructions/WORKING_CONTRACT.md) ties these together. It favors small verified changes, one current plan, explicit tradeoffs and human review of consequential decisions. Templates are optional. Routine tasks can stay in the conversation.

## Benchmark results

[Detailed benchmarks for Mergen 1.0.2](evals/mergen-1.0.2.md) · [Full comparison and usage](evals/household-inventory.md) · [Windows discovery checks](evals/mergen-1.0.2.md#windows-planning-follow-up)

We tested a household inventory service with GPT-6.3 Astra at high reasoning effort. Each row covers one plan, one lending feature and three independent repairs.

| Configuration | Plan /20 | Explicit scenarios /8 | Lending /100 | Repairs /300 | Faults caught /12 |
|---|---:|---:|---:|---:|---:|
| Native Codex | 13.00 | 3 | 100 | 295 | 11 |
| Mergen 1.0.1 | 16.25 | 6 | 100 | 295 | 11 |
| **Mergen 1.0.2 project** | **16.25** | **7** | **100** | **300** | **12** |
| BMAD Build | 15.25 | 4 | 100 | 295 | 11 |
| GSD | 12.00 | 4 | 100 | 300 | 12 |

Tests from Mergen 1.0.2 and GSD caught a fault that moved two chargers with the same name instead of one. In separate checks, the 1.0.2 project repairs handled only **1 of 5** silently skipped database writes safely, down from **3 of 5** in 1.0.1. We scored one completed run per task and configuration. For 1.0.1 lending we scored the [completed rerun](evals/household-inventory.md#stage-2-service-change).

**Does installation affect planning?** In [nine separate planning runs](evals/mergen-1.0.2.md#how-the-contract-loads), standard project installs averaged **18.50/20**, global installs **17.50/20** and a trial with the contract embedded in project instructions **17.08/20**. All nine agents opened the planning skill. Global used the fewest total tokens. With three runs per setup, we kept both installation modes unchanged.

## Verify and contribute

`--doctor` checks the installed catalog and files. Your host controls permissions, instruction loading and skill selection.

[Adapter notes](adapters/README.md) · [Automation](automation/README.md) · [Evaluation cases](evals/README.md) · [Holiday checklist benchmark](evals/holiday-checklist.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

Mergen Method is distributed under the [Apache License 2.0](LICENSE).
