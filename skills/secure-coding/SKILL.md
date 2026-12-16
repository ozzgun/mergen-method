---
name: secure-coding
description: Implement or change a trust boundary involving authentication, authorization, untrusted input, secrets or sensitive data. Not a compliance audit for pure calculations or general dependency scanning.
---

# Secure coding
1. Identify the actual assets, exposure, trust boundaries and privilege assumptions. Caller-supplied eligibility flags in a pure calculation do not establish authentication; validate inputs and denial behavior without inventing an authorization subsystem.
2. Apply least privilege, server-side authorization, safe defaults, parameterized queries and contextual output encoding.
3. Use mature cryptographic/security libraries; never invent cryptography or hardcode secrets.
4. Use relevant OWASP ASVS 5.0 controls when they help verify an exposed boundary. Produce clause-by-clause mapping only for an explicit audit, project requirement or a concrete verification need. Top 10 is risk awareness, not a verification checklist.
5. Test abuse cases, deny paths and failure behavior through the actual boundary. For authorized state changes, include uncertain retries and concurrent effects when relevant. Keep claims scoped: local authentication does not establish remote or multiuser readiness. Report residual risks and unverified claims concisely.
