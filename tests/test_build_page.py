import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_page  # noqa: E402


def test_page_is_self_contained_and_reads_the_committed_numbers():
    page = build_page.build()
    card = json.loads((ROOT / "results" / "scorecard.json").read_text(encoding="utf-8"))
    assert "{{" not in page
    assert not re.search(r'<(script|link|img|iframe)[^>]+(src|href)="https?:', page)   # nothing loaded from outside
    assert f"{card['counts']['trades_scored']:,}" in page and f">{card['counts']['tested']}<" in page
    embedded = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1))
    assert embedded["rules"] == card["rules"]


def test_every_round_links_its_plan_and_commits():
    page = build_page.build()
    for _, path, _ in build_page.ROUNDS:
        assert f"/blob/main/{path}" in page
    assert page.count('/commit/') >= 2 * (len(build_page.ROUNDS) - 1) + 1
