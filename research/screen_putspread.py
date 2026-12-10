"""Screen (plans/research-screen-ibs-putspread.md): sell a $1-wide SPY put spread after a weak close.

    .venv\\Scripts\\python research\\screen_putspread.py

Read-only market data: Alpaca 1-minute option trade bars (2024), cached in data/raw/options/. Signal from
Yahoo daily SPY bars; SPY's 9:45 price from Alpaca minute bars. One run; settings are fixed in the doc.
"""
import json
import sys
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

import alpaca_history as ah  # noqa: E402
import daily_history as dh  # noqa: E402
import research  # noqa: E402
from option_check import URL, occ  # noqa: E402
from optbot.config import NY  # noqa: E402

UTC = timezone.utc
START, END = date(2024, 2, 15), date(2024, 12, 31)
CACHE = ROOT / "data" / "raw" / "options"
ENTRY, EXIT = ((9, 30), (9, 45)), ((15, 0), (15, 45))
BASE_COST, COSTS = 5.0, (0.0, 2.5, 5.0, 10.0)
MIN_TRADES = 30


def strikes(spot: float) -> tuple[float, float]:
    short = float(int(spot) if int(spot) < spot else int(spot) - 1)
    return short, short - 1


def expiry(entry: date, trading: set[date]) -> date:
    d = entry + timedelta(days=7)
    for _ in range(5):
        if d in trading:
            return d
        d += timedelta(days=1)
    return d


def price_in(bars: list[dict], day: date, start: tuple, end: tuple) -> float | None:
    """Close of the last 1-minute bar that starts at or after `start` and ends by `end` on `day` (New York)."""
    lo = datetime(day.year, day.month, day.day, *start, tzinfo=NY)
    hi = datetime(day.year, day.month, day.day, *end, tzinfo=NY)
    best = None
    for b in bars:
        t = datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
        if lo <= t and t + timedelta(minutes=1) <= hi:
            best = b["c"]
    return best


def outcome(short_in: float, long_in: float, short_out: float, long_out: float, cost: float) -> dict:
    credit, debit = (short_in - long_in) * 100, (short_out - long_out) * 100
    gross = credit - debit
    risk = 100 - credit + 2 * cost
    pnl = gross - 4 * cost
    return {"credit": credit, "gross": gross, "pnl": pnl, "risk": risk, "r": pnl / risk}


def signal_days(rows: list[dict]) -> list[date]:
    return [r["day"] for r in rows if r["high"] > r["low"] and (r["close"] - r["low"]) / (r["high"] - r["low"]) < 0.2]


def verdict(signal: list[dict], control: list[dict]) -> tuple[bool, list[str]]:
    why = []
    if len(signal) < MIN_TRADES:
        why.append(f"{len(signal)} priced trades (< {MIN_TRADES})")
    if not signal or mean(t["pnl"] for t in signal) <= 0:
        why.append("average after base costs not above zero")
    if signal and control and mean(t["gross"] for t in signal) <= mean(t["gross"] for t in control):
        why.append("no better than the every-day control before costs")
    for name, cond in (("Feb-Jul", lambda d: d.month <= 7), ("Aug-Dec", lambda d: d.month >= 8)):
        half = [t["pnl"] for t in signal if cond(t["day"])]
        if not half or mean(half) <= 0:
            why.append(f"{name} not above zero")
    return not why, why


def _bars(symbol: str, d1: date, d2: date, keys) -> list[dict]:
    path = CACHE / f"{symbol}_{d1}_{d2}.json"
    if not path.exists():
        q = {"symbols": symbol, "timeframe": "1Min", "start": f"{d1}T12:00:00Z",
             "end": f"{d2 + timedelta(days=1)}T02:00:00Z", "limit": 10000}
        status, body = ah._http_get(f"{URL}?{urllib.parse.urlencode(q)}",
                                    {"APCA-API-KEY-ID": keys[0], "APCA-API-SECRET-KEY": keys[1]})
        if status != 200:
            raise SystemExit(f"Alpaca options error {status}: {json.dumps(body)[:200]}")
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps((body.get("bars") or {}).get(symbol, [])))
    return json.loads(path.read_text())


def run(entries: list[date], days: list[date], spot_945: dict, keys) -> tuple[list[dict], int]:
    trading, nxt = set(days), {a: b for a, b in zip(days, days[1:])}
    out, missing = [], 0
    for d1 in entries:
        d2 = nxt.get(d1)
        if d2 is None or d2 > END or d1 not in spot_945:
            continue
        ks, kl = strikes(spot_945[d1])
        exp = expiry(d1, trading)
        legs = [_bars(occ(exp, "put", k, "SPY"), d1, d2, keys) for k in (ks, kl)]
        p = [price_in(legs[0], d1, *ENTRY), price_in(legs[1], d1, *ENTRY),
             price_in(legs[0], d2, *EXIT), price_in(legs[1], d2, *EXIT)]
        if None in p:
            missing += 1
            continue
        t = outcome(*p, cost=BASE_COST)
        t.update(day=d1, **{f"pnl{c}": outcome(*p, cost=c)["pnl"] for c in COSTS})
        out.append(t)
    return out, missing


def describe(name: str, ts: list[dict], missing: int) -> str:
    if not ts:
        return f"  {name}: no priced trades ({missing} missing a price)"
    sens = ", ".join(f"${c:g}: {mean(t[f'pnl{c}'] for t in ts):+.1f}" for c in COSTS)
    return (f"  {name}: {len(ts)} priced ({missing} missing) | avg credit ${mean(t['credit'] for t in ts):.0f} | "
            f"gross {mean(t['gross'] for t in ts):+.1f} | after base costs {mean(t['pnl'] for t in ts):+.1f} "
            f"({mean(t['r'] for t in ts):+.3f}R) | won {sum(t['pnl'] > 0 for t in ts) / len(ts):.0%} | "
            f"by cost per crossing {sens}")


def main():
    keys = ah.load_keys()
    daily = [r for r in dh.load("SPY") if START <= r["day"] <= END]
    days = [r["day"] for r in daily]
    by_day = research.load_days(START, END, symbol="SPY")
    spot = {d: p for d in days if (p := price_in([{"t": b.t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                    "c": b.c} for b in by_day.get(d, [])], d, *ENTRY)) is not None}
    nxt = dict(zip(days, days[1:]))
    sig_entries = [nxt[d] for d in signal_days(daily) if d in nxt]
    signal, miss_s = run(sig_entries, days, spot, keys)
    control, miss_c = run(days, days, spot, keys)
    print(describe("Signal (after IBS < 0.2)", signal, miss_s))
    print(describe("Control (every day)", control, miss_c))
    ok, why = verdict(signal, control)
    print(f"  -> {'PASS: worth a forward paper test' if ok else 'FAIL: ' + '; '.join(why)}")


if __name__ == "__main__":
    main()
