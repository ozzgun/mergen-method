# Documentation standard

- Keep Markdown compatible with Obsidian and plain Git viewers. Use relative Markdown links, not Obsidian-only wikilinks in shared docs.
- One canonical page per topic; link rather than duplicate. ADR bodies remain historical records.
- Write verifiable system behavior, owning modules, and actual commands. Label proposals and unknowns.
- Use YAML `type` / `status` properties where useful; do not require plugins.
- Change docs in the same review as contract, architecture, build or operational changes.
- Run `docs_lint.py` from the toolkit when available; verify links after renames.
