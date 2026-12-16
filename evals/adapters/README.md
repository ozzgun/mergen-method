# Adapter contract fixture

[example-local.json](example-local.json) describes a fictional editor with different instruction and skill locations. It deliberately contains no common policy, project facts, vendor command, or claimed native verification.

The adapter tests validate it and resolve its locations through the same code as the three initial integrations. They also exercise a host with no local filesystem and reject native discovery claims backed only by fixture evidence. This demonstrates contract extensibility, not support for a fourth product.

```bash
python automation/adapters.py evals/adapters/example-local.json
```

See the [adapter contract](../../docs/ADAPTER_CONTRACT.md) for qualification and future native smoke checks. No fixture starts a host or installs content.
