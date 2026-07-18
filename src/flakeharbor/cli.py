from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from flakeharbor.adapters.env import snapshot_environment
from flakeharbor.adapters.storage import BundleStore
from flakeharbor.domain.cluster import cluster_failures
from flakeharbor.domain.models import Framework
from flakeharbor.domain.parsers import parse_failure
from flakeharbor.services.bundle import build_bundle

app = typer.Typer(help="Capture and replay minimal flaky-test evidence bundles.")


def _framework(value: str | None) -> Framework | None:
    return Framework(value) if value else None


@app.command()
def capture(
    input_path: Annotated[Path, typer.Argument(help="JUnit XML or test log to import.")],
    out: Annotated[Path, typer.Option(help="Directory for replay bundles.")] = Path(
        "flakeharbor-bundles"
    ),
    db: Annotated[Path, typer.Option(help="SQLite database path.")] = Path(
        ".flakeharbor/bundles.sqlite"
    ),
    framework: Annotated[str | None, typer.Option(help="pytest, jest, or cargo.")] = None,
    env_file: Annotated[Path | None, typer.Option(help="KEY=VALUE environment fixture.")] = None,
    deps_file: Annotated[Path | None, typer.Option(help="Pinned dependency list.")] = None,
) -> None:
    """Parse failures and write replay bundles."""
    failures = parse_failure(input_path, _framework(framework))
    env = snapshot_environment(env_file=env_file, deps_file=deps_file)
    store = BundleStore(db)
    created = [build_bundle(failure, env, out, [input_path], store) for failure in failures]
    typer.echo(json.dumps([str(item.manifest) for item in created], indent=2))


@app.command()
def cluster(
    inputs: Annotated[list[Path], typer.Argument(help="JUnit XML or logs to cluster.")],
    framework: Annotated[str | None, typer.Option(help="pytest, jest, or cargo.")] = None,
    env_file: Annotated[Path | None, typer.Option(help="KEY=VALUE environment fixture.")] = None,
) -> None:
    """Group repeat failures by test name, normalized stack, and environment differences."""
    failures = [
        failure for path in inputs for failure in parse_failure(path, _framework(framework))
    ]
    env = snapshot_environment(env_file=env_file)
    envs = {failure.test_name: env for failure in failures}
    typer.echo(
        json.dumps(
            [item.model_dump(mode="json") for item in cluster_failures(failures, envs)], indent=2
        )
    )


@app.command()
def demo(
    out: Annotated[Path, typer.Option(help="Demo output directory.")] = Path("tmp/demo"),
) -> None:
    """Generate replay bundles from deterministic sample flakes."""
    examples = Path(__file__).resolve().parents[2] / "examples" / "flakes"
    out.mkdir(parents=True, exist_ok=True)
    for path, framework in [
        (examples / "pytest-random-order.xml", Framework.PYTEST),
        (examples / "jest-timezone.log", Framework.JEST),
        (examples / "cargo-shared-temp.log", Framework.CARGO),
    ]:
        capture(
            path,
            out / "bundles",
            out / "bundles.sqlite",
            framework.value,
            examples / "env.txt",
            examples / "requirements.txt",
        )
    typer.echo(f"Demo evidence written to {out}")


@app.command()
def inspect(
    db: Annotated[Path, typer.Option(help="SQLite database path.")] = Path(
        ".flakeharbor/bundles.sqlite"
    ),
) -> None:
    """Print stored bundle manifests."""
    typer.echo(json.dumps([item.model_dump_public() for item in BundleStore(db).list()], indent=2))


if __name__ == "__main__":
    app()
