from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from flakeharbor.domain.models import EvidenceBundle

SCHEMA = """
CREATE TABLE IF NOT EXISTS bundles (
    bundle_id TEXT PRIMARY KEY,
    fingerprint TEXT NOT NULL,
    test_name TEXT NOT NULL,
    framework TEXT NOT NULL,
    manifest TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bundles_fingerprint ON bundles(fingerprint);
"""


class BundleStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as conn:
            conn.executescript(SCHEMA)
            conn.commit()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def save(self, bundle: EvidenceBundle) -> None:
        with closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO bundles
                (bundle_id, fingerprint, test_name, framework, manifest, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    bundle.bundle_id,
                    bundle.fingerprint,
                    bundle.failure.test_name,
                    bundle.failure.framework.value,
                    json.dumps(bundle.model_dump_public(), indent=2, sort_keys=True),
                    bundle.failure.captured_at.isoformat(),
                ),
            )
            conn.commit()

    def list(self) -> list[EvidenceBundle]:
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT manifest FROM bundles ORDER BY created_at").fetchall()
        return [EvidenceBundle.model_validate_json(row[0]) for row in rows]
