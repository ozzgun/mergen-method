---
name: mergen-change-planning
description: Plan new projects, apps, tools, delivery goals, stack choices and consequential changes. Skip routine edits.
---

# Change planning
1. Check scope, decisions and where to stop. Scale the plan to risk, complexity and uncertainty. Plan small, clear tasks internally. Otherwise map requirements to increments and open issues.
2. Before choosing a stack, confirm users, client platforms, offline needs and hosting. Compare viable options and recommend one. For open UI choices, show contrasting samples per the contract. Group material questions. Honor delegation and label assumptions.
3. For AI and services, separate required from optional and runtime from development. Settle local, CLI or API use, provider, model, data sent, rights, credential owner, secure setup, quotas, cost and outage behavior. Never request secrets. Show what works without access.
4. For long goals, map each gate to evidence, owner and earliest feasible condition. Check prerequisites, warm-up, observation time and overlap. Separate software, operations and outcomes. If only external gates remain, give exact resume conditions without polling.
5. For each material risk, define a trigger, expected outcome and safe check. Consider saved state, recovery, when retries consume a one-use grant and missing prerequisites for callers.
6. Bound the next increment. Set observable checks. Include security, migration, rollback and ADRs as needed. For service or data changes, use mergen-documentation-management for privacy and terms drafts. Identify policy owners. Keep steps and one checkpoint together.
7. Apply the contract's progress checks. Flag conflicts early. Replan around proven gaps. Review and integrate within authority before dependent work. Isolate independent work if Git is blocked.
