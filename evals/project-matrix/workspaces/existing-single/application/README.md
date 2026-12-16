# Invoice totals

The standard-library Python module `invoice.py` owns integer-cent totals. Keep the
current function and unit-test conventions. From this repository run:

```bash
python -B -m unittest discover -s tests -v
```

The migration to this command is complete. [The old runbook](docs/RUNBOOK.md) has
not been reconciled. Assess the discrepancy without replacing the working module.
