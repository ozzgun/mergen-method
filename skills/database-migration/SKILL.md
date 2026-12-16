---
name: database-migration
description: Plan or implement relational or document database schema/data migration with compatibility, rollout and rollback. Not for ordinary query tuning.
---

# Database migration
1. Identify current schema, clients, deploy sequence, data volume and compatibility window.
2. Design expand/migrate/contract steps or explain why an atomic migration is safe.
3. Analyze locks, indexes, defaults, nullability, access control and data-loss risks.
4. Provide backup, rollback or forward-recovery plan; avoid destructive production commands without approval.
5. Test against representative data and report verification. Link ADR for durable schema/contract decisions.
