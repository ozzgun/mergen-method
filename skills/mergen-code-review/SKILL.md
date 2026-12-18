---
name: mergen-code-review
description: Review completed changes, diffs or pull requests for defects, regressions, security, architecture and missing tests. Report evidence. Skip general rewrites.
---

# Code review
1. Check intent, diff, callers, tests and accepted decisions. Trace writes and downstream reads. Check for new results that inherit the wrong label or policy.
2. Prioritize correctness, authorization, data loss, compatibility, performance, then maintainability. Check repeated UI tasks and controls shown too early.
3. Give the file, line, severity, impact, evidence and fix direction for each actionable finding.
4. Link each material risk to evidence or a gap. Compare reported success with stored state and downstream effects. Verify recovery where relevant. Separate defects from missing evidence, implementation from target checks and operational readiness. Check realistic performance and reproducible provenance when relevant.
5. If you find no issues, report this and name important unrun checks. Never invent issues or require unrelated refactors.
6. At integration, compare commits, staged and unstaged changes and untracked files with scope. Flag missing migrations, assets or tests, mixed milestones and stale claims. Preserve evidence and limits. Follow project conventions. Review grants no push, merge or history rewrite authority.
7. For data or service changes, use mergen-documentation-management to compare code and config with privacy and terms. Record no impact, draft updates or pending review. Flag conflicts and open policy before release. Drafts grant no legal or publication approval.
Edit code only on explicit request.
