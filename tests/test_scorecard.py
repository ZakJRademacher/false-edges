import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))

import research2 as r2  # noqa: E402
import scorecard as sc  # noqa: E402
from optbot import config as c  # noqa: E402


def test_bot_sizing_constants_used_in_hand_examples():
    assert (c.R_TARGET, c.DELTA_MIN, c.DELTA_MAX, c.R_MAX) == (50, 0.30, 0.55, 90)
    assert (r2.SPREAD_INTRADAY, r2.DECAY_PER_30) == (4.0, 4.0)


def test_intraday_at_full_cost_matches_round_2():
    for args in [(1.0, 1.0, 30, 600), (0.8, -1.0, 95, 300), (2.0, 2.0, 10, 450), (0.5, 0.3, 200, 600)]:
        want = r2.intraday_estimate(*args)
        got = sc.intraday_r(*args, k=1.0)
        assert (want is None) == (got is None)
        if want:
            assert got == pytest.approx(want["r"])


def test_intraday_hand_worked():
    # stop $1, QQQ moved +1R, 30 minutes at $600: delta (50-4)/100 = 0.46, decay $4
    assert sc.intraday_r(1.0, 1.0, 30, 600, k=1.0) == pytest.approx((46 - 4 - 4) / 50)
    assert sc.intraday_r(1.0, 1.0, 30, 600, k=0.0) == pytest.approx((46 - 4) / 46)    # decay stays, no spread
    assert sc.intraday_r(1.0, 1.0, 30, 600, k=2.0) == pytest.approx((46 - 8 - 4) / 54)
    # stop $0.40: delta capped at 0.55, risk 0.55 * 40 + 4 = $26; QQQ -1R loses 22 + 4 + 4
    assert sc.intraday_r(0.4, -1.0, 30, 600, k=1.0) == pytest.approx(-30 / 26)


def test_intraday_skip_uses_the_bot_sizing_not_the_slider():
    # stop $3: even 0.30 delta risks 0.30*300 + 4 = $94 > $90, so the bot skips at every cost level
    assert sc.intraday_r(3.0, 1.0, 30, 600, k=0.0) is None
    assert sc.intraday_r(3.0, 1.0, 30, 600, k=1.0) is None


def test_summary_uses_1_96():
    s = sc.summary([1.0, 2.0, 3.0, 4.0])
    # mean 2.5, sd 1.29099, half = 1.96 * 1.29099 / 2 = 1.26517
    assert s["n"] == 4 and s["mean"] == pytest.approx(2.5)
    assert s["low"] == pytest.approx(2.5 - 1.265171, abs=1e-5)
    assert s["high"] == pytest.approx(2.5 + 1.265171, abs=1e-5)
    assert s["won"] == pytest.approx(1.0)


def test_swing_vxn_no_move_no_time_no_spread_is_flat():
    t = sc.swing_vxn(600.0, 600.0, 0, 0.25, 0.25, 0.04, 0.04, 0.006, 0.006, spread=0.0)
    assert t["r"] == pytest.approx(0.0, abs=1e-12)


def test_swing_vxn_spread_is_charged_once_and_in_the_risk():
    t0 = sc.swing_vxn(600.0, 606.0, 3, 0.25, 0.24, 0.04, 0.04, 0.006, 0.006, spread=0.0)
    t1 = sc.swing_vxn(600.0, 606.0, 3, 0.25, 0.24, 0.04, 0.04, 0.006, 0.006, spread=10.0)
    assert t1["premium"] == pytest.approx(t0["premium"])
    assert t1["r"] == pytest.approx((t0["pnl"] - 10) / (t0["premium"] + 10))


def test_periods_never_reach_the_sealed_block():
    for rule in sc.RULE_INFO.values():
        assert rule["period"][1] <= date(2024, 12, 31)


def test_multipliers_include_zero_and_the_assumed_cost():
    assert 0.0 in sc.MULTIPLIERS and 1.0 in sc.MULTIPLIERS and sc.MULTIPLIERS == tuple(sorted(sc.MULTIPLIERS))
