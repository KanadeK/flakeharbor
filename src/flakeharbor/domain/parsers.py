from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from flakeharbor.domain.models import FailureSignal, Framework
from flakeharbor.domain.privacy import sanitize_text

SEED_RE = re.compile(r"(?i)(?:seed|randomly-seed|PYTHONHASHSEED|--seed)[=: ]+([A-Za-z0-9_.-]+)")
PYTEST_NODE_RE = re.compile(r"(?P<node>[\w./\\-]+\.py::[\w\[\].:-]+)")
JEST_FAIL_RE = re.compile(r"^\s*(?:FAIL|●)\s+(?P<name>.+)$", re.MULTILINE)
CARGO_FAIL_RE = re.compile(r"---- (?P<name>.+) stdout ----|test (?P<test>[\w:]+) \.\.\. FAILED")


class ParseError(ValueError):
    pass


def _seed_from_text(text: str) -> str | None:
    match = SEED_RE.search(text)
    return match.group(1) if match else None


def parse_junit(path: Path, framework: Framework) -> list[FailureSignal]:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        raise ParseError(f"invalid JUnit XML: {path}") from exc
    failures: list[FailureSignal] = []
    for case in root.iter("testcase"):
        failure_node = next(
            (child for child in list(case) if child.tag in {"failure", "error"}), None
        )
        if failure_node is None:
            continue
        classname = case.attrib.get("classname", "")
        name = case.attrib.get("name", "unknown")
        test_name = f"{classname}.{name}".strip(".")
        raw = "\n".join(
            part
            for part in [
                failure_node.attrib.get("message", ""),
                failure_node.text or "",
                case.findtext("system-out") or "",
            ]
            if part
        )
        failures.append(
            FailureSignal(
                framework=framework,
                test_name=test_name,
                file=case.attrib.get("file"),
                message=sanitize_text(failure_node.attrib.get("message", "test failed")),
                stack=sanitize_text(raw),
                seed=_seed_from_text(raw),
            )
        )
    if not failures:
        raise ParseError(f"no failing testcase found in {path}")
    return failures


def parse_pytest_log(path: Path) -> list[FailureSignal]:
    text = path.read_text(encoding="utf-8")
    seed = _seed_from_text(text)
    nodes = PYTEST_NODE_RE.findall(text)
    failed = nodes[-1] if nodes else "unknown_pytest_failure"
    return [
        FailureSignal(
            framework=Framework.PYTEST,
            test_name=failed,
            file=failed.split("::", 1)[0] if "::" in failed else None,
            message="pytest failure",
            stack=sanitize_text(text),
            seed=seed,
            order=nodes,
        )
    ]


def parse_jest_log(path: Path) -> list[FailureSignal]:
    text = path.read_text(encoding="utf-8")
    seed = _seed_from_text(text)
    names = [match.group("name").strip() for match in JEST_FAIL_RE.finditer(text)]
    return [
        FailureSignal(
            framework=Framework.JEST,
            test_name=names[0] if names else "unknown_jest_failure",
            message="jest failure",
            stack=sanitize_text(text),
            seed=seed,
            order=names,
        )
    ]


def parse_cargo_log(path: Path) -> list[FailureSignal]:
    text = path.read_text(encoding="utf-8")
    failures = [
        (match.group("name") or match.group("test") or "unknown_cargo_failure").strip()
        for match in CARGO_FAIL_RE.finditer(text)
    ]
    return [
        FailureSignal(
            framework=Framework.CARGO,
            test_name=failures[0] if failures else "unknown_cargo_failure",
            message="cargo test failure",
            stack=sanitize_text(text),
            seed=_seed_from_text(text),
            order=failures,
        )
    ]


def parse_failure(path: Path, framework: Framework | None = None) -> list[FailureSignal]:
    suffix = path.suffix.lower()
    guessed = framework
    if guessed is None:
        if suffix == ".xml":
            guessed = Framework.PYTEST
        elif "cargo" in path.name:
            guessed = Framework.CARGO
        elif "jest" in path.name:
            guessed = Framework.JEST
        else:
            guessed = Framework.PYTEST
    if suffix == ".xml":
        return parse_junit(path, guessed)
    if guessed == Framework.CARGO:
        return parse_cargo_log(path)
    if guessed == Framework.JEST:
        return parse_jest_log(path)
    return parse_pytest_log(path)
