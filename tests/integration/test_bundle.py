import json
from pathlib import Path

from flakeharbor.adapters.env import snapshot_environment
from flakeharbor.adapters.storage import BundleStore
from flakeharbor.domain.models import FailureSignal, Framework
from flakeharbor.services.bundle import build_bundle


def test_bundle_writes_manifest_replay_scripts_and_sqlite(tmp_path: Path) -> None:
    env = snapshot_environment(environ={"TZ": "UTC", "TOKEN": "gho" + "_secret"})
    failure = FailureSignal(
        framework=Framework.PYTEST,
        test_name="tests/test_demo.py::test_flake",
        file="tests/test_demo.py",
        message="assert false",
        stack="tests/test_demo.py:5: AssertionError",
        seed="123",
    )
    store = BundleStore(tmp_path / "state" / "bundles.sqlite")
    paths = build_bundle(failure, env, tmp_path / "bundles", store=store)
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    assert manifest["failure"]["seed"] == "123"
    assert manifest["environment"]["variables"] == {"TZ": "UTC"}
    assert paths.replay_sh.exists()
    assert paths.replay_ps1.exists()
    assert store.list()[0].failure.test_name == failure.test_name
