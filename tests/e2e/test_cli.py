import json
from pathlib import Path

from typer.testing import CliRunner

from flakeharbor.cli import app

FIXTURES = Path(__file__).parents[2] / "examples" / "flakes"


def test_capture_creates_replay_bundle_without_secret(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "capture",
            str(FIXTURES / "pytest-random-order.xml"),
            "--out",
            str(tmp_path / "bundles"),
            "--db",
            str(tmp_path / "state.sqlite"),
            "--env-file",
            str(FIXTURES / "env.txt"),
        ],
    )
    assert result.exit_code == 0, result.output
    manifest_path = Path(json.loads(result.output)[0])
    manifest = manifest_path.read_text(encoding="utf-8")
    assert "replay.sh" in manifest
    assert "fixture-token-should-not-leak" not in manifest


def test_cluster_groups_repeated_pytest_failures(tmp_path: Path) -> None:
    clone = tmp_path / "same.xml"
    clone.write_text(
        (FIXTURES / "pytest-random-order.xml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    runner = CliRunner()
    result = runner.invoke(app, ["cluster", str(FIXTURES / "pytest-random-order.xml"), str(clone)])
    assert result.exit_code == 0, result.output
    clusters = json.loads(result.output)
    assert len(clusters) == 1
    assert len(clusters[0]["failures"]) == 2


def test_demo_generates_three_bundles(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "demo")])
    assert result.exit_code == 0, result.output
    manifests = list((tmp_path / "demo" / "bundles").glob("*/manifest.json"))
    assert len(manifests) == 3
