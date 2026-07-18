from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def run(command: list[str]) -> str:
    return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT).strip()


def git_command(*args: str) -> list[str]:
    return ["git", "-c", f"safe.directory={Path.cwd().as_posix()}", *args]


def main() -> int:
    if run(git_command("status", "--short")):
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
    forbidden = "|".join(
        [
            "TO" + "DO",
            "FIX" + "ME",
            "Not" + "Implemented",
            "place" + "holder",
            "coming" + " soon",
            "lorem" + " ipsum",
        ]
    )
    if re.search(forbidden, text, re.I):
        print("empty-shell marker found", file=sys.stderr)
        return 1
    authors = set(run(git_command("log", "--format=%an <%ae>")).splitlines())
    expected_author = {"KanadeK <121669563+KanadeK@users.noreply.github.com>"}
    if authors and authors != expected_author:
        print(f"unexpected author: {authors}", file=sys.stderr)
        return 1
    run([sys.executable, "scripts/verify.py"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
