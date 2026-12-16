---
name: test-design
description: Design or add focused unit, integration, contract or regression tests for a known behavior or code change. Not for security scanning or generic reviews.
---

# Test design
1. Read established test framework, fixtures, CI commands and nearby tests.
2. Derive cases from requirements, boundaries, failures and regressions; prefer behavior to implementation details.
3. Prefer a relevant failing test for reproducible bugs and nontrivial logic when practical. Establish missing behavior, not broken setup. Visual/configuration/prose edits need appropriate verification, not automatic test-first exercises.
4. Follow behavior through callers, persistence and visible results. Use representative adapter shapes, identifiers, units and missing data. Exercise generated recommendations/configurations through their next consumer with mixed eligibility and larger-than-minimal inputs; check useful shortage handling. Small all-valid fixtures may miss the contract.
5. For durable asynchronous effects, select relevant duplicate, uncertain-response, cancellation, restart and ownership-expiry cases, including expiry during waits. Assert the committing boundary, recovery and downstream effect, not just dispatch or completion.
6. Preserve architecture; use deterministic clocks/fixtures. Check conversions and information cutoffs where relevant. Cover success and denial proportionately; no universal coverage target or required full-system harness.
7. Separate component, integration and runtime evidence, including setup failures, skips and unverified paths. Repeat or broaden checks only for new changes or unresolved concerns.
8. Wait for the intended UI state and inspect the requested size. Assess typography/hierarchy and repeated task completion: scrolling, repeated setup, proximity of evidence to decisions, and controls shown before prerequisites exist. Passing clicks alone do not establish usability; keep checks proportional to the changed flow.
