import importlib.util
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
spec = importlib.util.spec_from_file_location("screen", ROOT / "research" / "screen_putspread.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def test_strikes_just_below_spot():
    assert sc.strikes(500.40) == (500.0, 499.0)
    assert sc.strikes(500.00) == (499.0, 498.0)          # strictly below


def test_expiry_seven_days_or_next_trading_day():
    trading = {date(2024, 3, 13), date(2024, 3, 14), date(2024, 3, 15), date(2024, 3, 18)}
    assert sc.expiry(date(2024, 3, 6), trading) == date(2024, 3, 13)
    assert sc.expiry(date(2024, 3, 8), {date(2024, 3, 18)}) == date(2024, 3, 18)   # 15th closed in this set


def bar(hh, mm, c):
    t = datetime(2024, 3, 6, hh, mm, tzinfo=sc.NY).astimezone(sc.UTC)
    return {"t": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "c": c}


def test_price_in_window_takes_the_last_bar_ending_by_the_cutoff():
    bars = [bar(9, 29, 1.0), bar(9, 31, 2.0), bar(9, 44, 3.0), bar(9, 45, 4.0)]
    assert sc.price_in(bars, date(2024, 3, 6), (9, 30), (9, 45)) == 3.0      # the 9:45 bar ends 9:46
    assert sc.price_in(bars[:1], date(2024, 3, 6), (9, 30), (9, 45)) is None   # before the window


def test_outcome_by_hand():
    # credit 0.40 in, buy back at 0.25: gross +15; base costs 4 x 5 = 20 -> -5; 1R = 100 - 40 + 10 = 70
    t = sc.outcome(0.60, 0.20, 0.35, 0.10, cost=5)
    assert t["gross"] == pytest.approx(15) and t["pnl"] == pytest.approx(-5)
    assert t["risk"] == pytest.approx(70) and t["r"] == pytest.approx(-5 / 70)


def test_signal_days():
    rows = [{"day": date(2024, 3, d), "high": 10, "low": 0, "close": c} for d, c in ((4, 1), (5, 5), (6, 1.9), (7, 9))]
    assert sc.signal_days(rows) == [date(2024, 3, 4), date(2024, 3, 6)]


def test_verdict():
    good = [{"day": date(2024, m, 1), "pnl": 3.0, "gross": 23.0} for m in (3, 4, 5, 8, 9, 10)] * 6
    control = [{"day": date(2024, 3, 1), "pnl": -10.0, "gross": 10.0}] * 50
    assert sc.verdict(good, control)[0] is True
    assert sc.verdict(good[:29], control)[0] is False
    assert sc.verdict(good, [{"day": date(2024, 3, 1), "gross": 30.0, "pnl": 10}])[0] is False
    late_loss = [dict(t, pnl=-1.0) if t["day"].month >= 8 else t for t in good]
    assert sc.verdict(late_loss, control)[0] is False
