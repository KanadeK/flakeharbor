STATE = []


def test_uses_shared_state() -> None:
    assert STATE == ["primed"]


def test_populates_cache() -> None:
    STATE.append("primed")
