"""A fresh run of the scorecard equals the committed results (skipped until the data is downloaded)."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
sys.path.insert(0, str(ROOT / "tools"))

import download_data as dd  # noqa: E402

COMMITTED = ROOT / "results" / "scorecard.json"
HAVE_DATA = all(p.exists() for p in dd.daily_files() + dd.minute_files())


def _diffs(a, b, path="$"):
    if isinstance(a, dict) and isinstance(b, dict):
        keys = (set(a) | set(b)) - {"generated"}
        return [d for k in sorted(keys) for d in _diffs(a.get(k), b.get(k), f"{path}.{k}")]
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: {len(a)} items vs {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in _diffs(x, y, f"{path}[{i}]")]
    if isinstance(a, float) and isinstance(b, (int, float)):
        return [] if math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12) else [f"{path}: {a} vs {b}"]
    return [] if a == b else [f"{path}: {a!r} vs {b!r}"]


@pytest.mark.skipif(not HAVE_DATA, reason="run tools/download_data.py --all first")
def test_fresh_scorecard_matches_the_committed_results():
    import scorecard
    assert _diffs(scorecard.build(), json.loads(COMMITTED.read_text(encoding="utf-8"))) == []


def test_diff_helper_ignores_the_run_date_and_float_noise():
    a = {"generated": "2026-12-10", "x": [1.0, {"y": 0.1 + 0.2}]}
    b = {"generated": "2027-01-01", "x": [1.0, {"y": 0.3}]}
    assert _diffs(a, b) == []
    assert _diffs({"x": 1.0}, {"x": 1.001}) == ["$.x: 1.0 vs 1.001"]


def test_committed_headline_counts():
    s = json.loads(COMMITTED.read_text(encoding="utf-8"))
    assert s["counts"]["scored"] == len(s["rules"]) == 14
    assert s["counts"]["tested"] == 17
    assert s["counts"]["trades_scored"] == sum(r["at"]["1"]["n"] for r in s["rules"])
    assert all(r["period"][1] <= "2024-12-31" for r in s["rules"])


def test_no_rule_has_a_range_above_zero_at_any_cost():
    """The page's headline claim, checked against the committed numbers."""
    s = json.loads(COMMITTED.read_text(encoding="utf-8"))
    assert all(v["low"] <= 0 for r in s["rules"] for v in r["at"].values())
