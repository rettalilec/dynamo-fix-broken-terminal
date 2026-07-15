import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


REPORT_PATH = Path("/app/report.json")
ACCESS_LOG_PATH = Path("/app/access.log")
EXPECTED_KEYS = {"total_requests", "unique_ips", "top_path"}
REQUEST_RE = re.compile(r'"[A-Z]+\s+(\S+)\s+HTTP/[^\"]+"')


def _load_report() -> dict[str, Any]:
    assert REPORT_PATH.is_file(), f"missing required artifact: {REPORT_PATH}"

    try:
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AssertionError(f"{REPORT_PATH} is not valid JSON: {exc}") from exc

    assert isinstance(report, dict), "report JSON must have an object at the top level"
    return report


def _expected_summary() -> dict[str, Any]:
    assert ACCESS_LOG_PATH.is_file(), f"missing input log: {ACCESS_LOG_PATH}"

    ips: set[str] = set()
    paths: Counter[str] = Counter()
    total_requests = 0

    for line_number, raw_line in enumerate(
        ACCESS_LOG_PATH.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line:
            continue

        fields = line.split()
        assert fields, f"could not parse client IP on line {line_number}"
        ips.add(fields[0])

        match = REQUEST_RE.search(line)
        assert match is not None, f"could not parse request path on line {line_number}"
        paths[match.group(1)] += 1
        total_requests += 1

    assert total_requests > 0, "input access log contains no records"
    assert paths, "input access log contains no request paths"

    most_common = paths.most_common()
    highest_count = most_common[0][1]
    winners = [path for path, count in most_common if count == highest_count]
    assert len(winners) == 1, "input access log does not have a unique top path"

    return {
        "total_requests": total_requests,
        "unique_ips": len(ips),
        "top_path": winners[0],
    }


def test_report_is_valid_json_object() -> None:
    _load_report()


def test_report_has_exact_schema() -> None:
    report = _load_report()
    assert set(report) == EXPECTED_KEYS, (
        f"report keys must be exactly {sorted(EXPECTED_KEYS)}; got {sorted(report)}"
    )


def test_report_value_types() -> None:
    report = _load_report()
    assert type(report.get("total_requests")) is int, "total_requests must be an integer"
    assert type(report.get("unique_ips")) is int, "unique_ips must be an integer"
    assert isinstance(report.get("top_path"), str), "top_path must be a string"
    assert report["top_path"], "top_path must not be empty"


def test_total_requests_matches_log() -> None:
    report = _load_report()
    expected = _expected_summary()
    assert report.get("total_requests") == expected["total_requests"]


def test_unique_ips_matches_log() -> None:
    report = _load_report()
    expected = _expected_summary()
    assert report.get("unique_ips") == expected["unique_ips"]


def test_top_path_matches_log() -> None:
    report = _load_report()
    expected = _expected_summary()
    assert report.get("top_path") == expected["top_path"]
