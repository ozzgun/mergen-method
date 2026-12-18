---
name: mergen-documentation-management
description: Maintain architecture docs, runbooks, API docs, navigation and privacy or terms drafts. Skip checkpoints, discovery triage and legal approval.
---

# Documentation management
1. Find the authoritative page and project conventions. Update it. Add a page only for useful material with no home. Use templates selectively.
2. Update affected docs, tables and examples when behavior, commands, APIs, architecture or decisions change. Replace obsolete claims throughout.
3. Use portable Markdown, relative links and stable names. Prefer small diagrams for branches and labeled graphs for trends when clearer. State the takeaway once. Provide a text fallback as needed.
4. Separate facts and proposals. Add owners and dates when useful. Direct readers to answers. List only useful links. Add a glossary only when needed.
5. Run `automation/docs_lint.py` if available. Check project docs. Exclude installed dependencies and generated output. Link ADRs and module contracts instead of copying them into progress notes.
6. For changes to data collection, purpose, providers, storage, retention or deletion, check privacy facts and drafts. For accounts, payments, cancellation, user content or restrictions, check terms. Use code, config and accepted policy. ADRs explain major decisions. Update relevant drafts with the feature. Flag conflicts with public promises before release. Mark unknowns and open policy for the owner. Never invent commitments. Drafting grants no legal or publication approval.
