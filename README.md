# FlakeHarbor

[![CI](https://github.com/KanadeK/flakeharbor/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/flakeharbor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/KanadeK/flakeharbor?include_prereleases)](https://github.com/KanadeK/flakeharbor/releases)

FlakeHarbor captures flaky test failure seeds, order, environment, and artifacts, then writes a minimal local replay bundle for pytest, Jest, and cargo test failures.

![FlakeHarbor demo](docs/assets/flakeharbor-demo.svg)

- Preserve the seed, failing order, sanitized environment, dependency versions, and raw failure fragment.
- Generate `manifest.json`, `replay.sh`, and `replay.ps1` from real parser output.
- Cluster repeated flakes by normalized stack, test name, and environment differences.

Status: `v0.1.0`.

## Quick Start

```bash
python -m pip install -e ".[dev]"
flakeharbor capture examples/flakes/pytest-random-order.xml --out tmp/bundles --env-file examples/flakes/env.txt
flakeharbor cluster examples/flakes/pytest-random-order.xml examples/flakes/jest-timezone.log
```

## Real Input To Output

Input:

```xml
<failure message="AssertionError: expected empty cache">
PYTHONHASHSEED=4242
TOKEN=fixture-token-should-not-leak
</failure>
```

Output bundle:

```text
tmp/bundles/<bundle-id>/manifest.json
tmp/bundles/<bundle-id>/replay.sh
tmp/bundles/<bundle-id>/replay.ps1
```

The manifest keeps `PYTHONHASHSEED=4242` but excludes the token.

## Features

- Imports pytest and Jest JUnit XML plus pytest, Jest, and cargo text logs.
- Stores evidence in SQLite for later inspection.
- Produces shell and PowerShell replay commands.
- Applies default privacy rules for tokens, cookies, passwords, API keys, and oversized values.
- Includes deterministic samples for random order, timezone, and shared temporary-file flakes.
- Provides a pytest plugin through `--flakeharbor-out`.

## Non Goals

FlakeHarbor does not quarantine tests, rerun tests in CI automatically, upload user data, or replace hosted flaky-test dashboards. It focuses on minimal reproducible evidence bundles.

## Architecture

The core domain lives in `src/flakeharbor/domain`, adapters live in `src/flakeharbor/adapters`, orchestration lives in `src/flakeharbor/services`, and the CLI is `src/flakeharbor/cli.py`. See `docs/ARCHITECTURE.md`.

## Commands

```bash
make verify
make demo
make package
make release-check
```

On Windows without `make`, use:

```powershell
.\scripts\verify.ps1
.\scripts\demo.ps1
.\scripts\package_release.ps1
.\scripts\release_check.ps1
```

## Testing

```bash
python -m ruff check .
python -m mypy src
python -m pytest -q --cov=src --cov-report=term-missing --cov-fail-under=80
python -m build
```

## Privacy And Security

Evidence bundles are local files. FlakeHarbor only keeps allowlisted environment variables by default and masks sensitive fragments in logs. See `docs/PRIVACY_AND_SECURITY.md` and `SECURITY.md`.

## Competitor Difference

A public repository sample found retry and mining tools, but no active exact-name or exact-slug match. FlakeHarbor differs by focusing on portable replay bundles rather than retries, quarantine, or large hosted analytics. See `docs/COMPETITOR_SCAN.md`.

## Roadmap

- Add richer framework-specific adapters.
- Add SARIF and OpenTelemetry export.
- Add optional hosted dashboard import format.

## FAQ

**Does FlakeHarbor send data anywhere?** No. The MVP is local-only.

**Can I use it with CI artifacts?** Yes. Import JUnit XML or logs downloaded from CI.

**Does it promise to reproduce every flake?** No. It captures the smallest known evidence set and replay command.

