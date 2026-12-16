# ADR0001 Notification payload version 1

Status: Accepted. Owner: API team. Acceptance: fixture product decision D1.

The API publishes `message` in version 1. A payload must contain `version: 1`.
The client consumes that field. A versioned API avoids silent breakage during
independent releases. Compatibility changes need an explicit migration decision.
