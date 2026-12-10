import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import download_data as dd  # noqa: E402


def _yahoo(price_now: float) -> dict:
    return {"chart": {"result": [{
        "meta": {"regularMarketPrice": price_now},
        "timestamp": [946909800, 1735828200],                      # 2000-01-03 and 2025-01-02 (sealed)
        "indicators": {"quote": [{"open": [1.0, 9.0], "high": [2.0, 9.0], "low": [0.5, 9.0], "close": [1.5, 9.0]}]},
        "events": {"dividends": {"1": {"amount": 0.25, "date": 946909800}}}}]}}


def test_live_fields_and_sealed_days_do_not_change_the_fingerprint(tmp_path):
    d = tmp_path / "daily"
    d.mkdir()
    a, b = d / "A.json", d / "B.json"
    a.write_text(json.dumps(_yahoo(500.0)))
    b.write_text(json.dumps(_yahoo(612.3)))
    assert dd.canonical(a) == b"2000-01-03,1.0000,2.0000,0.5000,1.5000\ndividend,2000-01-03,0.250000\n"
    assert dd.sha256(a) == dd.sha256(b)


def test_a_changed_history_changes_the_fingerprint(tmp_path):
    d = tmp_path / "daily"
    d.mkdir()
    body = _yahoo(500.0)
    (d / "A.json").write_text(json.dumps(body))
    body["chart"]["result"][0]["indicators"]["quote"][0]["close"][0] = 1.51
    (d / "B.json").write_text(json.dumps(body))
    assert dd.sha256(d / "A.json") != dd.sha256(d / "B.json")


def test_cboe_and_bar_files(tmp_path):
    d = tmp_path / "daily"
    d.mkdir()
    (d / "VIX.csv").write_text("DATE,OPEN,HIGH,LOW,CLOSE\n01/02/1990,17,17,17,17.24\n01/02/2025,1,1,1,99\n")
    assert dd.canonical(d / "VIX.csv") == b"1990-01-02,17.2400\n"
    (tmp_path / "x.json").write_text('{"b": [1, 2], "a": 1}')
    assert dd.canonical(tmp_path / "x.json") == b'{"a":1,"b":[1,2]}'


def test_checksum_file_covers_every_source():
    c = json.loads((ROOT / "data" / "checksums.json").read_text(encoding="utf-8"))
    assert c["limit"] == "2024-12-31"
    assert (len(c["daily"]), len(c["minute"]), len(c["options"])) == (8, 432, 440)
