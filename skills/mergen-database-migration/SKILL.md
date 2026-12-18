---
name: mergen-database-migration
description: Plan or implement schema and data migrations for relational or document stores. Cover compatibility, rollout and rollback. Skip routine query tuning.
---

# Database migration
1. Check the schema, clients, deployment order, data volume and compatibility window.
2. Plan expansion, migration and cleanup. For an atomic change, explain why it is safe.
3. Check locks, indexes, defaults, nulls, access and data-loss risks.
4. Plan backup and rollback or forward recovery. Get approval before destructive production commands.
5. Test representative data. Report results. Link the ADR for durable schema or contract choices.
