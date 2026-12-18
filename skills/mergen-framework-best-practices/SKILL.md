---
name: mergen-framework-best-practices
description: Check official APIs and current patterns for frontend or backend framework adoption, upgrades or performance work. Skip routine internal refactors.
---

# Version-aware framework practices
1. Verify installed versions from manifests, locks and tools. Use `framework_inventory.py` only to find declared versions.
2. Check project conventions and accepted ADRs first.
3. Read official docs and migration notes for the installed version. Mark gaps. Never guess an API.
4. Use only reviewed, compatible vendor skills. Never install or upgrade silently.
5. Run relevant project lint, type, unit and build checks. Cite the document versions used.
