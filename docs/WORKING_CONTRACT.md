---
type: reference
status: implemented
updated: 2026-11-15
---

# Working contract integration

[WORKING_CONTRACT.md](../instructions/WORKING_CONTRACT.md) is the canonical agent-independent policy source for Mergen Method. It contains behavioral guidance, with no vendor syntax, project stack, local paths, or mandatory document layout.

## Inputs and authority

Apply the contract within the host's instruction hierarchy and the user's current authorization. User preferences supply communication style, depth, and operating constraints. Project-owned instructions and records supply architecture, commands, versions, and local conventions. Keep these inputs separate so lessons from one project do not become accidental defaults for every project.

The [repository entry point](../AGENTS.md) refers to the same contract used by both [installation scopes](INSTALLATION.md). Edit the common source to change policy. Host-specific discovery belongs in the adapters.

## Choosing skills

| Boundary | Selection |
| --- | --- |
| Planning / checkpointing | Plan a nontrivial change with `change-planning`; save or recover current task state with `knowledge-capture`. Both use the same task record. |
| Knowledge / documentation / ADR | Decide whether and where a discovery belongs with `knowledge-capture`; edit a known durable document with `documentation-management`; use `adr-writing` only for a qualifying decision. |
| Debugging / testing | Diagnose an unknown cause with `systematic-debugging`; design coverage for known behavior with `test-design`. Combine only when both procedures are needed. |
| Secure coding / security review / dependencies | Implement sensitive logic, assess threat/abuse paths, or investigate dependency advisories respectively. Ordinary implementation does not activate all three. |

Use the smallest set of skills that covers the request. The [working-method cases](../evals/working-method.md) show how to review these choices. The host controls automatic skill selection.

## Task state and migration

Use [combined plan/progress](TASK_STATE.md) in an existing readable record for substantial work. JSON v1 is optional for tooling and fixtures. The [plan and handoff template](../templates/project/docs/knowledge/session-handoff.template.md) includes the short plan and current step. Do not add a separate handoff when a task record already serves this purpose.

The user and agent maintain the task record. There is no automatic checkpoint daemon. The [focus-retention fixture](../evals/focus-retention/README.md) provides a concrete task and review protocol for evaluating this contract.
