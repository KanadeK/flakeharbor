from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def run(command: list[str]) -> str:
    return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT).strip()


def main() -> int:
    if run(["git", "status", "--short"]):
        print("worktree is not clean", file=sys.stderr)
        return 1
    if '__version__ = "0.1.0"' not in Path("src/flakeharbor/__init__.py").read_text(
        encoding="utf-8"
    ):
        print("version mismatch", file=sys.stderr)
        return 1
    if "## v0.1.0" not in Path("CHANGELOG.md").read_text(encoding="utf-8"):
        print("CHANGELOG missing v0.1.0", file=sys.stderr)
        return 1
    if not Path("dist-release/SHA256SUMS.txt").exists():
        print("dist-release/SHA256SUMS.txt missing", file=sys.stderr)
        return 1
    text = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore") for path in Path(".").rglob("*.py")
    )
    if re.search(r"TODO|FIXME|NotImplemented|coming soon|lorem ipsum", text, re.I):
        print("empty-shell marker found", file=sys.stderr)
        return 1
    authors = run(["git", "log", "--format=%an <%ae>"])
    if authors and authors.strip() != "KanadeK <121669563+KanadeK@users.noreply.github.com>":
        print(f"unexpected author: {authors}", file=sys.stderr)
        return 1
    run([sys.executable, "scripts/verify.py"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
