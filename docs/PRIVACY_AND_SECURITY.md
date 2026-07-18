# Privacy And Security

FlakeHarbor keeps evidence local by default.

Environment capture uses an allowlist: `CI`, `TZ`, `PYTHONHASHSEED`, `PYTEST_RANDOMLY_SEED`, and `RUST_TEST_THREADS`. Variables beginning with `FLAKEHARBOR_` are also retained for explicit operator-provided metadata.

Text redaction masks common token formats and any `KEY=VALUE` log line whose key contains token, cookie, secret, password, credential, or API key wording. Long values are truncated to reduce accidental log dumping.

The sample fixtures contain fake secret-looking values to prove redaction behavior. Tests assert that those raw values do not appear in generated bundles.

