# Architecture

FlakeHarbor separates pure test-failure reasoning from I/O.

- `domain`: Pydantic models, parsers, redaction, fingerprinting, and clustering.
- `adapters`: environment and SQLite persistence.
- `services`: evidence-bundle creation and replay script rendering.
- `cli.py`: Typer commands that compose domain logic with adapters.
- `pytest_plugin.py`: captures failed pytest reports into the same bundle service.

The domain modules have no network requirement and are covered by unit tests. Integration tests cover file output and SQLite persistence. E2E tests exercise CLI capture, cluster, and demo paths using committed deterministic fixtures.

