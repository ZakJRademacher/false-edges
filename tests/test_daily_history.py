import importlib.util
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("daily_history", ROOT / "research" / "daily_history.py")
dh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dh)

# 2001-02-01 and 2001-02-02, 9:30 New York (14:30 UTC); the third day has a null close
TS = [981037800, 981124200, 981383400]


def yahoo(closes):
    return {"chart": {"result": [{
        "timestamp": TS,
        "indicators": {"quote": [{"open": [1, 2, 3], "high": [2, 3, 4], "low": [0.5, 1.5, 2.5], "close": closes}]},
        "events": {"dividends": {"981124200": {"amount": 0.25, "date": 981124200}}},
    }]}}


def test_parse_yahoo_drops_null_closes_and_reads_dividends():
    rows, divs, dropped = dh.parse_yahoo(yahoo([1.5, 2.5, None]))
    assert [r["day"] for r in rows] == [date(2001, 2, 1), date(2001, 2, 2)]
    assert rows[1] == {"day": date(2001, 2, 2), "open": 2, "high": 3, "low": 1.5, "close": 2.5}
    assert dropped == 1
    assert divs == {date(2001, 2, 2): 0.25}


def test_parse_yahoo_never_keeps_sealed_days():
    body = yahoo([1.5, 2.5, 3.5])
    body["chart"]["result"][0]["timestamp"][2] = 1736173800      # 2025-01-06
    rows, _, _ = dh.parse_yahoo(body)
    assert all(r["day"] <= dh.LIMIT for r in rows)


def test_parse_cboe():
    text = "DATE,OPEN,HIGH,LOW,CLOSE\n01/02/1990,17.24,17.24,17.24,17.24\n01/03/2025,1,1,1,9\n"
    assert dh.parse_cboe(text) == {date(1990, 1, 2): 17.24}


def test_align_carries_the_last_value_and_counts_gaps():
    days = [date(2001, 2, 1), date(2001, 2, 2), date(2001, 2, 5)]
    out, filled = dh.align(days, {date(2001, 1, 31): 30.0, date(2001, 2, 2): 32.0})
    assert out == {days[0]: 30.0, days[1]: 32.0, days[2]: 32.0}
    assert filled == 2


def test_trailing_yield():
    divs = {date(2000, 3, 1): 1.0, date(2000, 9, 1): 1.0, date(1999, 1, 1): 5.0}
    assert dh.trailing_yield(divs, date(2000, 12, 1), 100.0) == 0.02
