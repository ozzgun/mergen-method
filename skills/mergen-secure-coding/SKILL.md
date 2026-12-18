---
name: mergen-secure-coding
description: Implement or change trust boundaries for authentication, authorization, untrusted input, secrets or sensitive data. Skip compliance audits of pure calculations and general dependency scans.
---

# Secure coding
1. Identify assets, exposure, trust boundaries and privileges. In pure calculations, eligibility flags do not authenticate callers. Check inputs and denial without inventing an authentication system.
2. Use least privilege, server-side authorization, safe defaults, parameterized queries and context-specific output encoding.
3. Use proven security and cryptography libraries. Never invent cryptography or hardcode secrets.
4. Use relevant OWASP ASVS 5.0 controls for exposed boundaries. Map individual clauses only for an explicit audit, project requirement or concrete check. Use the Top 10 for awareness only.
5. Test abuse, denial and failure at the boundary. For authorized writes, test uncertain retries and concurrency where relevant. Local authentication cannot prove remote or multiuser readiness. Report residual risks and unverified claims briefly.
