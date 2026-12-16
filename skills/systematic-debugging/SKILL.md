---
name: systematic-debugging
description: Diagnose a failing test, crash, regression or incorrect runtime behavior using reproducible evidence and root-cause analysis. Not for initial feature design.
---

# Systematic debugging
1. Reproduce and capture the expected vs observed behavior, exact command, environment and scope.
2. Inspect the relevant path and recent changes; form a falsifiable hypothesis before editing.
3. Use the smallest diagnostic step to prove or disprove it; track findings, not guesses. Separate product defects from fixture, dependency and launch-environment failures. A successful retry alone does not prove the cause. For background work, inspect the existing process/job before relaunching; an observer timeout does not establish worker termination.
4. When practical, turn the reproduction into a failing regression test before the fix. Confirm it fails for the suspected cause, then fix that cause and its affected callers. If a test is impractical, retain the reproduction evidence and its limits.
5. Re-run the repro and nearby tests. Report checked results and what remains unverified.
Do not introduce architecture rewrites as a shortcut.
