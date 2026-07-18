from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from flakeharbor.adapters.env import snapshot_environment
from flakeharbor.adapters.storage import BundleStore
from flakeharbor.domain.models import FailureSignal, Framework
from flakeharbor.services.bundle import build_bundle

_OUT: str | None = None


def pytest_addoption(parser: Any) -> None:
    group = parser.getgroup("flakeharbor")
    group.addoption(
        "--flakeharbor-out",
        action="store",
        default=None,
        help="Write FlakeHarbor replay bundles here.",
    )


def pytest_configure(config: Any) -> None:
    global _OUT
    _OUT = config.getoption("--flakeharbor-out")


def pytest_runtest_logreport(report: Any) -> None:
    if not _OUT or report.when != "call" or not report.failed:
        return
    seed = os.environ.get("PYTHONHASHSEED") or os.environ.get("PYTEST_RANDOMLY_SEED")
    longrepr = str(report.longrepr)
    failure = FailureSignal(
        framework=Framework.PYTEST,
        test_name=report.nodeid,
        file=report.location[0] if report.location else None,
        message=report.head_line,
        stack=longrepr,
        seed=seed,
    )
    root = Path(_OUT)
    store = BundleStore(root / "bundles.sqlite")
    build_bundle(failure, snapshot_environment(), root / "bundles", store=store)
