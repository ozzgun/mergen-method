# Release checklist

1. Match `VERSION`, `pyproject.toml` and the [changelog](CHANGELOG.md). Complete the [documentation checks](#verify-the-release-documentation) before packaging. Review license and attribution, privacy, commands, changed adapter capabilities and migration behavior.
2. Run the [local checks](CONTRIBUTING.md#local-checks) and review platform CI results where available. Record missing checks and distinguish filesystem integrity from native skill activation.
3. Inspect the release tree for secrets, local paths, logs, trial data and generated files. Build from the intended clean commit. Keep release archives outside the tracked tree.
4. Extract to a fresh directory. From that directory preview, install, diagnose and remove both scopes in disposable roots. Compare resources, test conflicts and check preservation of unrelated files. Verify Git snapshots with LF and CRLF checkouts, partial removal refusal and recovery after an interrupted journal write. Record the source commit and archive SHA-256.
5. Before pushing, show the owner the release date and version, changed behavior, verified results, known gaps, source commit and ZIP checksum. Confirm publication authority and honor review stops. If a published tag or asset would change, explain the impact on existing downloads and confirm the replacement first.
6. After publication, check that the tag, successful CI run and ZIP identify the same commit. Download both assets and compare them with the approved local files.

## Verify the release documentation

- Start from the release entry. Follow the links a reader would use from the README to the method guide, main comparison and version report. Check the rendered headings and tables. A valid link can still lead to an obsolete answer.
- For each measured version, compare the score rows with the retained results. Check each stage, scenario counts, coverage, usage totals and unscored failures. Recalculate any claims about winners, ties, denominators or differences. Keep installation scopes separate and count reused runs only once.
- Confirm the version has a release date and no pending label. If a discrepancy appears, stop the release, correct it, rerun the affected checks and rebuild the archive from the corrected commit.

## Build the archive

Example for 1.0.2 after creating a local `dist` directory.

```sh
git archive --format=zip --prefix=mergen-method-1.0.2/ --output=dist/mergen-method-1.0.2.zip HEAD
```
