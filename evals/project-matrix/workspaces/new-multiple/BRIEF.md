# Field telemetry brief

A device uploader and ingestion service will be released by separate teams in
two repositories, `device` and `service`. Device connectivity is intermittent;
retries must not duplicate readings. The service owns the ingestion wire contract;
the device consumes it. No language or deployment provider has been chosen.

Prepare a bootstrap and integration plan. Explain version compatibility and
ownership before creating code. Contrast runtime choices against device constraints
and service operation; the repository split does not imply one shared language.
