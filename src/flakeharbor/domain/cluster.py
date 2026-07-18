from __future__ import annotations

from collections import defaultdict

from flakeharbor.domain.fingerprint import normalize_stack
from flakeharbor.domain.models import Cluster, EnvironmentSnapshot, FailureSignal


def cluster_failures(
    failures: list[FailureSignal], env_by_test: dict[str, EnvironmentSnapshot]
) -> list[Cluster]:
    buckets: dict[str, list[FailureSignal]] = defaultdict(list)
    reasons: dict[str, set[str]] = defaultdict(set)
    for failure in failures:
        env = env_by_test.get(failure.test_name, EnvironmentSnapshot())
        key_parts = [
            failure.framework.value,
            failure.test_name.lower(),
            normalize_stack(failure.stack)[:700],
            env.variables.get("TZ", ""),
            env.variables.get("PYTHONHASHSEED", ""),
        ]
        fingerprint = str(abs(hash("|".join(key_parts))))[:12]
        buckets[fingerprint].append(failure)
        reasons[fingerprint].add("test-name")
        if failure.stack:
            reasons[fingerprint].add("stack")
        if env.variables:
            reasons[fingerprint].add("environment")
    return [
        Cluster(fingerprint=key, failures=value, reasons=sorted(reasons[key]))
        for key, value in sorted(buckets.items(), key=lambda item: item[0])
    ]
