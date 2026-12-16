---
name: change-planning
description: Turn a product brief or autonomous delivery goal into a feasible plan. Choose a stack or plan a nontrivial feature, behavior change or refactor before coding. Skip tiny fixes.
---

# Change planning
1. Reconcile the goal, stop boundary, code and accepted decisions. Map requirements to increments, proposed deferrals or open issues. Preserve the role of reference projects.
2. Before stack selection, confirm users, client platforms, offline needs and hosting. Compare viable options and recommend one. For open UI direction show contrasting samples per the common contract. Group only material questions. Honor delegation and label assumptions.
3. For external services or AI, distinguish required from optional and app runtime from development tools. Resolve local, CLI or API execution, provider/model, data sent, rights, credential owner and secure setup, quotas, spend and outage behavior. Never request secret values. Show what works without access.
4. Map long-goal gates to evidence, owner and earliest feasible condition. Check prerequisites, warm-up, observation time and overlap. Separate software, operations and outcomes. Flag conflicts early. When only external gates remain, give exact resume conditions without polling.
5. Trace success and failure/recovery through triggers, effects and stored state. Clarify what consumes "once" on retry. Test recommendations/configurations through their consumer with missing prerequisites too.
6. Pick a bounded end-to-end increment with observable checks. Include relevant security, migration, rollback and ADR work. For data or service changes, use documentation-management for privacy/terms drafts and identify policy owners. Keep steps and one current checkpoint together when needed.
7. Apply the common contract's long-goal progress check. Replan around demonstrated gaps. Review and integrate within authority before dependent work. Isolate independent work if Git is blocked.
