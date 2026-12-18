---
name: mergen-systematic-debugging
description: Find why tests fail, apps crash or behavior is wrong. Reproduce and isolate the cause. Skip initial design and routine edits.
---

# Systematic debugging
1. Reproduce the issue. Record expected and actual behavior, command, environment and scope.
2. Check the affected path and recent changes. Form a testable hypothesis before edits.
3. Use the smallest check that can disprove it. Record findings. Separate product defects from fixture, dependency and startup failures. A successful retry cannot prove cause. Inspect background jobs before restart. A monitor timeout does not prove a worker stopped.
4. When practical, write a failing regression test before the fix. Confirm the cause of failure. Fix it and affected callers. If testing is impractical, keep the reproduction evidence and limits.
5. Repeat the reproduction and nearby tests. Report verified results and gaps.
Avoid architectural rewrites as shortcuts.
