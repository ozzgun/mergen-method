---
name: framework-best-practices
description: Check version-specific official APIs and modern framework patterns when introducing new frontend/backend framework usage, upgrades or performance changes. Not for ordinary internal refactors.
---
# Version-aware framework practices
1. Inspect manifests, lockfiles and toolchain for the **resolved installed** version; use `framework_inventory.py` only as a declared-version starting point.
2. Read relevant repository conventions and accepted ADRs before choosing an approach.
3. Consult **official documentation for the installed version** and migration notes; if unavailable, flag uncertainty instead of inventing a modern API.
4. Apply relevant vendor skills only when reviewed and version-compatible. No silent installs or upgrades.
5. Test compatibility with project lint/type/unit/build checks. Cite the document versions actually consulted.
