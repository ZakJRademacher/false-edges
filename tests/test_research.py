"""The v2 candidates from plans/research-plan-v2.md, each worked by hand on a made-up day."""
import importlib.util
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from optbot.config import NY
from optbot.types import Bar

spec = importlib.util.spec_from_file_location("research", Path(__file__).resolve().parents[1] / "research" / "research.py")
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)

DAY = date(2026, 12, 7)          # a normal Monday: 9:30-16:00


def at(hhmm: str) -> datetime:
    h, m = map(int, hhmm.split(":"))
    return datetime(DAY.year, DAY.month, DAY.day, h, m, tzinfo=NY)


def day_bars(**bars):
    """A full day of flat 100.00 bars; keyword t0945=(o, h, l, c) overrides the bar stamped 9:45."""
    out, t = [], at("9:30")
    while t < at("16:00"):
        o, h, l, c = bars.get(f"t{t:%H%M}", (100, 100, 100, 100))
        out.append(Bar(t, o, h, l, c, 1000))
        t += timedelta(minutes=1)
    return out


def test_m1_first_five_minutes_up_is_a_call_with_the_range_low_as_stop():
    bars = day_bars(t0930=(100, 100.2, 99.8, 100.1), t0934=(100.3, 100.6, 100.2, 100.5))
    s = rs.m1(DAY, bars)
    assert (s.direction, s.at, s.ref_price, s.target_distance, s.exit_by) == ("call", at("9:35"), 100.5, None, at("15:55"))
    assert s.stop_distance == pytest.approx(0.7)                 # 100.5 - 99.8


def test_m1_down_is_a_put_flat_is_nothing_and_a_missing_bar_is_nothing():
    s = rs.m1(DAY, day_bars(t0930=(100, 100.4, 99.9, 100), t0934=(99.9, 100, 99.5, 99.6)))
    assert s.direction == "put" and s.stop_distance == pytest.approx(0.8)   # 100.4 - 99.6
    assert rs.m1(DAY, day_bars()) is None                                   # 9:34 close == 9:30 open
    assert rs.m1(DAY, [b for b in day_bars(t0934=(100, 101, 100, 101)) if b.t != at("9:32")]) is None


def test_m1_stop_never_below_the_minimum():
    s = rs.m1(DAY, day_bars(t0934=(100, 100.01, 100, 100.01)))
    assert s.stop_distance == pytest.approx(100.01 * 0.0015)


def test_m2_is_the_v1_breakout_held_to_the_close():
    bars = day_bars(t0930=(100, 100.2, 99.8, 100), t0940=(100, 100.5, 100, 100.5))
    s = rs.m2(DAY, bars, 100.0)
    assert (s.direction, s.ref_price, s.target_distance, s.exit_by) == ("call", 100.5, None, at("15:55"))
    assert s.stop_distance == pytest.approx(0.5)                 # 100.5 - range middle 100.0
    assert rs.m2(DAY, day_bars(t0930=(100, 100.2, 99.8, 100)), 100.0) is None


def test_l1_uses_the_move_from_yesterdays_close_to_three_thirty():
    s = rs.l1(DAY, day_bars(t1529=(100.3, 100.3, 100.3, 100.3)), 100.0)     # +0.30%
    assert (s.direction, s.at, s.ref_price, s.exit_by) == ("call", at("15:30"), 100.3, at("15:55"))
    assert s.stop_distance == pytest.approx(100.3 * 0.0025)
    assert rs.l1(DAY, day_bars(t1529=(99.7, 99.7, 99.7, 99.7)), 100.0).direction == "put"
    assert rs.l1(DAY, day_bars(t1529=(100.2, 100.2, 100.2, 100.2)), 100.0) is None    # +0.20%: too small


def test_l2_needs_the_morning_and_the_three_oclock_half_hour_to_agree():
    morning = (100.5, 100.5, 100.5, 100.5)                                   # 10:00 close +0.50%
    agree = day_bars(t0959=morning, t1459=(101, 101, 101, 101), t1529=(101.2, 101.2, 101.2, 101.2))
    s = rs.l2(DAY, agree, 100.0)
    assert (s.direction, s.ref_price) == ("call", 101.2) and s.stop_distance == pytest.approx(101.2 * 0.0025)
    disagree = day_bars(t0959=morning, t1459=(101, 101, 101, 101), t1529=(100.8, 100.8, 100.8, 100.8))
    assert rs.l2(DAY, disagree, 100.0) is None
    small = day_bars(t0959=(100.2, 100.2, 100.2, 100.2), t1459=(101, 101, 101, 101), t1529=(101.2,) * 4)
    assert rs.l2(DAY, small, 100.0) is None                                  # 10:00 move only +0.20%


def test_candidates_only_see_bars_finished_by_their_entry_time():
    """A huge 15:30 bar (finishing after the late entry) must not change the late signals."""
    base = day_bars(t1529=(100.3, 100.3, 100.3, 100.3))
    peek = day_bars(t1529=(100.3, 100.3, 100.3, 100.3), t1530=(100.3, 90, 90, 90))
    assert rs.l1(DAY, base, 100.0) == rs.l1(DAY, peek, 100.0)


def test_split_dates_match_the_plan():
    assert rs.TRAIN == (date(2016, 1, 1), date(2022, 12, 31))
    assert rs.HELD_OUT == (date(2023, 1, 1), date(2026, 11, 30))
