---
name: documentation-management
description: Maintain architecture docs, runbooks, API docs, navigation and product privacy/terms drafts when behavior changes. Not for task checkpoints, deciding what discoveries to save or legal approval.
---

# Documentation management
1. Find the authoritative document and repository conventions. Update that home; create a page only for useful information with no suitable home. Do not scaffold every template.
2. Update docs when behavior, commands, APIs, architecture or operational procedures change. Reconcile affected tables and examples with the new facts; do not leave obsolete claims alongside a newer checkpoint.
3. Use portable Markdown, relative links and stable names. Prefer a small diagram for flows or a labelled graph for measured trends when clearer. Give one takeaway and a text fallback where needed.
4. Separate facts from proposals; mark ownership and update date when useful. Navigation should say which source answers a question, not list every file. Add a glossary only for terminology that needs one.
5. Validate relative links using `automation/docs_lint.py` if available, scoped to the intended project docs rather than installed dependencies or generated output. Avoid duplicating ADR bodies or copying module contracts into progress notes.
6. When data collection, purpose, providers, storage, retention or deletion changes, reconcile privacy facts and relevant statement drafts. For accounts, payments, cancellation, user content or service restrictions, check terms. Ground updates in code/configuration and accepted policy; ADRs explain major decisions, not every data change. Update the existing home alongside the feature; create no irrelevant boilerplate. Surface conflicts with published promises before release. Mark unknown facts and unsettled policy for the owner; never invent commitments. Drafting does not establish legal approval or authorize publication.
