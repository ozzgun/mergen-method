---
name: code-review
description: Review completed changes, diffs or pull requests for correctness, regressions, security, architecture and missing tests. Report evidence. Skip general rewrites.
---

# Code review
1. Inspect task intent, changed diff, affected call sites, relevant tests and accepted decisions. Trace new behavior to its persistence and downstream readers: a new result type must not silently inherit an unrelated label or policy.
2. Prioritize correctness, authorization, data loss, compatibility, performance, then maintainability. For changed UI flows, review repeated-task effort and premature controls, not only successful clicks.
3. Report actionable findings with file/line, severity, impact, evidence and fix direction.
4. Match each material risk to evidence or an explicit gap. Flag contradictions between reported success, stored state and downstream behavior. Check relevant recovery paths. Separate known defects from missing evidence. Distinguish implementation, target verification and operational readiness. Check representative performance and reproducible provenance when relevant.
5. If no findings, say so and identify important checks not run. There is no issue quota; do not invent defects or demand unrelated refactors.
6. At integration, check commits, staged and unstaged diffs and untracked paths against the increment. Flag missing migrations, assets or tests, mixed milestones and stale completion claims. Keep evidence and limits. Follow project conventions. Review grants no push, merge or history rewrite authority.
7. For data/service changes, compare code/configuration with privacy/terms claims using documentation-management. Record none, drafts updated or pending review; flag contradictions and unsettled policy before release. Draft updates are not legal/publication approval. Skip unrelated work.
Do not edit code unless explicitly requested.
