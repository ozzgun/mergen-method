---
name: security-review
description: Perform a threat-oriented assessment of changed endpoints, authentication, authorization, data flows or sensitive operations. Not a replacement for automatic scanners.
---

# Security review
1. Define assets, actors, entry points, trust boundaries and sensitive data.
2. Examine abuse cases: broken object/role access, injection, secrets, SSRF, insecure defaults, data exposure, supply chain.
3. Select relevant OWASP ASVS 5.0 requirements; identify gaps and required negative tests.
4. Run available security checks or mark them not run; record severity with exploitability context.
5. Provide prioritized findings and mitigations. Do not claim certification or zero vulnerabilities.
