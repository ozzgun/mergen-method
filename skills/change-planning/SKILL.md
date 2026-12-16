---
name: change-planning
description: Plan new projects, apps and tools, delivery goals, stack choices and consequential changes. Skip routine edits.
---

# Change planning
1. Check scope, stop boundary and decisions. Scale to uncertainty, complexity and risk. For small, clear work, plan internally. Otherwise map requirements to increments and open issues.
2. Before stack selection, confirm users, client platforms, offline needs and hosting. Compare viable options and recommend one. For open UI direction show contrasting samples per the common contract. Group only material questions. Honor delegation and label assumptions.
3. For external services or AI, distinguish required from optional and app runtime from development tools. Resolve local, CLI or API execution, provider/model, data sent, rights, credential owner and secure setup, quotas, spend and outage behavior. Never request secret values. Show what works without access.
4. Map long-goal gates to evidence, owner and earliest feasible condition. Check prerequisites, warm-up, observation time and overlap. Separate software, operations and outcomes. Flag conflicts early. When only external gates remain, give exact resume conditions without polling.
5. For each material risk, define the trigger, expected outcome and safe check. Consider persisted state, recovery, what consumes "once" on retry and consumers with missing prerequisites.
6. Choose a bounded increment with observable checks. Include security, migration, rollback and ADR work as needed. For data or service changes, use documentation-management for privacy/terms drafts and identify policy owners. Keep steps and one current checkpoint together when needed.
7. Apply the common contract's long-goal progress check. Replan around demonstrated gaps. Review and integrate within authority before dependent work. Isolate independent work if Git is blocked.
