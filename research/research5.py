"""Round 5 research (plans/research-plan-round5.md): SPY put calendar spreads. Read-only; nothing here trades.

    .venv\\Scripts\\python research\\research5.py      (one run, 2009-10-01 to 2024-12-31)

Each month, the trading day after the monthly expiry: sell the next monthly put and buy the put two monthly
expiries later, same strike (SPY close rounded to $1). Exit at the short leg's expiry close. Volatility for
any expiry is interpolated in total variance between Cboe's VIX (30d), VIX3M (93d) and VIX6M (182d).
"""
import argparse
import math
import sys
from datetime import date
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))

import daily_history as dh  # noqa: E402
import research2 as r2  # noqa: E402
import research3 as r3  # noqa: E402
import research4 as r4  # noqa: E402

PERIOD, SPLIT = (date(2009, 10, 1), date(2024, 12, 31)), 2016
MARKER = dh.CACHE.parent / "round5_used.txt"
REPORT = dh.CACHE.parent / "round5_report.txt"
RULES, Z, SCALES = ("C1", "C2"), 2.24, (0.5, 2.0)
NODES = (30, 93, 182)


def vol_for(days: float, curve: dict[int, float]) -> float:
    """Implied vol for an expiry `days` away, linear in total variance between the curve's points."""
    if days <= NODES[0]:
        return curve[NODES[0]]
    for a, b in zip(NODES, NODES[1:]):
        if days <= b:
            wa, wb = curve[a] ** 2 * a, curve[b] ** 2 * b
            w = wa + (wb - wa) * (days - a) / (b - a)
            return math.sqrt(w / days)
    return curve[NODES[-1]]


def schedule(rows: list[dict]) -> list[tuple[int, int, date]]:
    """(entry index, short expiry index, long expiry date). The long leg is only priced by the model, so its
    expiry may lie past the data; there it is the plain third Friday."""
    days = [r["day"] for r in rows]
    trading = set(days)
    out = []
    for i, j in r4.schedule(rows):
        y, m = days[j].year, days[j].month + 2
        y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
        if date(y, m, 28) <= days[-1]:
            long_exp = r4.monthly_expiry(y, m, trading)
        else:
            first = date(y, m, 1)
            long_exp = date(y, m, 1 + (4 - first.weekday()) % 7 + 14)
        out.append((i, j, long_exp))
    return out


def takes(rule: str, vix: float, vix3m: float) -> bool:
    return rule == "C1" or vix < vix3m


def outcome(k: float, short_in: float, long_in: float, s_exp: float, long_out: float, scale: float = 1.0) -> dict:
    """Prices per share; dollars out. 1R = debit + entry costs."""
    cost = lambda p: r4._leg_cost(p, scale)  # noqa: E731
    debit = (long_in - short_in) * 100
    entry = cost(short_in) + cost(long_in)
    short_exp = max(k - s_exp, 0.0)
    exit_ = cost(long_out) + (cost(short_exp) if short_exp > 0 else 0.0)
    pnl = (long_out - long_in) * 100 - (short_exp - short_in) * 100 - entry - exit_
    risk = debit + entry
    return {"debit": debit, "costs": entry + exit_, "risk": risk, "pnl": pnl, "r": pnl / risk}


def price_legs(s: float, k: float, day: date, expiries: list[date], curve: dict, r: float, q: float) -> list[float]:
    out = []
    for e in expiries:
        n = (e - day).days
        out.append(r2.bs_price("put", s, k, n / 365, vol_for(n, curve), r=r, q=q))
    return out


def trades(rule: str, rows, curves, irx, divs) -> list[dict]:
    out = []
    for i, j, long_exp in schedule(rows):
        a, b = rows[i], rows[j]
        if a["day"] < PERIOD[0] or b["day"] > PERIOD[1]:
            continue
        if not takes(rule, curves[a["day"]][30], curves[a["day"]][93]):
            continue
        k = float(round(a["close"]))
        q_in, q_out = (dh.trailing_yield(divs, x["day"], x["close"]) for x in (a, b))
        short_in, long_in = price_legs(a["close"], k, a["day"], [b["day"], long_exp], curves[a["day"]],
                                       irx[a["day"]] / 100, q_in)
        (long_out,) = price_legs(b["close"], k, b["day"], [long_exp], curves[b["day"]], irx[b["day"]] / 100, q_out)
        t = outcome(k, short_in, long_in, b["close"], long_out)
        t.update(day=a["day"], exit=b["day"],
                 **{f"x{s}": outcome(k, short_in, long_in, b["close"], long_out, s)["r"] for s in SCALES})
        out.append(t)
    return out


def load_curves(days: list[date]) -> dict[date, dict[int, float]]:
    """Curves for the given days; refuses if any value is missing (VIX3M starts 2009-09-18)."""
    series = [dh.align(days, dh.load_series(n))[0] for n in ("VIX", "VIX3M", "VIX6M")]
    missing = [d for d in days if any(s[d] is None for s in series)]
    if missing:
        raise SystemExit(f"No volatility curve for {len(missing)} days, first {missing[0]}")
    return {d: {n: s[d] / 100 for n, s in zip(NODES, series)} for d in days}


def line(rule: str, ts: list[dict]) -> str:
    if len(ts) < 2:
        return f"  SPY {rule}: {len(ts)} trades"
    m, lo, hi = r2.interval([t["r"] for t in ts], Z)
    h = r3._halves(ts, SPLIT)
    streak, dd = r3._streak_and_drawdown(ts)
    worst = min(ts, key=lambda t: t["r"])
    covid = [t["r"] for t in ts if date(2020, 2, 1) <= t["day"] <= date(2020, 3, 31)]
    y2022 = [t["r"] for t in ts if t["day"].year == 2022]
    sens = " / ".join(f"{mean(t[f'x{s}'] for t in ts):+.3f}" for s in SCALES)
    return (f"  SPY {rule}: {len(ts)} trades, {sum(t['pnl'] > 0 for t in ts) / len(ts):.0%} won | "
            f"{m:+.3f}R ({lo:+.3f} to {hi:+.3f}, z={Z}) | 2009-16 {h[0]:+.3f} / 2017-24 {h[1]:+.3f} | "
            f"avg debit ${mean(t['debit'] for t in ts):,.0f} | worst {worst['r']:+.2f}R ({worst['day']}), "
            f"streak {streak}, drawdown {dd:.1f}R | Feb-Mar 2020 {' '.join(f'{x:+.2f}' for x in covid)} | "
            f"2022 avg {mean(y2022) if y2022 else float('nan'):+.3f} | costs x0.5/x2: {sens}")


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    if MARKER.exists():
        raise SystemExit(f"Already run ({MARKER.read_text().strip()}). It runs once.")
    rows = [r for r in dh.load("SPY") if r["day"] <= PERIOD[1]]
    days = [r["day"] for r in rows]
    window = [d for d in days if d >= PERIOD[0]]
    for n in ("VIX", "VIX3M", "VIX6M", "IRX"):
        print(f"{n}: filled {dh.align(window, dh.load_series(n))[1]} of {len(window)} days")
    curves, irx, divs = load_curves(window), dh.align(days, dh.load_series("IRX"))[0], dh.dividends("SPY")
    report = []
    for rule in RULES:
        ts = trades(rule, rows, curves, irx, divs)
        report.append(line(rule, ts))
        ok, why = r3.verdict(ts, ts, z=Z, split=SPLIT)          # one fund: the SPY test is the same list
        why = [w for w in why if not w.startswith("SPY")]
        report.append(f"  -> {rule}: {'PASS' if not why else 'FAIL: ' + '; '.join(why)}\n")
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")
    MARKER.write_text(f"run {date.today()}; report in {REPORT.name}\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
