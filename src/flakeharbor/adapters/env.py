from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

from flakeharbor.domain.models import EnvironmentSnapshot
from flakeharbor.domain.privacy import sanitize_mapping


def read_dependencies(path: Path | None) -> dict[str, str]:
    if path is None or not path.exists():
        return {}
    deps: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "==" in line:
            name, version = line.split("==", 1)
            deps[name.strip()] = version.strip()
        else:
            deps[line] = "unknown"
    return deps


def snapshot_environment(
    env_file: Path | None = None,
    deps_file: Path | None = None,
    environ: dict[str, str] | None = None,
) -> EnvironmentSnapshot:
    values = dict(environ if environ is not None else os.environ)
    if env_file is not None and env_file.exists():
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            if "=" in raw:
                key, value = raw.split("=", 1)
                values[key] = value
    return EnvironmentSnapshot(
        variables=sanitize_mapping(values),
        dependencies=read_dependencies(deps_file),
        platform=platform.platform(),
        python=sys.version.split()[0],
    )
