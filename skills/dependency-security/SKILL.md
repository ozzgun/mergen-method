---
name: dependency-security
description: Audit vulnerable, outdated, unsupported or untrusted third-party packages, lockfiles and images; triage scanner findings and safe upgrades. Not for arbitrary framework refactors.
---

# Dependency security
1. Identify direct/transitive manifests, lockfiles, registries and runtime images.
2. Run available scanners (see toolkit `automation/security_scan.py`) and record versions, advisories and affected paths.
3. Determine reachability/exposure and fix options; never suppress solely by severity labels.
4. Prefer minimum safe supported upgrades; assess breaking changes and run tests.
5. Track temporary exceptions with owner, justification and review date. Report missing scanner coverage.
