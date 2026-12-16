---
name: test-design
description: Design or add unit, integration, contract or regression tests for known behavior. Skip routine test runs, security scans and general reviews.
---

# Test design
1. Read established test framework, fixtures, CI commands and nearby tests.
2. Turn material risks, requirements, boundaries and regressions into observable behavior checks.
3. Prefer a relevant failing test for reproducible bugs and nontrivial logic when practical. Establish missing behavior, not broken setup. Visual/configuration/prose edits need appropriate verification, not automatic test-first exercises.
4. Exercise failures safely. After callers finish, compare persisted state and reported results. Check downstream effects and recovery where relevant. Catch later success signals that hide errors. Use realistic shapes, IDs, units and missing data. Exercise recommendations or configuration through the consumer with mixed eligibility, larger inputs and shortages.
5. For durable asynchronous effects, select relevant duplicate, uncertain-response, cancellation, restart and ownership-expiry cases, including expiry during waits. Assert the committing boundary, recovery and downstream effect, not just dispatch or completion.
6. Preserve architecture; use deterministic clocks/fixtures. Check conversions and information cutoffs where relevant. Cover success and denial proportionately; no universal coverage target or required full-system harness.
7. Separate component, integration and runtime evidence, including setup failures, skips and unverified paths. Repeat or broaden checks only for new changes or unresolved concerns.
8. Wait for the intended UI state and inspect the requested size. Assess typography/hierarchy and repeated task completion: scrolling, repeated setup, proximity of evidence to decisions, and controls shown before prerequisites exist. Passing clicks alone do not establish usability; keep checks proportional to the changed flow.
