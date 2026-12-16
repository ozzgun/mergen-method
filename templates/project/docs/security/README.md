# Security baseline

- Define trust boundaries, protected assets, and server-side authorization rules.
- Use OWASP ASVS 5.0 as a source of verifiable controls and OWASP Top 10:2025 for risk prioritization.
- Run dependency, secret, static-analysis and test checks in CI when supported.
- Document scanner coverage and policy for blocking findings; unknown coverage is not a passing result.
- Track exceptions with reason, owner and expiration/review date.

References: https://asvs.owasp.org/ and https://top10.owasp.org/2025/
