"""The replay's day logic, on the scripted days from the trader tests. No network."""
import importlib.util
from datetime import date, datetime, time
from pathlib import Path

from optbot.config import NY
from optbot.types import Signal, Skip
from tests.market_paths import FLAT, TREND_UP, bars_for

spec = importlib.util.spec_from_file_location("replay", Path(__file__).resolve().parents[1] / "research" / "replay.py")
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


# ---- playing a signal to its exit, worked by hand -----------------------------------------------
from datetime import timedelta  # noqa: E402

import pytest  # noqa: E402

from optbot.types import Bar  # noqa: E402

T0 = datetime(2026, 12, 7, 9, 41, tzinfo=NY)


def sig(direction="call", ref=100.0, stop=1.0, target=2.0, exit_by=None):
    return Signal("morning", direction, T0, ref, stop, target, exit_by or T0 + timedelta(minutes=10), {})


def path(*ohlc, start=T0):
    """Bars from the entry minute on: each item is (open, high, low, close)."""
    return [Bar(start + timedelta(minutes=i), o, h, l, c, 1000) for i, (o, h, l, c) in enumerate(ohlc)]


def test_target_hit_is_plus_two_r():
    bars = path((100, 100.4, 99.5, 100.2), (100.2, 102.1, 100.1, 101.9))
    assert replay.play_out(sig(), bars) == ("target", T0 + timedelta(minutes=1), pytest.approx(2.0))


def test_stop_hit_is_minus_one_r():
    assert replay.play_out(sig(), path((100, 100.3, 98.9, 99.2)))[::2] == ("stop", pytest.approx(-1.0))


def test_stop_and_target_in_the_same_bar_counts_as_the_stop():
    assert replay.play_out(sig(), path((100, 102.5, 98.5, 101)))[0] == "stop"


def test_a_bar_opening_past_the_stop_exits_at_its_open():
    bars = path((100, 100.2, 99.8, 100), (98.5, 98.9, 98.2, 98.6))
    assert replay.play_out(sig(), bars)[::2] == ("stop", pytest.approx(-1.5))


def test_no_hit_exits_at_the_last_close_before_exit_time():
    bars = path(*[(100, 100.6, 99.6, 100.5)] * 12)           # 9:41 .. 9:52; exit by 9:51
    reason, when, r = replay.play_out(sig(), bars)
    assert (reason, when, r) == ("time", T0 + timedelta(minutes=10), pytest.approx(0.5))


def test_put_mirrors_the_call():
    assert replay.play_out(sig("put"), path((100, 101.2, 99.9, 101)))[::2] == ("stop", pytest.approx(-1.0))
    assert replay.play_out(sig("put"), path((100, 100.1, 97.9, 98)))[::2] == ("target", pytest.approx(2.0))


def test_no_target_runs_to_time():
    bars = path(*[(100, 105, 99.5, 104)] * 12)
    assert replay.play_out(sig(target=None), bars)[::2] == ("time", pytest.approx(4.0))


# option estimate: delta sized for $50 risk, $0.04 spread (= $4 a contract), the bot's planned_risk formula
def test_option_estimate_sizes_delta_for_fifty_dollars():
    # stop $1.00: delta = (50 - 4) / 100 = 0.46; risk = 0.46 * 1.00 * 100 + 4 = $50
    est = replay.option_estimate(stop_distance=1.0, r_qqq=2.0)
    assert est["delta"] == pytest.approx(0.46) and est["risk"] == pytest.approx(50.0)
    # target: (0.46 * 2.00 * 100 - 4) / 50 = (92 - 4) / 50 = 1.76R
    assert est["r"] == pytest.approx(1.76)
    assert replay.option_estimate(stop_distance=1.0, r_qqq=-1.0)["r"] == pytest.approx(-1.0)


def test_option_estimate_floors_delta_and_skips_above_ninety():
    # stop $2.25: 46 / 225 = 0.20 -> floor 0.30; risk = 0.30 * 225 + 4 = $71.50
    assert replay.option_estimate(stop_distance=2.25, r_qqq=0.0)["risk"] == pytest.approx(71.5)
    # stop $3.00: 0.30 * 300 + 4 = $94 -> above $90: the bot would skip it
    assert replay.option_estimate(stop_distance=3.0, r_qqq=0.0) is None
