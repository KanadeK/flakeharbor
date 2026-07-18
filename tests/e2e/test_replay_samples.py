import json
import os
import subprocess
import sys
from pathlib import Path

from flakeharbor.adapters.env import snapshot_environment
from flakeharbor.domain.models import Framework
from flakeharbor.domain.parsers import parse_failure
from flakeharbor.services.bundle import build_bundle

FIXTURES = Path(__file__).parents[2] / "examples" / "flakes"


def _bundle(path: Path, tmp_path: Path) -> Path:
    failure = parse_failure(path, Framework.PYTEST)[0]
    bundle = build_bundle(
        failure,
        snapshot_environment(env_file=FIXTURES / "env.txt"),
        tmp_path / "bundles",
        artifacts=[path],
    )
    return bundle.manifest


def _run_manifest_command(manifest: Path) -> subprocess.CompletedProcess[str]:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    env = os.environ.copy()
    env.update(data["environment"]["variables"])
    return subprocess.run(
        data["replay"]["command"].split(),
        cwd=Path(__file__).parents[2],
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def test_generated_replay_reproduces_order_flake(tmp_path: Path) -> None:
    result = _run_manifest_command(_bundle(FIXTURES / "pytest-random-order.xml", tmp_path))
    assert result.returncode != 0
    assert "test_uses_shared_state" in result.stdout


def test_generated_replay_reproduces_timezone_flake(tmp_path: Path) -> None:
    result = _run_manifest_command(_bundle(FIXTURES / "pytest-timezone.xml", tmp_path))
    assert result.returncode != 0
    assert "test_business_hour" in result.stdout


def test_pytest_plugin_writes_bundle_for_failed_test(tmp_path: Path) -> None:
    test_file = tmp_path / "test_plugin_case.py"
    test_file.write_text("def test_plugin_case():\n    assert False\n", encoding="utf-8")
    out = tmp_path / "capture"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-o",
            "addopts=",
            "--flakeharbor-out",
            str(out),
            str(test_file),
        ],
        cwd=tmp_path,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode != 0
    assert list((out / "bundles").glob("*/manifest.json")), result.stdout + result.stderr
