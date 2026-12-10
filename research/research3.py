"""Round 3 research (plans/research-plan-round3.md). Read-only; nothing here trades.

    .venv\\Scripts\\python research\\research3.py          (one scoring run, 2001-02-01 to 2015-12-31, QQQ and SPY)

Four published multi-day rules, the authors' settings, long calls priced with that day's VXN (QQQ) or VIX (SPY),
T-bill rate and dividend yield. Nothing after 2015 is scored; a marker file refuses a second run.
"""
import argparse
import sys
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))

import daily_history as dh  # noqa: E402
import research2 as r2  # noqa: E402

START, END = date(2001, 2, 1), date(2015, 12, 31)
MARKER = dh.CACHE.parent / "round3_used.txt"
REPORT = dh.CACHE.parent / "round3_report.txt"
DELTA, Z = 0.60, 2.50
EXPIRY = {"R1": 45, "R2": 45, "R3": 45, "R4": 90}
SPREAD, SPREADS_SENS = 0.03, (0.01, 0.06)
MIN_TRADES = 60
RULES = ("R1", "R2", "R3", "R4")
VOL_INDEX = {"QQQ": "VXN", "SPY": "VIX"}


def _month_ends(rows) -> list[int]:
    """Indexes of each month's last trading day. The final row counts if the next weekday is in a new month
    (2015-12-31 must be an exit for a November entry)."""
    ends = [i for i in range(len(rows) - 1) if rows[i]["day"].month != rows[i + 1]["day"].month]
    last = rows[-1]["day"]
    nxt = last + timedelta(days=3 if last.weekday() == 4 else 1)
    return ends + [len(rows) - 1] if nxt.month != last.month else ends


def pairs(rows: list[dict], rule: str) -> list[tuple[int, int]]:
    """(entry index, exit index), one trade at a time. Rows need 'p' (= close) for round 2's rules.

    R1-R3 are round 2's S1-S3 unchanged. R4 (Faber 2007): at a month's last close above the average of the
    last 10 month-end closes, hold until the next month's last close."""
    if rule != "R4":
        return r2.swing_pairs(rows, {"R1": "S1", "R2": "S2", "R3": "S3"}[rule])
    ends = _month_ends(rows)
    out = []
    for n in range(9, len(ends) - 1):
        closes = [rows[e]["close"] for e in ends[n - 9:n + 1]]
        if closes[-1] > mean(closes):
            out.append((ends[n], ends[n + 1]))
    return out


def price_trade(s_in: float, s_out: float, held_days: int, vol_in: float, vol_out: float,
                r_in: float, r_out: float, q: float, dte: int, spread_pct: float,
                q_out: float | None = None) -> dict:
    """One call: strike for a 0.60 delta with dte calendar days left, sold held_days later. 1R = premium + spread."""
    t0 = dte / 365
    k = r2.strike_for_delta("call", s_in, t0, vol_in, DELTA, r=r_in, q=q)
    prem = r2.bs_price("call", s_in, k, t0, vol_in, r=r_in, q=q) * 100
    value = r2.bs_price("call", s_out, k, (dte - held_days) / 365, vol_out, r=r_out,
                         q=q if q_out is None else q_out) * 100
    spread = spread_pct * prem
    pnl = value - prem - spread
    return {"premium": prem, "pnl": pnl, "r": pnl / (prem + spread)}


def trades(symbol: str, rule: str, rows: list[dict], vol: dict, irx: dict, divs: dict) -> list[dict]:
    out = []
    for i, j in pairs(rows, rule):
        a, b = rows[i], rows[j]
        if a["day"] < START or b["day"] > END:
            continue
        held = (b["day"] - a["day"]).days
        q = dh.trailing_yield(divs, a["day"], a["close"])
        args = (a["close"], b["close"], held, vol[a["day"]] / 100, vol[b["day"]] / 100,
                irx[a["day"]] / 100, irx[b["day"]] / 100, q, EXPIRY[rule])
        q_out = dh.trailing_yield(divs, b["day"], b["close"])          # as in the pricing gate
        t = price_trade(*args, SPREAD, q_out=q_out)
        t.update(day=a["day"], exit=b["day"],
                 **{f"r{p:.0%}": price_trade(*args, p, q_out=q_out)["r"] for p in SPREADS_SENS})
        out.append(t)
    return out


def _halves(ts, split: int = 2008):
    return (mean([t["r"] for t in ts if t["day"].year <= split] or [float("nan")]),
            mean([t["r"] for t in ts if t["day"].year > split] or [float("nan")]))


def verdict(qqq: list[dict], spy: list[dict], z: float = Z, split: int = 2008) -> tuple[bool, list[str]]:
    """The pass bar from the plan; returns (passed, reasons it failed)."""
    why = []
    if len(qqq) < MIN_TRADES:
        why.append(f"{len(qqq)} QQQ trades (< {MIN_TRADES})")
    if len(qqq) > 1 and r2.interval([t["r"] for t in qqq], z)[1] <= 0:
        why.append(f"QQQ range reaches zero at z = {z}")
    if not spy or mean(t["r"] for t in spy) <= 0:
        why.append("SPY average not above zero")
    h = _halves(qqq, split)
    if not all(x > 0 for x in h):        # nan > 0 is False: an empty half fails
        why.append(f"a QQQ half not above zero ({h[0]:+.3f} / {h[1]:+.3f})")
    return not why, why


def _streak_and_drawdown(ts):
    worst = run = 0
    peak = total = dd = 0.0
    for t in ts:
        run = run + 1 if t["pnl"] < 0 else 0
        worst = max(worst, run)
        total += t["r"]
        peak = max(peak, total)
        dd = max(dd, peak - total)
    return worst, dd


def line(symbol: str, rule: str, ts: list[dict]) -> str:
    if len(ts) < 2:
        return f"  {symbol} {rule}: {len(ts)} trades"
    m, lo, hi = r2.interval([t["r"] for t in ts], Z)
    h = _halves(ts)
    streak, dd = _streak_and_drawdown(ts)
    won = sum(t["pnl"] > 0 for t in ts) / len(ts)
    sens = " / ".join(f"{mean(t[f'r{p:.0%}'] for t in ts):+.3f}" for p in SPREADS_SENS)
    return (f"  {symbol} {rule}: {len(ts)} trades, {won:.0%} won | {m:+.3f}R ({lo:+.3f} to {hi:+.3f}, z={Z}) | "
            f"2001-08 {h[0]:+.3f} / 2009-15 {h[1]:+.3f} | ${m * 1000:+.0f} per $1,000 risked | "
            f"worst streak {streak}, drawdown {dd:.1f}R | spread 1%/6%: {sens}")


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    if MARKER.exists():
        raise SystemExit(f"Round 3 was already scored ({MARKER.read_text().strip()}). It runs once.")
    irx = dh.load_series("IRX")
    data = {}
    for sym in ("QQQ", "SPY"):
        rows = [dict(r, p=r["close"]) for r in dh.load(sym) if r["day"] <= END]
        days = [r["day"] for r in rows]
        series = dh.load_series(VOL_INDEX[sym])
        vol, rates = dh.align(days, series)[0], dh.align(days, irx)[0]
        test_days = [d for d in days if d >= START]                   # gaps counted in the test window only
        filled_v, filled_r = dh.align(test_days, series)[1], dh.align(test_days, irx)[1]
        print(f"{sym}: {len(rows)} days to {days[-1]}; {VOL_INDEX[sym]} filled {filled_v}, T-bill filled {filled_r}")
        data[sym] = (rows, vol, rates, dh.dividends(sym))
    results = {(sym, rule): trades(sym, rule, *data[sym]) for rule in RULES for sym in ("QQQ", "SPY")}
    report = []
    for rule in RULES:
        report += [line(sym, rule, results[sym, rule]) for sym in ("QQQ", "SPY")]
        ok, why = verdict(results["QQQ", rule], results["SPY", rule])
        report.append(f"  -> {rule}: {'PASS' if ok else 'FAIL: ' + '; '.join(why)}\n")
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")   # saved before the run is marked used
    MARKER.write_text(f"scored {date.today()}; report in {REPORT.name}\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
