from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class Framework(StrEnum):
    PYTEST = "pytest"
    JEST = "jest"
    CARGO = "cargo"


class FailureSignal(BaseModel):
    framework: Framework
    test_name: str
    file: str | None = None
    message: str
    stack: str
    seed: str | None = None
    order: list[str] = Field(default_factory=list)
    captured_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class EnvironmentSnapshot(BaseModel):
    variables: dict[str, str] = Field(default_factory=dict)
    dependencies: dict[str, str] = Field(default_factory=dict)
    platform: str | None = None
    python: str | None = None


class EvidenceBundle(BaseModel):
    bundle_id: str
    failure: FailureSignal
    environment: EnvironmentSnapshot
    artifacts: list[str] = Field(default_factory=list)
    fingerprint: str
    replay: dict[str, str]
    manifest_version: str = "1"

    def model_dump_public(self) -> dict[str, Any]:
        data = self.model_dump(mode="json")
        data["captured_by"] = "flakeharbor"
        return data


class Cluster(BaseModel):
    fingerprint: str
    failures: list[FailureSignal]
    reasons: list[str]

    @property
    def size(self) -> int:
        return len(self.failures)


class BundlePaths(BaseModel):
    root: Path
    manifest: Path
    replay_sh: Path
    replay_ps1: Path
