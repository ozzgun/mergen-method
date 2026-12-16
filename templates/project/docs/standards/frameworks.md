# Framework guidance

1. Read version constraints and lockfiles for the affected workspace.
2. Match official vendor docs to the resolved installed version (not the latest blog post).
3. Respect accepted ADRs and project coding conventions.
4. Prefer small changes; perform breaking upgrades only when explicitly requested.
5. Record the documentation version and tests actually run.

Optional local inventory: `python .agents/mergen/helpers/framework_inventory.py .`
