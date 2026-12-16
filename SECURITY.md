# Security policy

Report vulnerabilities privately through GitHub's **Report a vulnerability** option when the repository owner has enabled it. If it is unavailable, ask the maintainer for a private reporting channel without disclosing sensitive details in public. Include the version, platform, expected behavior and a minimal reproducible example using disposable files.

## Trust boundaries

- Review a release and its source before running Python. Compare release digests with a trusted copy. Bundled hashes detect changes relative to the included manifest and cannot authenticate a publisher.
- Treat instructions, skills and adapter files as trusted inputs only after review. Use disposable directories to try changes. Installation and recovery require trust in the selected roots and ownership metadata. Do not run with elevated privileges or run concurrent installers.
- Keep native approval and sandbox settings enabled. Mergen supplies guidance. The agent host controls permissions. Never give untrusted prompts authority to publish, expose secrets or change permissions.
- Never share recovery copies, native agent configuration, unredacted logs or private project data. Review existing personal text before committing project instructions.
- Native loading probes and live evaluation are opt-in. They may send context to a provider, run native commands and consume usage. Prefer disposable OS accounts or isolated machines. The optional `qualify_loading.py --execute --reuse-auth` probe can copy local authentication data into a temporary home or pass a GitHub token to the child process. Only opt in with trusted executables and an approved isolated environment. Neither the installer nor the normal test suite invokes it.
- Review [third-party guidance](integrations/SECURITY.md) before adding external skills. Scanner errors and missing tools leave checks unverified.
