# Competitor Scan

Date: 2026-07-18

GitHub identity used for preflight: `KanadeK`.

## Exact Name And Slug

`gh search repos "FlakeHarbor" --sort stars --limit 10` returned no repositories.

`gh search repos "flakeharbor" --sort stars --limit 10` returned no repositories.

`gh repo view KanadeK/flakeharbor` returned "Could not resolve to a Repository", so the target owner did not already have this repository at scan time.

Broader `gh search repos` calls for `flaky tests`, `test replay`, and `pytest flaky` hit GitHub API search rate limiting after the exact checks. Public web-search sampling was used for adjacent projects and this limitation is recorded here.

## Adjacent Public Projects

| Project | URL | Stars | Recent signal | Main function | Overlap |
| --- | --- | ---: | --- | --- | --- |
| pytest-rerunfailures | https://github.com/pytest-dev/pytest-rerunfailures | Noted as popular in search results | Crawled recently | Reruns failed pytest tests | Handles flaky symptoms but does not emit replay bundles |
| pytest-ignore-flaky | https://github.com/coherent-oss/pytest-ignore-flaky | 6 | Latest release Apr 20, 2024 | Marks flaky failures as xfail | Quarantine/ignore behavior, not evidence packaging |
| pytest issue #13802 | https://github.com/pytest-dev/pytest/issues/13802 | N/A | Opened Oct 11, 2025 | Smart retry proposal | Adjacent classification idea, no portable bundle implementation |
| pytest-split | https://github.com/jerry-git/pytest-split | Not recorded | Crawled recently | Splits suites by duration | Touches order/randomization concerns, not failure capture |
| Trunk.io GitHub org | https://github.com/trunk-io | Not recorded | Crawled recently | Hosted flaky-test and CI tools | Hosted analytics/quarantine, not local replay bundles |
| FlaPy | https://github.com/se2p/FlaPy | 16 | Crawled recently | Mining flaky tests at scale | Research/mining focus, larger Docker workflow |
| pytest core | https://github.com/pytest-dev/pytest | Not recorded | Crawled recently | Python testing framework | Provides failure output consumed by FlakeHarbor |
| SeleniumBase | https://github.com/seleniumbase/SeleniumBase | Not recorded | Crawled recently | Web automation framework | Mentions less flaky tests but is not an evidence bundle tool |
| pytest random seed issue | https://github.com/pytest-dev/pytest/issues/667 | N/A | Historical issue | Reproducible random numbers discussion | Seed capture motivation |
| httpcore discussion #341 | https://github.com/encode/httpcore/discussions/341 | N/A | Historical discussion | Diagnosing random/flaky failures | Example of seed visibility in real failures |

## Differentiation

The public repository sample did not show an exact-name or exact-slug active project. Adjacent tools mainly rerun, ignore, quarantine, split, mine, or host flaky-test analytics. FlakeHarbor keeps the MVP narrower: parse existing outputs, sanitize them, save a minimal manifest, and generate portable replay scripts for local debugging.

