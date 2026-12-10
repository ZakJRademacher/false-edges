import importlib.util
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
spec = importlib.util.spec_from_file_location("research5", ROOT / "research" / "research5.py")
r5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r5)

CURVE = {30: 0.20, 93: 0.25, 182: 0.30}


def test_vol_at_the_index_points():
    for days, v in CURVE.items():
        assert r5.vol_for(days, CURVE) == pytest.approx(v)


def test_vol_between_points_interpolates_total_variance():
    # halfway in time between 30 and 93 days: w = (0.04*30 + 0.0625*93)/2 / 365 ... by hand
    w30, w93 = 0.20 ** 2 * 30 / 365, 0.25 ** 2 * 93 / 365
    t = 61.5 / 365
    expect = math.sqrt(((w30 + w93) / 2) / t)
    assert r5.vol_for(61.5, CURVE) == pytest.approx(expect)


def test_vol_below_30_days_is_the_30_day_value():
    assert r5.vol_for(12, CURVE) == pytest.approx(0.20)


def weekdays(start, end):
    out, d = [], start
    while d <= end:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_expiries():
    rows = [{"day": d, "close": 100.0} for d in weekdays(date(2010, 1, 1), date(2010, 6, 30))]
    sched = r5.schedule(rows)
    days = [r["day"] for r in rows]
    i, j, long_exp = sched[0]
    assert (days[i], days[j], long_exp) == (date(2010, 1, 18), date(2010, 2, 19), date(2010, 4, 16))
    _, j, lx = sched[-1]
    assert days[j] == date(2010, 6, 18) and lx == date(2010, 8, 20)    # long leg past the data: third Friday


def test_outcome_by_hand():
    # short put sold 2.00, long put bought 3.00: debit 100, entry costs 5 + 5 (1.5% is under $5) -> 1R = 110
    # short expires 2 in the money (cost 5); long sold at 3.30 (cost 5)
    t = r5.outcome(k=100, short_in=2.00, long_in=3.00, s_exp=98, long_out=3.30)
    assert t["debit"] == pytest.approx(100) and t["risk"] == pytest.approx(110)
    assert t["pnl"] == pytest.approx((330 - 300) - (200 - 200) - 10 - 5 - 5)
    assert t["r"] == pytest.approx(t["pnl"] / 110)
    otm = r5.outcome(k=100, short_in=2.00, long_in=3.00, s_exp=105, long_out=2.00)
    assert otm["costs"] == pytest.approx(15)                    # short expired worthless: no cost
    big = r5.outcome(k=600, short_in=10.00, long_in=20.00, s_exp=610, long_out=18.00)
    assert big["costs"] == pytest.approx(15 + 30 + 27)          # 1.5% of 1000, 2000, then 1800


def test_contango_filter():
    assert r5.takes("C1", vix=30, vix3m=25) and r5.takes("C1", vix=20, vix3m=25)
    assert r5.takes("C2", vix=20, vix3m=25) and not r5.takes("C2", vix=30, vix3m=25)


def test_period():
    assert r5.PERIOD == (date(2009, 10, 1), date(2024, 12, 31)) and r5.SPLIT == 2016


def test_curves_refuse_days_before_the_3_month_index(monkeypatch):
    starts = {"VIX": date(1990, 1, 2), "VIX3M": date(2009, 9, 18), "VIX6M": date(2008, 1, 2)}
    fake = {n: {d: 20.0 for d in (s, date(2009, 9, 30), date(2009, 10, 1)) if d >= s} for n, s in starts.items()}
    monkeypatch.setattr(r5.dh, "load_series", lambda name: fake[name])      # no network, no cache
    with pytest.raises(SystemExit):
        r5.load_curves([date(2005, 1, 3)])
    c = r5.load_curves([date(2009, 10, 1)])
    assert set(c[date(2009, 10, 1)]) == {30, 93, 182}
