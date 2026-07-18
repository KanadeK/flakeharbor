# Benchmark

Date: 2026-07-18

Machine: local Windows workstation via Codex desktop shell.

Dataset: three committed deterministic fixtures: pytest random order, Jest timezone, cargo shared temp.

Measured local result: `python scripts/demo.py` completed successfully in under 2 seconds on the sample dataset and emitted three replay bundles:

- `tmp/demo/bundles/81c2589f-30f/manifest.json`
- `tmp/demo/bundles/4c566029-700/manifest.json`
- `tmp/demo/bundles/01d7ec4e-8b7/manifest.json`

The broader `python scripts/package_release.py` packaging flow completed in under 10 seconds and produced wheel, sdist, sample replay bundle archive, Docker demo recipe archive, and `SHA256SUMS.txt`.
