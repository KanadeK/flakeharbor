from __future__ import annotations

import hashlib
import re

from flakeharbor.domain.models import EnvironmentSnapshot, FailureSignal

PATH_RE = re.compile(r"([A-Za-z]:)?[/\\][^\s:]+")
LINE_RE = re.compile(r":\d+")
HEX_RE = re.compile(r"0x[0-9a-fA-F]+")


def normalize_stack(stack: str) -> str:
    text = PATH_RE.sub("<path>", stack)
    text = LINE_RE.sub(":<line>", text)
    text = HEX_RE.sub("0x<hex>", text)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())[:3000]


def environment_signature(env: EnvironmentSnapshot) -> str:
    interesting = {
        key: value
        for key, value in env.variables.items()
        if key in {"TZ", "PYTHONHASHSEED", "RUST_TEST_THREADS"}
    }
    return "|".join(f"{key}={interesting[key]}" for key in sorted(interesting))


def fingerprint_failure(failure: FailureSignal, env: EnvironmentSnapshot) -> str:
    payload = "\n".join(
        [
            failure.framework.value,
            failure.test_name,
            normalize_stack(failure.stack),
            environment_signature(env),
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
