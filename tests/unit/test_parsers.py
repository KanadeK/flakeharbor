from pathlib import Path

import pytest

from flakeharbor.domain.models import Framework
from flakeharbor.domain.parsers import ParseError, parse_cargo_log, parse_failure, parse_jest_log

FIXTURES = Path(__file__).parents[2] / "examples" / "flakes"


def test_parse_pytest_junit_extracts_seed_and_masks_secret() -> None:
    failures = parse_failure(FIXTURES / "pytest-random-order.xml", Framework.PYTEST)
    assert failures[0].test_name == "tests.test_order.test_uses_shared_state"
    assert failures[0].seed == "4242"
    assert "fixture-token-should-not-leak" not in failures[0].stack


def test_parse_jest_log_extracts_failure_name() -> None:
    failure = parse_jest_log(FIXTURES / "jest-timezone.log")[0]
    assert failure.framework == Framework.JEST
    assert failure.test_name == "src/timezone.test.ts"
    assert failure.seed == "tz-2026"


def test_parse_cargo_log_extracts_failed_test() -> None:
    failure = parse_cargo_log(FIXTURES / "cargo-shared-temp.log")[0]
    assert failure.framework == Framework.CARGO
    assert failure.test_name == "temp::uses_clean_dir"


def test_invalid_xml_raises_parse_error(tmp_path: Path) -> None:
    bad = tmp_path / "bad.xml"
    bad.write_text("<testsuite>", encoding="utf-8")
    with pytest.raises(ParseError):
        parse_failure(bad)
