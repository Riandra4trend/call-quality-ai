from __future__ import annotations

import json
from pathlib import Path

from callqa_shared.speech import TimeSpan, merge_spans
from callqa_shared.version import WORKSPACE_ROOT, app_version, package_version


def test_merge_spans_joins_overlaps_and_close_gaps() -> None:
    spans = [TimeSpan(5.0, 6.0), TimeSpan(1.0, 2.0), TimeSpan(1.5, 3.0), TimeSpan(3.1, 4.0)]
    assert merge_spans(spans) == [TimeSpan(1.0, 3.0), TimeSpan(3.1, 4.0), TimeSpan(5.0, 6.0)]
    assert merge_spans(spans, gap=0.2) == [TimeSpan(1.0, 4.0), TimeSpan(5.0, 6.0)]


def test_time_span_overlap_and_contains() -> None:
    span = TimeSpan(2.0, 4.0)
    assert span.overlap(TimeSpan(3.0, 9.0)) == 1.0
    assert span.overlap(TimeSpan(5.0, 6.0)) == 0.0
    assert span.contains(2.0)
    assert not span.contains(4.5)
    assert TimeSpan(3.0, 1.0).duration == 0.0


def test_version_comes_from_the_root_package_json() -> None:
    expected = json.loads((WORKSPACE_ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    assert app_version() == expected


def test_unreadable_package_json_gives_none(tmp_path: Path) -> None:
    assert package_version(tmp_path / "missing.json") is None
    broken = tmp_path / "package.json"
    broken.write_text("{not json", encoding="utf-8")
    assert package_version(broken) is None
