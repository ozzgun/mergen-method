# Release checklist

1. Match `VERSION`, `pyproject.toml` and the [changelog](CHANGELOG.md). Review license and attribution, privacy, commands, changed adapter capabilities and migration behavior.
2. Run the [local checks](CONTRIBUTING.md#local-checks) and review platform CI results where available. Record missing checks and distinguish filesystem integrity from native skill activation.
3. Inspect the release tree for secrets, local paths, logs, trial data and generated files. Build from the intended clean commit. Keep release archives outside the tracked tree.
4. Extract to a fresh directory. From that directory preview, install, diagnose and remove both scopes in disposable roots. Compare resources, test conflicts and check preservation of unrelated files. Verify Git snapshots with LF and CRLF checkouts, partial removal refusal and recovery after an interrupted journal write. Record the source commit and archive SHA-256.
5. A local package is separate from a public release. Only tag, push, publish or enable services with the repository owner's approval.

Example for 1.0.1 after creating a local `dist` directory.

```sh
git archive --format=zip --prefix=mergen-method-1.0.1/ --output=dist/mergen-method-1.0.1.zip HEAD
```
