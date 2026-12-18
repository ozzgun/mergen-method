---
name: mergen-dependency-security
description: Audit vulnerable, outdated, unsupported or untrusted packages, lockfiles and images. Triage scanner findings and safe upgrades. Skip unrelated framework refactors.
---

# Dependency security
1. Find manifests, lockfiles, registries and images. Include transitive dependencies.
2. Run available scanners (see `automation/security_scan.py`). Record versions, advisories and affected paths.
3. Check reachability, exposure and fixes. Never suppress by severity alone.
4. Prefer the smallest safe, supported upgrade. Assess breaking changes and test.
5. For temporary exceptions, record owner, reason and review date. Report scanner gaps.
