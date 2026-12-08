"""The replay's day logic, on the scripted days from the trader tests. No network."""
import importlib.util
from datetime import date, datetime, time
from pathlib import Path

from optbot.config import NY
from optbot.types import Signal, Skip
from tests.test_trader import FLAT, TREND_UP, bars_for

spec = importlib.util.spec_from_file_location("replay", Path(__file__).resolve().parents[1] / "scripts" / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)

MON = date(2026, 12, 7)


def test_trend_day_gives_both_signals_at_the_times_the_bot_would_see_them():
    r = replay.replay_day(MON, bars_for(MON, TREND_UP), prev_close=605.0)
    m, late = r["morning"], r["late"]
    assert isinstance(m, Signal) and m.direction == "call"
    assert m.at == datetime(2026, 12, 7, 9, 41, tzinfo=NY)          # the 9:40 bar is complete at 9:41
    assert isinstance(late, Signal) and late.at == datetime(2026, 12, 7, 15, 30, tzinfo=NY)
    assert late.ref_price == 612.0                                   # last bar complete by 15:30


def test_flat_day_gives_a_skip_reason_for_each_setup():
    r = replay.replay_day(MON, bars_for(MON, FLAT), prev_close=605.0)
    assert r["morning"] == Skip("morning", datetime(2026, 12, 7, 10, 30, tzinfo=NY), "no breakout by 10:30")
    assert isinstance(r["late"], Skip) and r["late"].reason.startswith("move 0.03%")


def test_missing_previous_close_is_a_skip():
    assert replay.replay_day(MON, bars_for(MON, FLAT), prev_close=None)["late"].reason == "no previous close"


def test_half_day_late_setup_uses_the_early_close():
    day = date(2026, 11, 27)
    r = replay.replay_day(day, bars_for(day, {"09:30": 611.0}), prev_close=605.0)
    assert r["late"].at.time() == time(12, 30)


def test_only_days_with_real_bars_and_a_real_previous_close_count():
    d = [date(2026, 10, 22), date(2026, 10, 23), date(2026, 10, 26), date(2026, 10, 27)]
    bars = {d[0]: [], d[1]: [], d[2]: bars_for(d[2], FLAT), d[3]: bars_for(d[3], FLAT)}
    assert replay.usable_days(d, bars) == [d[3]]


def test_summary_counts_signals_per_day_and_skip_reasons():
    results = {MON: replay.replay_day(MON, bars_for(MON, TREND_UP), 605.0),
               date(2026, 12, 8): replay.replay_day(date(2026, 12, 8), bars_for(date(2026, 12, 8), FLAT), 605.0)}
    s = replay.summarise(results)
    assert s["days"] == 2 and s["signals"] == {"morning": 1, "late": 1} and s["per_day"] == 1.0
    assert s["skips"]["no breakout by 10:30"] == 1
