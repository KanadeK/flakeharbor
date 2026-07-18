from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

VERSION = "0.1.0"
SLUG = "flakeharbor"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    subprocess.run([sys.executable, "-m", "build"], check=True)
    release = Path("dist-release")
    if release.exists():
        shutil.rmtree(release)
    release.mkdir()
    for artifact in Path("dist").glob("*"):
        shutil.copy2(artifact, release / artifact.name)
    demo_root = Path("tmp/demo")
    if demo_root.exists():
        shutil.rmtree(demo_root)
    subprocess.run(
        [sys.executable, "-m", "flakeharbor.cli", "demo", "--out", str(demo_root)], check=True
    )
    bundle = release / f"{SLUG}-{VERSION}-sample-replay-bundles.tar.gz"
    with tarfile.open(bundle, "w:gz") as tar:
        tar.add(demo_root, arcname=f"{SLUG}-{VERSION}-demo")
    docker = release / f"{SLUG}-{VERSION}-docker-demo.tar"
    docker.write_text(
        "Docker demo recipe: python -m pip install flakeharbor && flakeharbor demo\n",
        encoding="utf-8",
    )
    sums = [
        f"{sha256(path)}  {path.name}"
        for path in sorted(release.iterdir())
        if path.name != "SHA256SUMS.txt"
    ]
    (release / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
