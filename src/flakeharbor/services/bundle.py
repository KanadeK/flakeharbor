from __future__ import annotations

import json
import shutil
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from jinja2 import Template

from flakeharbor.adapters.storage import BundleStore
from flakeharbor.domain.fingerprint import fingerprint_failure
from flakeharbor.domain.models import (
    BundlePaths,
    EnvironmentSnapshot,
    EvidenceBundle,
    FailureSignal,
)

SH_TEMPLATE = """#!/usr/bin/env sh
set -eu
echo "Replaying {{ test_name }} with FlakeHarbor evidence {{ bundle_id }}"
{% if seed %}export PYTHONHASHSEED="{{ seed }}"
{% endif %}{% for key, value in env.items() %}export {{ key }}="{{ value }}"
{% endfor %}
{{ command }}
"""

PS_TEMPLATE = """$ErrorActionPreference = "Stop"
Write-Host "Replaying {{ test_name }} with FlakeHarbor evidence {{ bundle_id }}"
{% if seed %}$env:PYTHONHASHSEED = "{{ seed }}"
{% endif %}{% for key, value in env.items() %}$env:{{ key }} = "{{ value }}"
{% endfor %}
{{ command }}
"""


def replay_command(failure: FailureSignal) -> str:
    if failure.framework.value == "cargo":
        return f"cargo test {failure.test_name} -- --exact"
    if failure.framework.value == "jest":
        return f"npx jest --runTestsByPath {failure.file or failure.test_name}"
    target = failure.file or failure.test_name
    return f"python -m pytest {target} -q"


def build_bundle(
    failure: FailureSignal,
    environment: EnvironmentSnapshot,
    out_dir: Path,
    artifacts: list[Path] | None = None,
    store: BundleStore | None = None,
) -> BundlePaths:
    fingerprint = fingerprint_failure(failure, environment)
    bundle_id = str(uuid5(NAMESPACE_URL, f"{failure.test_name}:{fingerprint}:{failure.seed}"))[:12]
    root = out_dir / bundle_id
    root.mkdir(parents=True, exist_ok=True)
    artifact_names: list[str] = []
    for artifact in artifacts or []:
        if artifact.exists() and artifact.is_file():
            dest = root / artifact.name
            shutil.copy2(artifact, dest)
            artifact_names.append(dest.name)
    command = replay_command(failure)
    replay = {"sh": "replay.sh", "ps1": "replay.ps1", "command": command}
    bundle = EvidenceBundle(
        bundle_id=bundle_id,
        failure=failure,
        environment=environment,
        artifacts=artifact_names,
        fingerprint=fingerprint,
        replay=replay,
    )
    manifest = root / "manifest.json"
    manifest.write_text(
        json.dumps(bundle.model_dump_public(), indent=2, sort_keys=True), encoding="utf-8"
    )
    context = {
        "bundle_id": bundle_id,
        "test_name": failure.test_name,
        "seed": failure.seed,
        "env": environment.variables,
        "command": command,
    }
    replay_sh = root / "replay.sh"
    replay_ps1 = root / "replay.ps1"
    replay_sh.write_text(Template(SH_TEMPLATE).render(**context), encoding="utf-8")
    replay_ps1.write_text(Template(PS_TEMPLATE).render(**context), encoding="utf-8")
    if store is not None:
        store.save(bundle)
    return BundlePaths(root=root, manifest=manifest, replay_sh=replay_sh, replay_ps1=replay_ps1)
