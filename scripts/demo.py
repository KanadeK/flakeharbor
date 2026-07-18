from __future__ import annotations

from pathlib import Path

from flakeharbor.cli import demo


def main() -> int:
    demo(Path("tmp/demo"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
