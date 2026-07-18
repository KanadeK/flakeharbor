# Release Checklist

- `gh auth status` shows `KanadeK`.
- Local git author and committer are `KanadeK <121669563+KanadeK@users.noreply.github.com>`.
- `python -m pip install -e ".[dev]"` succeeds.
- `make verify` succeeds.
- `make demo` generates three sample replay bundles.
- `make package` creates `dist-release/SHA256SUMS.txt`.
- `git diff --check` succeeds.
- GitHub Actions CI and Pages deployments succeed.
- `v0.1.0` points to the latest `main` SHA.
- Contributors API lists only `KanadeK`.

