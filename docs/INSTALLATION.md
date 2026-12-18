# Installing Mergen Method

Choose **project** to pin a version for one repository or workspace. Choose **global** to reuse the same resources across projects for the current OS user. Neither mode registers hooks, adds to PATH or starts native agents. Python 3.9+ and the standard library are sufficient.

## Preview first

Run from the extracted release or repository root. Replace paths with your own. The project directory must exist.

```sh
python install.py --project ../my-project --targets all --dry-run
python install.py --project ../my-project --targets all
python install.py --project ../my-project --doctor
```

For user installation, use this separate sequence.

```sh
python install.py --global --targets codex copilot --dry-run
python install.py --global --targets codex copilot
python install.py --global --doctor
```

First installation defaults to Codex. Select one or more names after `--targets` or use `all`. Subsequent commands with no targets reuse the installed selection for the built-in adapters. Use `--json` for machine-readable output. Exit codes are 0 for success, 1 for conflicts or absent installations during diagnosis, and 2 for invalid CLI usage.

## Paths and ownership

All paths below are relative to the project root or user home, respectively.

| Artifact | Both scopes |
|---|---|
| Shared policy | `.agents/mergen/WORKING_CONTRACT.md` |
| Python helpers | `.agents/mergen/helpers/` |
| Optional template library | `.agents/mergen/templates/` |
| Ownership, version and hashes | `.agents/mergen/manifest.json` |
| Recovery journal and backups | `.agents/mergen/.install/` |
| Canonical skill bodies | `.agents/skills/<name>/SKILL.md` |

Keep `.install/` private. It contains recovery copies that can include personal instructions. The installer places ignore rules there even after removal. Backups are retained locally. Project manifests use relative paths. For a Git snapshot, include the manifest, skill directories, entry files and managed resources. Git may check out text with LF or CRLF line endings. Both are accepted in project snapshots. The installer preserves personal text outside the marked blocks as it finds it. Use `--copy-skills` for Claude if contributors cannot check out symbolic links. Global manifests include machine-specific paths and must stay local.

| Agent | Project entry point | Global entry point | Discovery |
|---|---|---|---|
| Codex | `AGENTS.md` | `~/.codex/AGENTS.md` | Shared skills |
| Copilot | `.github/copilot-instructions.md` | `~/.copilot/copilot-instructions.md` | Shared skills |
| Claude | `CLAUDE.md` | `~/.claude/CLAUDE.md` | Per-skill links in the corresponding `.claude/skills/` |

Every project receives a managed block in `AGENTS.md`. Project blocks reference the local contract. Global blocks embed the same policy for startup and point to the installed resources. Personal bytes outside the markers are preserved. Review meaningful conflicts with existing guidance yourself.

Claude uses links by default. If links are unavailable, add `--copy-skills` to preview and installation. This explicitly selects managed copies for separate skill directories. Repeated installs retain the choice. No silent fallback occurs.

User mode respects `CODEX_HOME`, `COPILOT_HOME` and `CLAUDE_CONFIG_DIR`. Override a config root with `--config-root codex=/absolute/path`. The shared skill directory remains under the user home. Use `--global --home /absolute/disposable/home` to exercise the installer separately from your actual configuration. An explicit home ignores agent config environment overrides. It does not sandbox native CLIs. Windows and WSL use different homes.

For a custom global adapter, supply `--adapter /absolute/path/manifest.json` on each install or update. See the [adapter contract](ADAPTER_CONTRACT.md). Only use trusted adapter manifests and configuration roots. All transaction targets must be on one filesystem.

## Upgrading from 1.0.0 or 1.0.1

All 12 skills now start with `mergen-`. For example, use `mergen-code-review` or `mergen-security-review` to distinguish Mergen from a host command. Update explicit prompts, paths and scripts. Ordinary requests need no prefix. The installer maps the contract's `change-planning` reference to `mergen-change-planning` in the generated instructions. It creates no short-name aliases.

Use the **1.0.2 installer**. Back up the installation and close active sessions. Run the sequence for the scope you want to upgrade. Omit `--targets` to retain the built-in agent selection and the previous link or copy mode.

```sh
python install.py --global --dry-run
python install.py --global
python install.py --global --doctor
```

For a project, replace `--global` on each line with `--project ../my-project`. Review the preview before applying it. Expect one new folder per skill and removal of its old managed folder in each delivery location. The installer checks the manifest and managed content first. A modified skill, an incomplete catalog or a name collision blocks the upgrade. Preserve local edits and resolve the reported conflict before retrying. Never delete a whole skills directory.

Each scope is independent. A project pinned to an older release can still expose short names alongside a newer global installation. Check both scopes in a fresh session. If interrupted, use [recovery](#updates-removal-and-interruptions) with the same installer. To roll back, remove the upgraded installation with 1.0.2 first, then reinstall from the earlier release.

## Using the installation

Open a new agent session in the project. Verify loaded instruction and skill paths using the host's native tools. A successful doctor result only confirms filesystem integrity. Host settings, disabled skills, overrides and same-name global skills can change behavior.

**Codex on Windows.** For everyday use, run `py -3 install.py --global --targets codex` under the account that runs Codex. Omit `--home`. Open a fresh session outside any project that installs Mergen. Use `/skills` and look for the 12 `mergen-` names. The shared location is `.agents/skills` under the user profile. A custom `CODEX_HOME` selects the instruction directory.

A normal Windows upgrade exposed all 12 skills without extra links. Use one scope by default. If a project also pins Mergen, Codex can list the same names twice. Check which copy the agent reads before diagnosing a version mismatch.

If the contract loads but skills are missing, compare `py -3 -c "from pathlib import Path; print(Path.home())"` with `[Environment]::GetFolderPath('UserProfile')` in PowerShell. Check for a different account, redirected profile, disabled skills or a Windows/WSL mismatch. A test home can pass `--doctor` while Codex still searches the Windows profile. Use a project install for a project-specific test or a disposable Windows account for global qualification. Avoid duplicate copies under `.codex/skills`. See [Windows discovery evidence](../adapters/README.md#windows-codex-discovery).

On Windows, new guidance inherits its destination folder's permissions. The installer keeps protected personal instructions separate from this inheritance. To check actual access, ask a fresh agent to read the installed `.agents/mergen/WORKING_CONTRACT.md` and `.agents/skills/mergen-change-planning/SKILL.md` and report their headings. Use paths relative to the project or the selected home. A catalog listing alone cannot verify file access.

If an older install is unreadable but ordinary project files are readable, a no-change reinstall preserves the existing permissions. Back up personal text, preview [removal](#updates-removal-and-interruptions), then remove and reinstall the same targets with the fixed installer. Check any remaining user-owned instructions separately. Keep the private `.agents/mergen/.install/` directory restricted.

Run helpers with Python and an explicit project path. For example, from a locally installed project run `python .agents/mergen/helpers/docs_lint.py .`. The other helpers are `context_map.py`, `context_recovery.py`, `framework_inventory.py` and `security_scan.py`. See [automation](../automation/README.md) for scope and optional scanners. Copy templates outside the managed library before editing. No plan, ADR or memory database is generated at install time.

For multiple repositories, install at a coordinating root if sessions start there. A separate session inside a component repository may need its own installation. Verify native discovery instead of assuming a parent scope loads. Maintain one project-owned map of component responsibilities and integration order.

## Troubleshooting

| Symptom | What to do |
|---|---|
| A skill name conflicts | Compare the paths in the diagnostic. Copilot can see `.github/skills`, `.agents/skills` and `.claude/skills` in a project. Reconcile the specific duplicate before retrying. Mergen's own Claude links or copies can coexist with its shared skills. |
| Claude cannot create links | Add `--copy-skills` to preview and install. If a transaction is still active after interruption, recover it first. |
| Codex reports an override | Review `AGENTS.override.md` at the reported location. Decide which instructions should apply before installing. |
| Doctor reports drift or incomplete ownership | Keep a backup. Compare the manifest and affected files with the trusted release used to install them. Restore the matching snapshot before updating or removing. Avoid editing hashes to silence an error. |
| Doctor succeeds but a skill is missing | Start a fresh session. Inspect the host's loaded paths, disabled skills and project overrides. See the [adapter notes](../adapters/README.md). |
| You need to change the agent list | Removal covers the whole installation. Preview the removal, then reinstall with the new selection. A partial `--targets` list is rejected. |

## Updates, removal and interruptions

Use the same scope for every step. The examples below use a project. For user mode replace `--project ../my-project` with `--global` and retain any explicit `--home`.

- **Update** by running preview, install and doctor from the reviewed new release. A repeat install without changes makes no writes. Managed edits, conflicting names and redirects stop the operation. Reconcile them before retrying.
- **Remove** by running `python install.py --project ../my-project --remove --dry-run`, then repeat without `--dry-run`. Omit `--targets` to remove all installed adapters in that scope. An explicit list must match the entire installed selection. Only owned resources and marked blocks are removed. Other skills and project records remain.
- **Change adapters or roll back** by previewing removal, removing the managed install, and installing the selected targets from a retained trusted release. Keep personal files and backups.
- **Recover** an interrupted operation using `python install.py --project ../my-project --recover` followed by `--doctor`. If the initial journal write failed before any transaction was published, preview and retry directly. Finish recovery before moving a project. Later edits can block recovery. Preserve them and inspect the conflict. Power-loss durability is unverified.
- **Move from a different installer** by first testing Mergen in a disposable location. Existing toolkit manifests, marked instructions or unmanaged same-name skills are never adopted automatically. Keep a private backup. If switching, review and use the previous installer's own removal path before installing Mergen. Never delete a shared skills directory to resolve conflicts.

Run only from a trusted distribution. Inspect project instructions, manifests and journals before using install, remove or recovery on an unfamiliar checkout.
