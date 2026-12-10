import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
spec = importlib.util.spec_from_file_location("research3", ROOT / "research" / "research3.py")
r3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r3)


def weekdays(start, n):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def rows_from(closes, start=date(2001, 1, 1), lows=None, highs=None):
    days = weekdays(start, len(closes))
    return [{"day": d, "open": c, "high": (highs or closes)[i], "low": (lows or closes)[i], "close": c, "p": c}
            for i, (d, c) in enumerate(zip(days, closes))]


def test_r1_pullback_in_uptrend():
    closes = [100 + i * 0.1 for i in range(210)] + [115, 112, 113, 125]     # two sharp down days, then a jump
    rows = rows_from(closes)
    pairs = r3.pairs(rows, "R1")
    assert pairs == [(210, 213)]        # RSI(2) ~1.7 after the first drop; exit when close > 5-day average


def test_r3_ibs_one_day_trade_and_signal_during_trade_ignored():
    closes = [100.0] * 10
    lows, highs = [99.0] * 10, [101.0] * 10
    lows[3], closes[3], highs[3] = 99, 99.1, 101        # IBS 0.05: entry
    closes[4] = 99.2                                     # IBS 0.10: still low, ignored (trade open)
    closes[5] = 100.9                                    # IBS 0.95: exit
    rows = rows_from(closes, lows=lows, highs=highs)
    assert r3.pairs(rows, "R3") == [(3, 5)]


def test_r2_turn_of_month():
    rows = rows_from([100.0] * 60, start=date(2001, 1, 1))
    days = [r["day"] for r in rows]
    i, j = r3.pairs(rows, "R2")[0]
    assert days[i] == date(2001, 1, 30)         # day before January's last trading day (31st)
    assert days[j] == date(2001, 2, 5)          # 3rd trading day of February


def test_r4_monthly_trend():
    # 12 months rising, then a crash month: trades each month while above the 10-month average
    rows = rows_from([100 + i for i in range(260)] + [50] * 40, start=date(2001, 1, 1))
    pairs = r3.pairs(rows, "R4")
    ends = [i for i in range(len(rows) - 1) if rows[i]["day"].month != rows[i + 1]["day"].month]
    assert pairs[0] == (ends[9], ends[10])               # first month-end with 10 month-ends of history
    assert all(b == ends[ends.index(a) + 1] for a, b in pairs)
    crash = next(e for e in ends if rows[e]["close"] == 50)
    assert all(a < crash for a, _ in pairs)               # no entry once below the average


def test_trades_open_at_the_end_are_dropped():
    rows = rows_from([100.0] * 10, lows=[99.0] * 10, highs=[101.0] * 10)
    rows[8]["close"] = rows[8]["p"] = 99.05                # entry on the second-to-last day, no exit in time
    assert r3.pairs(rows, "R3") == []


def test_price_trade_flat_market_loses_decay_and_spread():
    t = r3.price_trade(100, 100, 7, 0.2, 0.2, 0.03, 0.03, 0.01, 45, 0.03)
    assert t["pnl"] < -0.03 * t["premium"]                # decay on top of the spread
    assert t["r"] == pytest.approx(t["pnl"] / (t["premium"] * 1.03))


def test_price_trade_volatility_drop_costs_money():
    calm = r3.price_trade(100, 102, 5, 0.30, 0.30, 0.0, 0.0, 0.0, 45, 0.03)
    eased = r3.price_trade(100, 102, 5, 0.30, 0.22, 0.0, 0.0, 0.0, 45, 0.03)
    assert eased["pnl"] < calm["pnl"]


def _trades(rs, year=2005):
    return [{"day": date(year if i % 2 else 2012, 1, 1), "r": r} for i, r in enumerate(rs)]


def test_verdict():
    good = _trades([0.5, 0.3] * 40)
    assert r3.verdict(good, _trades([0.1] * 10))[0] is True
    assert r3.verdict(good[:59], _trades([0.1] * 10))[0] is False                         # too few trades
    assert r3.verdict(good, _trades([-0.1] * 10))[0] is False                             # SPY loses
    lopsided = [{"day": date(2005, 1, 1), "r": 0.9}] * 70 + [{"day": date(2012, 1, 1), "r": -0.01}] * 10
    assert r3.verdict(lopsided, _trades([0.1] * 10))[0] is False                           # a half loses
    noisy = _trades([2.0, -1.9] * 40)
    assert r3.verdict(noisy, _trades([0.1] * 10))[0] is False                              # range crosses zero


def test_never_loads_past_2015():
    assert r3.END == date(2015, 12, 31) and r3.START == date(2001, 2, 1)


def test_trades_and_report_line_on_made_up_data():
    rows = rows_from([100 + (i % 7) - 3 for i in range(400)], start=date(2000, 6, 1),
                     lows=[96.0] * 400, highs=[104.0] * 400)
    days = [r["day"] for r in rows]
    vol, irx = {d: 25.0 for d in days}, {d: 4.0 for d in days}
    ts = r3.trades("QQQ", "R3", rows, vol, irx, {date(2001, 6, 1): 0.1})
    assert ts and all(r3.START <= t["day"] and t["exit"] <= r3.END for t in ts)
    assert {"r", "pnl", "premium", "r1%", "r6%"} <= set(ts[0])
    assert ts[0]["r1%"] > ts[0]["r"] > ts[0]["r6%"]
    assert "QQQ R3:" in r3.line("QQQ", "R3", ts) and "trades" in r3.line("QQQ", "R3", ts[:1])


def test_r4_last_row_counts_as_a_month_end():
    rows = rows_from([100 + i for i in range(300)], start=date(2000, 3, 1))
    rows = [r for r in rows if r["day"] <= date(2001, 3, 30)]          # ends on a Friday, the month's last weekday
    assert r3.pairs(rows, "R4")[-1][1] == len(rows) - 1
    assert r3.pairs(rows[:-1], "R4")[-1][1] != len(rows) - 2            # Thursday 29th is not a month-end


def test_exit_dividend_yield_is_used():
    base = r3.price_trade(100, 100, 7, 0.2, 0.2, 0.03, 0.03, 0.01, 45, 0.03)
    assert r3.price_trade(100, 100, 7, 0.2, 0.2, 0.03, 0.03, 0.01, 45, 0.03, q_out=0.01) == base
    assert r3.price_trade(100, 100, 7, 0.2, 0.2, 0.03, 0.03, 0.01, 45, 0.03, q_out=0.05)["pnl"] < base["pnl"]
