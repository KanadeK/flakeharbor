from __future__ import annotations

import re
from collections.abc import Mapping

SENSITIVE_NAME = re.compile(
    r"(token|cookie|secret|password|passwd|apikey|api_key|credential)", re.I
)
SENSITIVE_VALUE = re.compile(
    r"(?i)(gho_[A-Za-z0-9_]+|xox[baprs]-[A-Za-z0-9-]+|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]+PRIVATE KEY-----)"
)


def mask_value(value: str) -> str:
    if SENSITIVE_VALUE.search(value):
        return SENSITIVE_VALUE.sub("[REDACTED]", value)
    if len(value) > 120:
        return value[:80] + "...[TRUNCATED]"
    return value


def sanitize_mapping(
    values: Mapping[str, str], allowlist: set[str] | None = None
) -> dict[str, str]:
    allowed = allowlist or {
        "CI",
        "TZ",
        "PYTHONHASHSEED",
        "PYTEST_RANDOMLY_SEED",
        "RUST_TEST_THREADS",
    }
    sanitized: dict[str, str] = {}
    for key, value in values.items():
        if key not in allowed and SENSITIVE_NAME.search(key):
            continue
        if key in allowed or key.startswith("FLAKEHARBOR_"):
            sanitized[key] = mask_value(str(value))
    return sanitized


def sanitize_text(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if SENSITIVE_NAME.search(line):
            name, sep, _value = line.partition("=")
            if sep:
                lines.append(f"{name}=[REDACTED]")
                continue
        lines.append(mask_value(line))
    return "\n".join(lines)
