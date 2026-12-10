"""Round 2 research (plans/research-plan-round2.md). Read-only; nothing here trades.

    .venv\\Scripts\\python research\\research2.py                       (screening, 2016-2022, all candidates)
    .venv\\Scripts\\python research\\research2.py --validate S1,S3      (2023-2024, at most 3 finalists, once)

The sealed final block (2025-2026) is never loaded: LOAD_LIMIT stops every load at 2024-12-31.
"""
import argparse
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from statistics import NormalDist, mean, stdev

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

import replay  # noqa: E402
import research  # noqa: E402
from optbot import config as c  # noqa: E402
from optbot.market_calendar import session  # noqa: E402

SCREEN = (date(2016, 1, 1), date(2022, 12, 31))
VALIDATE = (date(2023, 1, 1), date(2024, 12, 31))
LOAD_LIMIT = date(2024, 12, 31)
MARKER = research.ah.CACHE / "round2_validation_used.txt"
N = NormalDist()
MINUTE = timedelta(minutes=1)

SPREAD_INTRADAY, DECAY_PER_30 = 4.0, 4.0           # $ a contract; decay at QQQ = $600, scaled with price
SPREAD_SWING, SPREADS_SENS = 10.0, (4.0, 30.0)
DAYS_TO_EXPIRY, SWING_DELTA = 30, 0.50


# ---- Black-Scholes (r = interest, q = dividend yield; both 0 in round 2) ----------------------------
def _d1(s, k, t, v, r=0.0, q=0.0):
    return (math.log(s / k) + (r - q + v * v / 2) * t) / (v * math.sqrt(t))


def bs_price(kind: str, s: float, k: float, t: float, v: float, r: float = 0.0, q: float = 0.0) -> float:
    if t <= 0:
        return max(s - k, 0.0) if kind == "call" else max(k - s, 0.0)
    d1 = _d1(s, k, t, v, r, q)
    d2 = d1 - v * math.sqrt(t)
    fs, fk = s * math.exp(-q * t), k * math.exp(-r * t)
    if kind == "call":
        return fs * N.cdf(d1) - fk * N.cdf(d2)
    return fk * N.cdf(-d2) - fs * N.cdf(-d1)


def bs_delta(kind: str, s: float, k: float, t: float, v: float, r: float = 0.0, q: float = 0.0) -> float:
    d = N.cdf(_d1(s, k, t, v, r, q))
    return math.exp(-q * t) * (d if kind == "call" else d - 1)


def strike_for_delta(kind: str, s: float, t: float, v: float, delta: float,
                     r: float = 0.0, q: float = 0.0) -> float:
    """Strike whose delta is +delta (call) or -delta (put)."""
    a = delta * math.exp(q * t)
    z = N.inv_cdf(a if kind == "call" else 1 - a)
    return s * math.exp(-z * v * math.sqrt(t) + (r - q + v * v / 2) * t)


# ---- indicators -----------------------------------------------------------------------------------
def rsi(closes: list[float], n: int = 2) -> float | None:
    """Wilder's RSI: seeded with simple averages of the first n changes, then smoothed."""
    ch = [b - a for a, b in zip(closes, closes[1:])]
    if len(ch) < n + 1:
        return None
    gain = sum(max(x, 0) for x in ch[:n]) / n
    loss = sum(max(-x, 0) for x in ch[:n]) / n
    for x in ch[n:]:
        gain = (gain * (n - 1) + max(x, 0)) / n
        loss = (loss * (n - 1) + max(-x, 0)) / n
    return 100.0 if loss == 0 else 100 - 100 / (1 + gain / loss)


def ibs(high: float, low: float, close: float) -> float:
    return 0.5 if high == low else (close - low) / (high - low)


def implied_vol(closes: list[float]) -> float:
    """Stand-in for implied volatility: 20-day realised (21 closes), annualised, + 2 points, at least 12%."""
    rets = [math.log(b / a) for a, b in zip(closes[-21:], closes[-20:])]
    return max(stdev(rets) * math.sqrt(252) + 0.02, 0.12)


def turn_of_month(days: list[date]) -> list[tuple[date, date]]:
    """(buy, sell) pairs: buy the day before a month's last trading day, sell on the next month's 3rd."""
    out = []
    for i in range(1, len(days) - 3):
        if days[i].month != days[i + 1].month:            # days[i] is the month's last trading day
            out.append((days[i - 1], days[i + 3]))
    return out


# ---- costs ----------------------------------------------------------------------------------------
def intraday_estimate(stop_distance: float, r_qqq: float, minutes: float, price: float) -> dict | None:
    """Round 1's option estimate plus time decay of $4 per 30 minutes at QQQ $600 (scaled with price)."""
    delta = min(max((c.R_TARGET - SPREAD_INTRADAY) / (stop_distance * 100), c.DELTA_MIN), c.DELTA_MAX)
    risk = delta * stop_distance * 100 + SPREAD_INTRADAY
    if risk > c.R_MAX:
        return None
    pnl = delta * r_qqq * stop_distance * 100 - SPREAD_INTRADAY - DECAY_PER_30 * price / 600 * minutes / 30
    return {"pnl": pnl, "risk": risk, "r": pnl / risk}


def swing_trade(kind: str, s_in: float, s_out: float, days_held: int, vol: float, spread: float) -> dict:
    """One 30-day, 0.50-delta contract bought at s_in and sold days_held calendar days later at s_out."""
    t0 = DAYS_TO_EXPIRY / 365
    k = strike_for_delta(kind, s_in, t0, vol, SWING_DELTA)
    prem = bs_price(kind, s_in, k, t0, vol) * 100
    gross = bs_price(kind, s_out, k, (DAYS_TO_EXPIRY - days_held) / 365, vol) * 100 - prem
    pnl = gross - spread
    return {"premium": prem, "gross": gross, "pnl": pnl, "r": pnl / (prem + spread)}


# ---- daily series and candidates ------------------------------------------------------------------
def daily(by_day: dict) -> list[dict]:
    """One row per trading day: the 15:55 price (close - 5 min), high/low so far, and the real close."""
    rows = []
    for d in sorted(d for d in by_day if session(d) is not None):
        cutoff = session(d)[1] - timedelta(minutes=5)
        upto = [b for b in by_day[d] if b.t + MINUTE <= cutoff]
        if not upto:
            continue
        rows.append({"day": d, "p": upto[-1].c, "high": max(b.h for b in upto), "low": min(b.l for b in upto),
                     "close": by_day[d][-1].c})
    return rows


def _hist(rows, i, n):
    """The last n 'closes' as seen at 15:55 on day i: earlier real closes, then today's 15:55 price."""
    return [r["close"] for r in rows[max(0, i - n + 1):i]] + [rows[i]["p"]]


def s1_entry(rows, i):
    h = _hist(rows, i, 200)
    if len(h) < 200 or h[-1] <= mean(h):
        return False
    r = rsi(_hist(rows, i, 60))
    return r is not None and r < 10            # RSI 0 is the strongest signal, not a missing one


def s1_exit(rows, i, held):
    return rows[i]["p"] > mean(_hist(rows, i, 5)) or held >= 10


def s3_entry(rows, i):
    return ibs(rows[i]["high"], rows[i]["low"], rows[i]["p"]) < 0.2


def s3_exit(rows, i, held):
    return ibs(rows[i]["high"], rows[i]["low"], rows[i]["p"]) > 0.8 or held >= 5


def swing_pairs(rows: list[dict], name: str) -> list[tuple[int, int]]:
    """(entry index, exit index) for one candidate, one trade at a time; trades not closed by the end drop."""
    if name == "S2":
        idx = {r["day"]: i for i, r in enumerate(rows)}
        return [(idx[a], idx[b]) for a, b in turn_of_month([r["day"] for r in rows])]
    entry, leave = (s1_entry, s1_exit) if name == "S1" else (s3_entry, s3_exit)
    out, i = [], 0
    while i < len(rows):
        if entry(rows, i):
            j = next((j for j in range(i + 1, len(rows)) if leave(rows, j, j - i)), None)
            if j is None:
                break
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def swing_results(rows, name, start, end) -> list[dict]:
    out = []
    for i, j in swing_pairs(rows, name):
        if not start <= rows[i]["day"] <= end or i < 21:
            continue
        vol = implied_vol([r["close"] for r in rows[i - 21:i]])
        t = swing_trade("call", rows[i]["p"], rows[j]["p"], (rows[j]["day"] - rows[i]["day"]).days, vol, SPREAD_SWING)
        t.update(day=rows[i]["day"], r_qqq=rows[j]["p"] / rows[i]["p"] - 1, est=t)
        out.append(t)
    return out


def intraday_results(by_day, threshold, start, end) -> list[dict]:
    days = sorted(d for d in by_day if session(d) is not None)
    out = []
    for prev, d in zip(days, days[1:]):
        if not start <= d <= end:
            continue
        s = research.l1(d, by_day[d], by_day[prev][-1].c, threshold)
        if s is None:
            continue
        reason, when, r = replay.play_out(s, by_day[d])
        est = intraday_estimate(s.stop_distance, r, (when - s.at) / MINUTE, s.ref_price)
        out.append({"day": d, "r_qqq": r, "est": est})
    return out


INTRADAY = {"I1": 0.0025, "I2": 0.005, "I3": 0.01}
SWING = ("S1", "S2", "S3")


def interval(xs: list[float], z: float = 1.96) -> tuple[float, float, float]:
    m = mean(xs)
    half = z * stdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else float("inf")
    return m, m - half, m + half


def report(name: str, trades: list[dict], z: float = 1.96) -> dict:
    rs = [t["est"]["r"] for t in trades if t["est"]]
    if len(rs) < 2:
        print(f"  {name}: {len(rs)} trades")
        return {"n": len(rs), "low": -1, "mean": -1, "halves": (-1, -1)}
    m, lo, hi = interval(rs, z)
    won = sum(t["est"]["pnl"] > 0 for t in trades if t["est"]) / len(rs)
    dollars = sum(t["est"]["pnl"] for t in trades if t["est"])
    halves = tuple(mean([t["est"]["r"] for t in trades if t["est"] and cond(t["day"].year)] or [0])
                   for cond in (lambda y: y <= 2019, lambda y: y >= 2020))
    line = (f"  {name}: {len(rs)} trades, {won:.0%} won | option {m:+.3f}R ({lo:+.3f} to {hi:+.3f}) | "
            f"${dollars:+,.0f} | halves {halves[0]:+.3f} / {halves[1]:+.3f}")
    if name.split()[0] in SWING:
        prem = mean(t["premium"] for t in trades)
        q = mean(t["r_qqq"] for t in trades)
        sens = []
        for sp in SPREADS_SENS:
            alt = [(t["gross"] - sp) / (t["premium"] + sp) for t in trades]
            sens.append(f"${sp:.0f}: {mean(alt):+.3f}R")
        line += f"\n      fund move {q:+.2%} a trade | avg premium ${prem:,.0f} | spread {', '.join(sens)}"
    print(line)
    return {"n": len(rs), "mean": m, "low": lo, "halves": halves}


def load(start: date, end: date) -> dict:
    assert end <= LOAD_LIMIT, "the 2025-2026 block is sealed"
    return research.load_days(start, end)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", help="comma-separated finalists (at most 3), run once on 2023-2024")
    ap.add_argument("--funds", help="round 2b: S3 unchanged on these funds, 2016-2024, e.g. SPY,IWM,DIA")
    args = ap.parse_args()
    if args.funds:
        span = (date(2016, 1, 1), LOAD_LIMIT)
        print(f"Round 2b: S3 unchanged, {span[0]} to {span[1]}")
        results = {}
        for fund in args.funds.split(","):
            rows = daily(research.load_days(*span, symbol=fund))
            results[fund] = report(f"S3 {fund}", swing_results(rows, "S3", *span))
        above = sum(s["low"] > 0 for s in results.values())
        at_or_below = sum(s["mean"] <= 0 for s in results.values())
        verdict = "supports S3" if above >= 2 else "undermines S3" if at_or_below >= 2 else "inconclusive"
        print(f"\n{above} of {len(results)} ranges above zero, {at_or_below} averages at or below zero: {verdict}")
        return
    if args.validate:
        names = args.validate.split(",")
        if len(names) > 3:
            raise SystemExit("At most 3 finalists.")
        if MARKER.exists():
            raise SystemExit(f"Validation already used ({MARKER.read_text().strip()}). Not running again.")
        by_day = load(date(2022, 1, 1), VALIDATE[1])
        MARKER.write_text(f"{args.validate} on {date.today()}\n")
        z = -N.inv_cdf(0.025 / len(names))
        rows = daily(by_day)
        print(f"Validation {VALIDATE[0]} to {VALIDATE[1]}, z = {z:.2f} for {len(names)} finalist(s), one run only")
        for n in names:
            trades = swing_results(rows, n, *VALIDATE) if n in SWING else intraday_results(by_day, INTRADAY[n], *VALIDATE)
            s = report(n, trades, z)
            print("    PASS" if s["low"] > 0 else "    FAIL")
        return

    by_day = load(*SCREEN)
    rows = daily(by_day)
    print(f"Screening {SCREEN[0]} to {SCREEN[1]} (2023+ not loaded)")
    res = {n: report(n, intraday_results(by_day, th, *SCREEN)) for n, th in INTRADAY.items()}
    res |= {n: report(n, swing_results(rows, n, *SCREEN)) for n in SWING}
    finalists = sorted((n for n, s in res.items() if s["low"] > 0 and min(s["halves"]) > 0 and s["n"] >= 60),
                       key=lambda n: -res[n]["mean"])[:3]
    print("\nFinalists for validation:", ", ".join(finalists) if finalists else "none")


if __name__ == "__main__":
    main()
