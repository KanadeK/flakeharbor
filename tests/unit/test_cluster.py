from flakeharbor.domain.cluster import cluster_failures
from flakeharbor.domain.models import EnvironmentSnapshot, FailureSignal, Framework


def test_same_root_cause_clusters_together() -> None:
    failures = [
        FailureSignal(
            framework=Framework.PYTEST, test_name="test_a", message="fail", stack="x.py:10 boom"
        ),
        FailureSignal(
            framework=Framework.PYTEST, test_name="test_a", message="fail", stack="x.py:22 boom"
        ),
    ]
    clusters = cluster_failures(failures, {"test_a": EnvironmentSnapshot(variables={"TZ": "UTC"})})
    assert len(clusters) == 1
    assert clusters[0].size == 2
