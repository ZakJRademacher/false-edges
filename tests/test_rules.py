from datetime import date, datetime

import pytest

from optbot.config import NY
from optbot.rules import late_signal, morning_signal
from optbot.types import Bar, Signal, Skip

DAY = date(2026, 12, 7)          # a regular Monday
HALF_DAY = date(2026, 12, 24)    # closes 13:00


def at(h, m, day=DAY):
    return datetime(day.year, day.month, day.day, h, m, tzinfo=NY)


def bar(h, m, o, hi, lo, c, v=1000, day=DAY):
    return Bar(at(h, m, day), o, hi, lo, c, v)


def opening_range():
    """9:30-9:34: high 611.95, low 609.80, mid 610.875."""
    return [bar(9, 30, 610.5, 611.20, 609.80, 611.0),
            bar(9, 31, 611.0, 611.95, 610.70, 611.5),
            bar(9, 32, 611.5, 611.60, 610.40, 610.6),
            bar(9, 33, 610.6, 611.10, 610.20, 610.9),
            bar(9, 34, 610.9, 611.40, 610.50, 611.2)]


def quiet(h, m):
    """A bar that stays inside the range."""
    return bar(h, m, 611.0, 611.5, 610.5, 611.0)


# ---- morning breakout -------------------------------------------------------

def test_nothing_before_range_complete():
    assert morning_signal(opening_range()[:3], at(9, 33)) is None


def test_breakout_up_gives_call():
    bars = opening_range() + [quiet(9, m) for m in range(35, 41)] + [bar(9, 41, 611.5, 612.20, 611.4, 612.10, 2100)]
    s = morning_signal(bars, at(9, 42))
    assert isinstance(s, Signal)
    assert (s.setup, s.direction) == ("morning", "call")
    assert s.ref_price == pytest.approx(612.10)
    assert s.stop_distance == pytest.approx(612.10 - 610.875)
    assert s.target_distance == pytest.approx(2 * (612.10 - 610.875))
    assert s.exit_by == at(11, 30)
    assert s.facts["range_high"] == pytest.approx(611.95)
    assert s.facts["range_low"] == pytest.approx(609.80)


def test_breakout_down_gives_put():
    bars = opening_range() + [quiet(9, m) for m in range(35, 41)] + [bar(9, 41, 610.0, 610.1, 609.4, 609.50)]
    s = morning_signal(bars, at(9, 42))
    assert (s.direction, s.ref_price) == ("put", pytest.approx(609.50))
    assert s.stop_distance == pytest.approx(610.875 - 609.50)


def test_wick_without_close_is_not_breakout():
    bars = opening_range() + [bar(9, 35, 611.5, 612.50, 611.4, 611.90)]
    assert morning_signal(bars, at(9, 36)) is None


def test_only_first_breakout_counts():
    bars = (opening_range() + [quiet(9, 35), quiet(9, 36), quiet(9, 37), bar(9, 38, 610.0, 610.1, 609.5, 609.60)]
            + [quiet(9, 39), quiet(9, 40), bar(9, 41, 611.5, 612.2, 611.4, 612.10)])
    s = morning_signal(bars, at(9, 42))
    assert (s.direction, s.ref_price) == ("put", pytest.approx(609.60))


def test_no_breakout_by_cutoff_skips():
    bars = opening_range() + [quiet(h, m) for h, m in [(9, mm) for mm in range(35, 60)] + [(10, mm) for mm in range(30)]]
    assert morning_signal(bars, at(10, 29)) is None
    s = morning_signal(bars, at(10, 30))
    assert isinstance(s, Skip) and s.reason == "no breakout by 10:30"


def test_missing_range_bar_skips():
    bars = [b for b in opening_range() if b.t != at(9, 32)] + [quiet(9, 35)]
    s = morning_signal(bars, at(9, 36))
    assert isinstance(s, Skip) and s.reason == "range incomplete"


def test_narrow_range_uses_min_stop():
    narrow = [bar(9, m, 610.1, 610.20, 610.00, 610.1) for m in range(30, 35)]
    s = morning_signal(narrow + [bar(9, 35, 610.1, 610.4, 610.1, 610.30)], at(9, 36))
    assert s.stop_distance == pytest.approx(610.30 * 0.0015)


# ---- late-day follow-through -------------------------------------------------

def test_late_nothing_before_entry_time():
    bars = [bar(9, 59, 601, 602, 601, 602.0), bar(15, 28, 603, 603, 603, 603.0)]
    assert late_signal(600.0, bars, at(15, 29)) is None


def test_late_up_move_gives_call():
    bars = [bar(9, 59, 601, 602, 601, 602.0), bar(15, 29, 603, 603, 603, 603.0)]
    s = late_signal(600.0, bars, at(15, 30))
    assert isinstance(s, Signal)
    assert (s.setup, s.direction) == ("late", "call")
    assert s.ref_price == pytest.approx(603.0)
    assert s.stop_distance == pytest.approx(603.0 * 0.0025)
    assert s.target_distance is None
    assert s.exit_by == at(15, 55)
    assert s.facts["morning_return"] == pytest.approx(602 / 600 - 1)


def test_late_down_move_gives_put():
    bars = [bar(9, 59, 598, 598, 597, 597.0), bar(15, 29, 596, 596, 596, 596.0)]
    assert late_signal(600.0, bars, at(15, 30)).direction == "put"


def test_late_small_move_skips():
    bars = [bar(9, 59, 600, 601, 600, 600.6), bar(15, 29, 601, 601, 601, 601.0)]
    s = late_signal(600.0, bars, at(15, 30))
    assert isinstance(s, Skip) and s.reason == "move 0.10% below 0.25%"


def test_late_missing_10am_bar_skips():
    s = late_signal(600.0, [bar(15, 29, 601, 601, 601, 601.0)], at(15, 30))
    assert isinstance(s, Skip) and s.reason == "no 10:00 price"


def test_late_half_day_times():
    bars = [bar(9, 59, 601, 602, 601, 602.0, day=HALF_DAY), bar(12, 29, 603, 603, 603, 603.0, day=HALF_DAY)]
    assert late_signal(600.0, bars, at(12, 29, HALF_DAY)) is None
    s = late_signal(600.0, bars, at(12, 30, HALF_DAY))
    assert s.at == at(12, 30, HALF_DAY)
    assert s.exit_by == at(12, 55, HALF_DAY)
