---
type: reference
status: implemented
updated: 2026-12-16
---

# Working contract integration

[WORKING_CONTRACT.md](../instructions/WORKING_CONTRACT.md) is the canonical agent-independent policy source for Mergen Method. It contains behavioral guidance, with no vendor syntax, project stack, local paths, or mandatory document layout.

## Inputs and authority

Apply the contract within the host's instruction hierarchy and the user's current authorization. User preferences supply communication style, depth, and operating constraints. Project-owned instructions and records supply architecture, commands, versions, and local conventions. Keep these inputs separate so lessons from one project do not become accidental defaults for every project.

The [repository entry point](../AGENTS.md) refers to the same contract used by both [installation scopes](INSTALLATION.md). Edit the common source to change policy. Host-specific discovery belongs in the adapters.

## Choosing skills

| Boundary | Selection |
| --- | --- |
| Planning / checkpointing | Apply `mergen-change-planning` automatically for new projects and consequential changes. Use `mergen-knowledge-capture` for checkpoints and recovery. Share a task record when needed. |
| Knowledge / documentation / ADR | Decide whether and where a discovery belongs with `mergen-knowledge-capture`; edit a known durable document with `mergen-documentation-management`; use `mergen-adr-writing` only for a qualifying decision. |
| Debugging / testing | Diagnose an unknown cause with `mergen-systematic-debugging`; design coverage for known behavior with `mergen-test-design`. Combine only when both procedures are needed. |
| Secure coding / security review / dependencies | Implement sensitive logic, assess threat/abuse paths, or investigate dependency advisories respectively. Ordinary implementation does not activate all three. |

Scale planning to uncertainty, complexity and risk. A fully specified unit converter can use a brief internal plan and focused checks. If the same tool must send customer data to an unspecified service, resolve that decision first. A label-only change can go straight to a focused edit and check. The [working-method cases](../evals/working-method.md) show how to review these choices. The host controls automatic skill selection.

## Verifying material risks

When a failure could change the outcome, pair its trigger with the expected result and a safe check. Follow the result through the last caller. If a service rejects an update, confirm the saved record remains unchanged, downstream readers see the original value and the user sees the rejection. When retry is supported, restore service and verify that a retry applies the change exactly once.

Before closing the task, reconcile those risks with observed results. If a check fails, fix it and repeat the check within scope. If unresolved, explain the impact and the smallest remaining check. Keep this in the conversation or existing checkpoint. Routine edits need no separate risk record or extra skill loads.

## Task state and migration

Use [combined plan/progress](TASK_STATE.md) in an existing readable record for substantial work. JSON v1 is optional for tooling and fixtures. The [plan and handoff template](../templates/project/docs/knowledge/session-handoff.template.md) includes the short plan and current step. Do not add a separate handoff when a task record already serves this purpose.

The user and agent maintain the task record. There is no automatic checkpoint daemon. The [focus-retention fixture](../evals/focus-retention/README.md) provides a concrete task and review protocol for evaluating this contract.
