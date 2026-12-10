import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
spec = importlib.util.spec_from_file_location("research4", ROOT / "research" / "research4.py")
r4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r4)


def weekdays(start, end, skip=()):
    out, d = [], start
    while d <= end:
        if d.weekday() < 5 and d not in skip:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_monthly_expiry_third_friday_and_holiday():
    days = set(weekdays(date(2014, 1, 1), date(2014, 12, 31), skip={date(2014, 4, 18)}))   # Good Friday
    assert r4.monthly_expiry(2014, 1, days) == date(2014, 1, 17)
    assert r4.monthly_expiry(2014, 4, days) == date(2014, 4, 17)          # Thursday before Good Friday


def test_schedule_enters_after_expiry_and_exits_next_expiry():
    rows = [{"day": d, "close": 100.0} for d in weekdays(date(2001, 1, 1), date(2001, 4, 30))]
    sched = r4.schedule(rows)
    days = [r["day"] for r in rows]
    assert (days[sched[0][0]], days[sched[0][1]]) == (date(2001, 1, 22), date(2001, 2, 16))
    assert (days[sched[1][0]], days[sched[1][1]]) == (date(2001, 2, 19), date(2001, 3, 16))
    assert all(b < c for (_, b), (c, _) in zip(sched, sched[1:]))           # one trade at a time


def test_outcome_by_hand():
    # sell 100 put at 2.00, buy 95 put at 0.80: credit 120, entry costs 5 + 5, 1R = 500 - 120 + 10 = 390
    above = r4.outcome(100, 95, 2.00, 0.80, 110.0)
    assert above["credit"] == pytest.approx(120) and above["risk"] == pytest.approx(390)
    assert above["pnl"] == pytest.approx(110) and above["r"] == pytest.approx(110 / 390)
    between = r4.outcome(100, 95, 2.00, 0.80, 97.0)                      # short leg 3 in the money: cost 5
    assert between["pnl"] == pytest.approx(120 - 300 - 10 - 5)
    below = r4.outcome(100, 95, 2.00, 0.80, 50.0)                        # both legs in: 1.5% of 5000 and 4500
    assert below["pnl"] == pytest.approx(120 - 500 - 10 - 75 - 67.5)


def test_costs_scale_and_percentage():
    big = r4.outcome(100, 95, 10.00, 6.00, 110.0)                        # 1.5% of 1000 and 600
    assert big["costs"] == pytest.approx(15 + 9)
    assert r4.outcome(100, 95, 10.00, 6.00, 110.0, scale=2)["costs"] == pytest.approx(48)


def test_strikes_by_delta_and_never_equal():
    ks, kl = r4.strikes(600, 32 / 365, 0.20, 0.04, 0.006, 0.30, 0.15)
    assert 560 < kl < ks < 600 and ks == round(ks)
    ks, kl = r4.strikes(20, 32 / 365, 0.10, 0.0, 0.0, 0.20, 0.10)       # tiny price: rounding would merge them
    assert kl < ks


def test_trade_prices_both_legs_with_one_volatility():
    t = r4.trade(600, 610, 32 / 365, 0.20, 0.04, 0.006, 0.30, 0.15)
    assert t["credit"] > 0 and t["pnl"] == pytest.approx(t["credit"] - t["costs"])   # expires worthless
    assert t["r"] == pytest.approx(t["pnl"] / t["risk"])


def test_periods():
    assert r4.SCORE == (date(2001, 2, 1), date(2015, 12, 31))
    assert r4.CONFIRM == (date(2016, 1, 1), date(2024, 12, 31))
