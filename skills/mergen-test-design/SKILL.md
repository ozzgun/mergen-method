---
name: mergen-test-design
description: Design or add unit, integration, contract or regression tests for known behavior. Skip routine runs, security scans and general reviews.
---

# Test design
1. Check the test framework, fixtures, CI commands and nearby tests.
2. Map material risks, requirements, boundaries and regressions to observable checks.
3. For reproducible bugs and nontrivial logic, prefer a failing test when practical. Confirm missing behavior and rule out setup failures. Match checks to visual, config and prose changes. These need no automatic test-first step.
4. Exercise failures safely. After callers finish, compare saved state with reported results. Check downstream effects and recovery as needed. Catch later success messages that mask errors. Use realistic shapes, IDs, units and missing data. Test recommendations and config through their consumer with mixed eligibility, large inputs and shortages.
5. For durable asynchronous effects, cover relevant duplicates, uncertain responses, cancellation, restart and ownership expiry during work or waits. Check the commit, recovery and downstream effect beyond dispatch or completion.
6. Preserve architecture. Use deterministic clocks and fixtures. Check conversions and time cutoffs where relevant. Cover success and denial in proportion to risk. Avoid universal coverage targets or mandatory full-system tests.
7. Separate component, integration and runtime evidence. Report setup failures, skips and gaps. Repeat or expand checks only for changes or unresolved concerns.
8. Wait for the intended UI state at the requested size. Check typography, hierarchy and repeated tasks. Look for scrolling, repeated setup, evidence far from decisions and premature controls. Clicks alone cannot prove usability. Match checks to the changed flow.
