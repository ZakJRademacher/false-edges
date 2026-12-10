"""Round 2 research pieces (plans/research-plan-round2.md), each checked against hand-worked numbers."""
import importlib.util
import math
from datetime import date
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("research2", Path(__file__).resolve().parents[1] / "research" / "research2.py")
r2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2)


# ---- Black-Scholes, r = 0 -------------------------------------------------------------------------
def test_textbook_call_and_put():
    # S = K = 100, T = 1, sigma = 20%: d1 = 0.1, d2 = -0.1, call = 100 (N(0.1) - N(-0.1)) = 7.9656
    assert r2.bs_price("call", 100, 100, 1.0, 0.2) == pytest.approx(7.9656, abs=1e-4)
    assert r2.bs_price("put", 100, 100, 1.0, 0.2) == pytest.approx(7.9656, abs=1e-4)     # parity with r = 0
    assert r2.bs_delta("call", 100, 100, 1.0, 0.2) == pytest.approx(0.5398, abs=1e-4)   # N(0.1)
    assert r2.bs_delta("put", 100, 100, 1.0, 0.2) == pytest.approx(-0.4602, abs=1e-4)


def test_expired_option_is_worth_its_intrinsic_value():
    assert r2.bs_price("call", 105, 100, 0.0, 0.2) == 5 and r2.bs_price("put", 105, 100, 0.0, 0.2) == 0


def test_strike_for_delta_inverts_delta():
    for kind, d in (("call", 0.5), ("put", -0.5), ("call", 0.3)):
        k = r2.strike_for_delta(kind, 600, 30 / 365, 0.2, abs(d))
        assert r2.bs_delta(kind, 600, k, 30 / 365, 0.2) == pytest.approx(d, abs=1e-9)


def test_bs_hull_with_rate():
    # Hull, Options, Futures and Other Derivatives, Black-Scholes example: c = 4.76, p = 0.81
    assert r2.bs_price("call", 42, 40, 0.5, 0.2, r=0.10) == pytest.approx(4.7594, abs=1e-3)
    assert r2.bs_price("put", 42, 40, 0.5, 0.2, r=0.10) == pytest.approx(0.8086, abs=1e-3)


def test_put_call_parity_with_dividends():
    s, k, t, v, r, q = 100, 95, 0.25, 0.3, 0.05, 0.02
    lhs = r2.bs_price("call", s, k, t, v, r=r, q=q) - r2.bs_price("put", s, k, t, v, r=r, q=q)
    assert lhs == pytest.approx(s * math.exp(-q * t) - k * math.exp(-r * t), abs=1e-9)


def test_strike_for_delta_round_trip_with_rq():
    for kind, d in (("call", 0.60), ("put", -0.40)):
        k = r2.strike_for_delta(kind, 300, 45 / 365, 0.25, abs(d), r=0.05, q=0.02)
        assert r2.bs_delta(kind, 300, k, 45 / 365, 0.25, r=0.05, q=0.02) == pytest.approx(d, abs=1e-9)


def test_independent_decay_figure_for_a_seven_day_option():
    # Independent check: an ATM 7-day option at S = 600, 20% loses about $47 a contract per calendar day
    one_day = (r2.bs_price("call", 600, 600, 7 / 365, 0.2) - r2.bs_price("call", 600, 600, 6 / 365, 0.2)) * 100
    assert 45 < one_day < 52


# ---- indicators -------------------------------------------------------------------------------------
def test_rsi2_wilder_by_hand():
    # changes +1, -0.5, -0.5, -1. Seed: gain (1 + 0)/2 = 0.5, loss (0 + 0.5)/2 = 0.25.
    # then gain 0.25, loss 0.375; then gain 0.125, loss 0.6875 -> RSI = 100 - 100 / (1 + 0.125/0.6875) = 15.385
    assert r2.rsi([10, 11, 10.5, 10, 9], 2) == pytest.approx(15.3846, abs=1e-3)
    assert r2.rsi([10, 11], 2) is None


def test_ibs():
    assert r2.ibs(high=110, low=100, close=102) == pytest.approx(0.2)
    assert r2.ibs(high=100, low=100, close=100) == 0.5


def test_realised_vol_floor_and_markup():
    flat = [100.0] * 21
    assert r2.implied_vol(flat) == pytest.approx(0.12)                         # floor
    alt = [100 * (1.01 if i % 2 else 1) for i in range(21)]                    # +-1% log moves
    sd = math.log(1.01)                                                         # every return is +-ln 1.01
    expected = sd * math.sqrt(20 / 19) * math.sqrt(252) + 0.02
    assert r2.implied_vol(alt) == pytest.approx(expected, rel=1e-6)


def test_turn_of_month_days():
    days = [date(2024, 1, d) for d in (25, 26, 29, 30, 31)] + [date(2024, 2, d) for d in (1, 2, 5, 6)]
    # buy the day before January's last trading day (30th), sell on February's 3rd trading day (5th)
    assert r2.turn_of_month(days) == [(date(2024, 1, 30), date(2024, 2, 5))]


# ---- costs ------------------------------------------------------------------------------------------
def test_intraday_decay_cost():
    # stop $1, flat trade held 30 min at QQQ 600: pnl = 0 - $4 spread - $4 decay = -$8; risk $50 -> -0.16R
    est = r2.intraday_estimate(stop_distance=1.0, r_qqq=0.0, minutes=30, price=600)
    assert est["pnl"] == pytest.approx(-8.0) and est["r"] == pytest.approx(-0.16)
    assert r2.intraday_estimate(1.0, 0.0, 30, 300)["pnl"] == pytest.approx(-6.0)   # decay scales with price


def test_swing_trade_flat_price_loses_decay_and_spread():
    t = r2.swing_trade("call", s_in=600, s_out=600, days_held=1, vol=0.2, spread=10)
    k = r2.strike_for_delta("call", 600, 30 / 365, 0.2, 0.5)
    prem = r2.bs_price("call", 600, k, 30 / 365, 0.2)
    decay = (prem - r2.bs_price("call", 600, k, 29 / 365, 0.2)) * 100
    assert t["premium"] == pytest.approx(prem * 100)
    assert t["pnl"] == pytest.approx(-decay - 10)
    assert t["r"] == pytest.approx(t["pnl"] / (prem * 100 + 10))


def test_swing_put_gains_when_price_falls():
    assert r2.swing_trade("put", 600, 590, 2, 0.2, 10)["pnl"] > 0


def test_periods_never_include_the_sealed_years():
    assert r2.SCREEN == (date(2016, 1, 1), date(2022, 12, 31))
    assert r2.VALIDATE == (date(2023, 1, 1), date(2024, 12, 31))
    assert r2.LOAD_LIMIT == date(2024, 12, 31)


# ---- real-option check helpers --------------------------------------------------------------------
spec_oc = importlib.util.spec_from_file_location("option_check", Path(__file__).resolve().parents[1] / "research" / "option_check.py")
oc = importlib.util.module_from_spec(spec_oc)
spec_oc.loader.exec_module(oc)


def test_occ_symbol():
    assert oc.occ(date(2024, 3, 15), "call", 430.0) == "QQQ240315C00430000"
    assert oc.occ(date(2024, 3, 15), "put", 432.5) == "QQQ240315P00432500"


def test_friday_near():
    assert oc.friday_near(date(2024, 3, 15)) == date(2024, 3, 15)      # a Friday
    assert oc.friday_near(date(2024, 3, 13)) == date(2024, 3, 15)      # Wednesday -> 2 days ahead
    assert oc.friday_near(date(2024, 3, 17)) == date(2024, 3, 15)      # Sunday -> 2 days back
    assert oc.friday_near(date(2024, 3, 12)) == date(2024, 3, 15)      # Tuesday: 3 ahead vs 4 back


def test_s1_keeps_an_rsi_of_zero(monkeypatch):
    rows = [{"day": None, "close": 100.0 + i, "p": 100.0 + i} for i in range(200)]
    monkeypatch.setattr(r2, "rsi", lambda closes, n=2: 0.0)
    assert r2.s1_entry(rows, 199) is True
