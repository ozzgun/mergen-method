---
type: reference
status: implemented
updated: 2026-11-14
---

# Agent adapter contract v1

An adapter describes how a host discovers toolkit content and what evidence supports that description. It does not define the development method. The [common working contract](../instructions/WORKING_CONTRACT.md), portable skills, and project-owned [records](PROJECT_RECORDS.md) remain independent of agent names and invocation syntax.

Declarative manifests drive validation, location previews and [installation](INSTALLATION.md). The [discovery inventory](../adapters/README.md) records host-specific paths and limitations.

## Responsibilities

The adapter owns location conventions, native invocation and loading constraints, version/platform evidence, and a proposed delivery route. The shared layer owns policy, skills, helper packaging, ownership metadata, and drift detection. User preferences and project facts remain separately maintained inputs; do not copy task state into global instructions.

Consumers select capabilities, not vendor names. A new manifest can describe another CLI, editor, or service without changing validation, workspace records, or common policy. An interface with no access to the local filesystem must declare local delivery unavailable. A future remote adapter needs an explicit transport, synchronization, trust, and freshness contract; a local path is not a remote distribution mechanism.

## Manifest fields

The executable definition of v1 is [adapters.py](../automation/adapters.py). JSON loading uses the existing strict 64 KiB bound; unknown fields, duplicate keys/IDs, unsupported schema versions, and unresolved evidence references are errors. Every field below is required; nullable fields are explicit.

| Field | Meaning |
| --- | --- |
| `schema_version`, `adapter_id`, `adapter_version`, `display_name` | Schema 1, stable kebab-case identity, positive manifest revision, human label; adapter revision is separate from host version |
| `runtime` | `interface` is an extensible identifier; `filesystem` is `local` or `none`; nullable `executable` and `version_args` describe an invocation without executing it |
| `config` | Nullable `home_env` names the native configuration override; `default_dir` is home-relative |
| `locations` | Unique `id`, `kind` (`instructions`/`skills`), `scope` (`user`/`project`), `base` (`home`/`config`/`project`), normalized relative `path`, and evidence IDs |
| `capabilities` | Unique capability `id`, `status`, evidence IDs, and bounded explanatory `notes`; additional capability IDs need no vendor branch |
| `delivery` | Proposed instruction method (`generated`/`native-import`/`unavailable`), skill method (`native`/`symlink`/`unavailable`), and nullable location IDs `instruction_target`/`skill_target` |
| `evidence` | Unique `id`, `kind`, `reference`, `checked_on` date, nullable `version` and `platform` |
| `verification` | Highest recorded observation `level`, exact host `version` and `platform`, supporting evidence IDs |

Locations are curated discovery candidates, not an exhaustive emulation of host traversal or precedence. Native configuration, plugins, enterprise settings, trust, disabled skills, and additional search roots can alter effective behavior. Project paths are relative to a selected repository root; preview does not enumerate ancestors or descendants. A multi-repository workspace needs each relevant repository and launch directory checked independently.

Paths cannot escape their declared root lexically or use absolute/drive syntax. Preview neither resolves links nor checks existence, access, collisions, or trust. User-scope delivery must reference a user location of the right kind; `unavailable` requires a null target. Symlink/import delivery requires corresponding documented or observed capability evidence. This is structural consistency, not permission to write.

## Evidence and version discipline

Capability statuses are `documented`, `observed`, `unsupported`, or `unknown`. Documented claims require an official HTTPS source. Observed claims require native listing/loading/behavior evidence. Unsupported means the stated condition/version is known not to work; unknown means evidence is missing. Notes must identify relevant conditions. A capability's evidence does not automatically qualify an installed release or another environment.

Evidence kinds are `official-docs`, `local-version`, `native-list`, `native-load`, `behavior`, and `fixture`. Local references are toolkit-root-relative reports; official references are source URLs. Native evidence includes exact version and platform. Reports retain commands, outcomes, context, and limits without credentials or full personal configuration. The validator checks references and evidence kinds, not the truth or authenticity of a report.

Verification levels distinguish `not-run`, `version-only`, `listed`, `loaded`, and `exercised`. A version command proves availability only; listing proves visibility only; loading proves content reached context; exercising verifies the selected scenario. Each nonempty level needs matching native evidence for its version/platform. Synthetic fixtures and official docs cannot promote a record to native verification. Even an exercised scenario does not alone qualify installation, rollback, or all host features.

No supported version range is declared yet. The current inventory contains observed versions and documented candidate capabilities. Qualification requires installation tests, discovery checks and evidence of actual use. Recheck sources and native evidence after relevant upgrades; do not infer support for every later version from one successful release. Treat Windows, WSL, Linux, and macOS as distinct runtime environments with separate homes and path/link behavior.

## Preview and validation

```bash
python automation/adapters.py
python automation/adapters.py adapters/codex.json --home /tmp/example-home --project /tmp/example-project --config-home /tmp/example-codex
```

Use absolute paths native to the OS running Python, such as `C:/Example/Home` on Windows. Preview reads no environment variables: pass the effective native configuration override explicitly after inspecting the launch environment. Changing the config root does not change locations whose base is `home`, including the shared skills directory. Output is labeled candidate-only with qualification pending. Exit codes: 0 valid, 1 invalid, 2 unreadable input or command-line misuse.

## Distribution obligations

1. Resolve effective roots and preflight conflicts, disabled sources, native version, and link support. Do not treat existence or file equality as discovery success.
2. Maintain one canonical installed skill body where possible. Native shared roots need no second copy; links require proven filesystem and host behavior. A managed copy is an explicit fallback with source revision/hash and drift reporting, never a silent downgrade after link failure.
3. Generate managed instruction content from the common policy, or use a proven native import. A Markdown link or a sentence asking the model to read a file is not equivalent to native loading. Keep generated content attributable to its source hash and generator version; never maintain a separate policy per host.
4. Preserve user files, preferences, and overrides. Record owned paths/blocks, source and rendered hashes, method, backups, and intended targets. A modified artifact is a conflict to reconcile; removal touches only verified owned content. Interrupted updates need recovery evidence.
5. Package referenced helpers independently of this checkout. Validate helper resolution, permissions, and source provenance before reporting a usable installation.

The initial manifests choose generated instructions for a uniform implementation path. Claude's native imports remain a documented alternative, not a requirement imposed on other hosts. No hooks, permission bypasses, global setting changes, or model calls follow from validating a manifest.

The [installer](INSTALLATION.md) manages delivery, generated blocks, explicit copies, integrity checks and recovery. Validate native activation independently.

## Native qualification protocol

Use disposable repositories and isolated user configuration; verify isolation includes all home-scoped roots, not just the config override. Record host version, OS, launch directory, config sources, instruction limits, enabled/disabled state, and artifact hashes. Keep user installations intact.

Check canonical skills, any links or explicit copies, collisions and overrides, nested project instructions, helper paths, restart/reload, and missing/unreadable sources. Use a unique harmless sentinel to verify the exact instruction/skill loaded; listing alone is insufficient. Never infer loading from the model claiming it remembers a file. Prefer native inspection evidence plus observed task behavior.

Run model-dependent checks only with applicable access and budget. Record unavailable or not-run checks as such. Native commands differ and are documented in the inventory; the shared assertions and evidence levels stay the same. The [fictional adapter fixture](../evals/adapters/README.md) tests extensibility without a fourth vendor dependency.
