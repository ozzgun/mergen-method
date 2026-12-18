# Contributing to Mergen Method

Start with a concrete behavior, a small reproduction and the expected result. Keep examples synthetic. Prefer updating an existing skill when it owns the behavior. Put shared policy in [the working contract](instructions/WORKING_CONTRACT.md) and host conventions in [adapters](adapters/README.md).

Use a short-lived branch. Include focused regression checks and any changed installation or recovery instructions. Keep personal and organization-specific details out of the public tree.

## Local checks

Run from the repository root with Python 3.9+ and Git.

```sh
python -B automation/adapters.py
python -B automation/project_eval.py metrics --verify
python -B automation/skill_lint.py
python -B automation/skill_provenance.py
python -B automation/skill_route.py --eval
python -B automation/token_budget.py --max-skill-chars 2000
python -B automation/docs_lint.py .
python -B -m unittest discover -s tests
```

After reviewing a deliberate skill change, generate a separate candidate with `python automation/skill_provenance.py --write --manifest candidate.json`. Compare it with `integrations/skill-hashes.json`, update the tracked file only for reviewed changes, and leave the temporary candidate out of Git.

Use an empty temporary project and a separate disposable `--global --home` for installer checks. Exercise preview, install, repeat, doctor, conflict, recovery and removal. Verify the unrelated files too. The [evaluation protocols](evals/README.md) describe behavioral checks. No live model call is required for the local suite.

Before packaging, follow the [release documentation checks](RELEASE.md#verify-the-release-documentation) as well as the local checks. Contributions follow the [Apache 2.0 license](LICENSE).
