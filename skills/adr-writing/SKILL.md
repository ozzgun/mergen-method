---
name: adr-writing
description: Create or supersede an architecture decision record (ADR) for durable choices in contracts, system boundaries, schemas, security policy or dependencies. Not for routine code edits.
---

# ADR writing
1. Check admission first: a real tradeoff, enduring consequences or meaningful reversal cost, and rationale a future reader needs. Routine fixes, progress and ordinary implementation details belong in existing task/docs records.
2. Read the project's ADR index, accepted decisions, and template. Respect its lifecycle and numbering; create a record only when needed.
3. Record one consequential decision with context, options, rationale, tradeoffs, and testable compliance.
4. Default to **Proposed** when authority is unresolved; recognize acceptance already established by the user. Track implementation separately.
5. If replacing an accepted ADR, link the *proposed* successor without superseding the predecessor until acceptance. Then link both directions and update statuses.
6. Preserve accepted history and identifiers; update the index and run available ADR lint. Do not delete or renumber records to meet an arbitrary count.
Never invent historical rationale or claim approval from the existence of code.
