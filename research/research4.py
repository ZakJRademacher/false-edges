"""Round 4 research (plans/research-plan-round4.md): selling put spreads. Read-only; nothing here trades.

    .venv\\Scripts\\python research\\research4.py               (one scoring run, 2001-02-01 to 2015-12-31)
    .venv\\Scripts\\python research\\research4.py --confirm P1  (2016-2024, once, only for a rule that passed)

Each month, the trading day after the monthly expiry, sell one put spread on the next monthly expiry, held to
expiry. Entry priced by Black-Scholes at that day's VXN (QQQ) or VIX (SPY); the exit is the spread's value at
the expiry close, which needs no model. Nothing after 2024 is loaded; 2025-2026 stays sealed.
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
import research3 as r3  # noqa: E402

SCORE = (date(2001, 2, 1), date(2015, 12, 31))
CONFIRM = (date(2016, 1, 1), date(2024, 12, 31))
MARKER = dh.CACHE.parent / "round4_used.txt"
CONFIRM_MARKER = dh.CACHE.parent / "round4_confirm_used.txt"
REPORT = dh.CACHE.parent / "round4_report.txt"
RULES = {"P1": (0.30, 0.15), "P2": (0.20, 0.10)}
Z = 2.24
MIN_COST, COST_PCT = 5.0, 0.015          # half the bid-ask per leg per trade: max($5, 1.5% of the leg's price)
SCALES = (0.5, 2.0)


def monthly_expiry(year: int, month: int, trading: set[date]) -> date:
    """The month's third Friday, or the trading day before it if the market was closed."""
    d = date(year, month, 1)
    d += timedelta(days=(4 - d.weekday()) % 7 + 14)
    while d not in trading:
        d -= timedelta(days=1)
    return d


def schedule(rows: list[dict]) -> list[tuple[int, int]]:
    """(entry index, expiry index): enter the trading day after a monthly expiry, exit at the next one."""
    days = [r["day"] for r in rows]
    idx, trading = {d: i for i, d in enumerate(days)}, set(days)
    months = sorted({(d.year, d.month) for d in days})
    expiries = [monthly_expiry(y, m, trading) for y, m in months]
    expiries = [e for e in expiries if days[0] <= e <= days[-1]]
    return [(idx[a] + 1, idx[b]) for a, b in zip(expiries, expiries[1:]) if idx[a] + 1 < idx[b]]


def strikes(s: float, t: float, vol: float, r: float, q: float, d_short: float, d_long: float) -> tuple[float, float]:
    ks = round(r2.strike_for_delta("put", s, t, vol, d_short, r=r, q=q))
    kl = round(r2.strike_for_delta("put", s, t, vol, d_long, r=r, q=q))
    return float(ks), float(min(kl, ks - 1))


def _leg_cost(price: float, scale: float) -> float:
    return scale * max(MIN_COST, COST_PCT * price * 100)


def outcome(ks: float, kl: float, p_short: float, p_long: float, s_exp: float, scale: float = 1.0) -> dict:
    """Prices per share; dollars out. 1R = gap x 100 - credit + entry costs."""
    credit = (p_short - p_long) * 100
    entry = _leg_cost(p_short, scale) + _leg_cost(p_long, scale)
    i_short, i_long = max(ks - s_exp, 0.0), max(kl - s_exp, 0.0)
    exit_ = sum(_leg_cost(x, scale) for x in (i_short, i_long) if x > 0)
    risk = (ks - kl) * 100 - credit + entry
    pnl = credit - (i_short - i_long) * 100 - entry - exit_
    return {"credit": credit, "costs": entry + exit_, "risk": risk, "pnl": pnl, "r": pnl / risk}


def trade(s_in: float, s_exp: float, t: float, vol: float, r: float, q: float,
          d_short: float, d_long: float, scale: float = 1.0) -> dict:
    ks, kl = strikes(s_in, t, vol, r, q, d_short, d_long)
    ps, pl = (r2.bs_price("put", s_in, k, t, vol, r=r, q=q) for k in (ks, kl))
    return {"ks": ks, "kl": kl, **outcome(ks, kl, ps, pl, s_exp, scale)}


def trades(rule: str, rows, vol, irx, divs, period) -> list[dict]:
    out = []
    for i, j in schedule(rows):
        a, b = rows[i], rows[j]
        if a["day"] < period[0] or b["day"] > period[1]:
            continue
        args = (a["close"], b["close"], (b["day"] - a["day"]).days / 365, vol[a["day"]] / 100,
                irx[a["day"]] / 100, dh.trailing_yield(divs, a["day"], a["close"]), *RULES[rule])
        t = trade(*args)
        t.update(day=a["day"], exit=b["day"], **{f"x{s}": trade(*args, scale=s)["r"] for s in SCALES})
        out.append(t)
    return out


def line(sym: str, rule: str, ts: list[dict], split: int) -> str:
    if len(ts) < 2:
        return f"  {sym} {rule}: {len(ts)} trades"
    m, lo, hi = r2.interval([t["r"] for t in ts], Z)
    h = r3._halves(ts, split)
    streak, dd = r3._streak_and_drawdown(ts)
    worst = min(ts, key=lambda t: t["r"])
    crash = [t["r"] for t in ts if date(2008, 9, 1) <= t["day"] <= date(2008, 11, 30)]
    sens = " / ".join(f"{mean(t[f'x{s}'] for t in ts):+.3f}" for s in SCALES)
    return (f"  {sym} {rule}: {len(ts)} trades, {sum(t['pnl'] > 0 for t in ts) / len(ts):.0%} won | "
            f"{m:+.3f}R ({lo:+.3f} to {hi:+.3f}, z={Z}) | halves {h[0]:+.3f} / {h[1]:+.3f} | "
            f"avg credit ${mean(t['credit'] for t in ts):,.0f}, risk ${mean(t['risk'] for t in ts):,.0f} | "
            f"worst {worst['r']:+.2f}R ({worst['day']}), streak {streak}, drawdown {dd:.1f}R"
            + (f" | Sep-Nov 2008 {' '.join(f'{x:+.2f}' for x in crash)}" if crash else "")
            + f" | costs x0.5/x2: {sens}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--confirm", help="a rule that passed scoring, e.g. P1")
    args = ap.parse_args()
    marker, period, split = MARKER, SCORE, 2008
    rules = list(RULES)
    if args.confirm:
        if not MARKER.exists() or args.confirm not in RULES:
            raise SystemExit("Confirmation is only for a rule that passed the scoring run.")
        marker, period, split, rules = CONFIRM_MARKER, CONFIRM, 2019, [args.confirm]
    if marker.exists():
        raise SystemExit(f"Already run ({marker.read_text().strip()}). It runs once.")
    irx = dh.load_series("IRX")
    data = {}
    for sym in ("QQQ", "SPY"):
        rows = [r for r in dh.load(sym) if r["day"] <= period[1]]
        days = [r["day"] for r in rows]
        series = dh.load_series(r3.VOL_INDEX[sym])
        window = [d for d in days if d >= period[0]]
        print(f"{sym}: {len(window)} days in {period[0]}..{period[1]}; {r3.VOL_INDEX[sym]} filled "
              f"{dh.align(window, series)[1]}, T-bill filled {dh.align(window, irx)[1]}")
        data[sym] = (rows, dh.align(days, series)[0], dh.align(days, irx)[0], dh.dividends(sym))
    report = []
    for rule in rules:
        res = {sym: trades(rule, *data[sym], period) for sym in ("QQQ", "SPY")}
        report += [line(sym, rule, res[sym], split) for sym in ("QQQ", "SPY")]
        ok, why = r3.verdict(res["QQQ"], res["SPY"], z=Z, split=split)
        report.append(f"  -> {rule}: {'PASS' if ok else 'FAIL: ' + '; '.join(why)}\n")
    with REPORT.open("a", encoding="utf-8") as f:
        f.write(f"== {period[0]}..{period[1]} ==\n" + "\n".join(report) + "\n")
    marker.write_text(f"run {date.today()}; report in {REPORT.name}\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
