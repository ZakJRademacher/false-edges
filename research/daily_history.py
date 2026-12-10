"""Daily history for research round 3 (plans/research-plan-round3.md). Read-only, free public data.

    .venv\\Scripts\\python research\\daily_history.py        (fetch what's missing, then print the data checks)

QQQ, SPY, ^VXN, ^IRX from Yahoo's chart API; VIX from Cboe. Everything stops at 2024-12-31 (LIMIT), so the
sealed 2025-2026 block is never downloaded. Raw responses are cached in data/raw/daily/ (git-ignored).
"""
import json
import sys
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "raw" / "daily"
NY = ZoneInfo("America/New_York")
LIMIT = date(2024, 12, 31)
START_TS, END_TS = 915148800, 1735689600          # 1999-01-01 and 2025-01-01, 00:00 UTC
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{}?period1={}&period2={}&interval=1d&events=div%2Csplit"
CBOE = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{}_History.csv"
YAHOO_NAMES = {"QQQ": "QQQ", "SPY": "SPY", "VXN": "%5EVXN", "IRX": "%5EIRX"}


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode()


def _cached(name: str, url: str) -> str:
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(_get(url), encoding="utf-8")
    return path.read_text(encoding="utf-8")


def _day(ts: int) -> date:
    return datetime.fromtimestamp(int(ts), NY).date()


def parse_yahoo(body: dict) -> tuple[list[dict], dict[date, float], int]:
    """(rows, dividends, days dropped for a missing price). Prices are split-adjusted, not dividend-adjusted."""
    res = body["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    rows, dropped = [], 0
    for i, ts in enumerate(res["timestamp"]):
        d = _day(ts)
        if d > LIMIT:
            continue
        bar = {k: q[k][i] for k in ("open", "high", "low", "close")}
        if any(v is None for v in bar.values()):
            dropped += 1
            continue
        rows.append({"day": d, **bar})
    divs = {_day(e["date"]): e["amount"] for e in (res.get("events") or {}).get("dividends", {}).values()
            if _day(e["date"]) <= LIMIT}
    return rows, divs, dropped


def parse_cboe(text: str) -> dict[date, float]:
    out = {}
    for line in text.strip().splitlines()[1:]:
        f = line.split(",")
        d = datetime.strptime(f[0], "%m/%d/%Y").date()
        if d <= LIMIT:
            out[d] = float(f[4])
    return out


def align(days: list[date], series: dict[date, float]) -> tuple[dict[date, float], int]:
    """The series on each trading day, carrying the last known value over gaps; also the number filled."""
    known = sorted(series)
    out, filled, j, last = {}, 0, 0, None
    for d in days:
        while j < len(known) and known[j] <= d:
            last = series[known[j]]
            j += 1
        if d not in series:
            filled += 1
        out[d] = last
    return out, filled


def trailing_yield(divs: dict[date, float], day: date, price: float) -> float:
    """Dividends paid in the 365 days up to and including day, divided by price."""
    return sum(a for d, a in divs.items() if day - timedelta(days=365) < d <= day) / price


def _yahoo(symbol: str):
    return parse_yahoo(json.loads(_cached(f"{symbol}.json",
                                          YAHOO.format(YAHOO_NAMES[symbol], START_TS, END_TS))))


def load(symbol: str) -> list[dict]:
    """Daily rows for QQQ or SPY, 1999 to 2024."""
    return _yahoo(symbol)[0]


def dividends(symbol: str) -> dict[date, float]:
    return _yahoo(symbol)[1]


def load_series(name: str) -> dict[date, float]:
    """VXN or IRX (Yahoo) or VIX, VIX3M, VIX6M (Cboe), by day, in published units (percent)."""
    if name in ("VIX", "VIX3M", "VIX6M"):
        return parse_cboe(_cached(f"{name}.csv", CBOE.format(name)))
    return {r["day"]: r["close"] for r in _yahoo(name)[0]}


def main():
    for sym in ("QQQ", "SPY"):
        rows, divs, dropped = _yahoo(sym)
        print(f"{sym}: {len(rows)} days {rows[0]['day']} to {rows[-1]['day']}, {dropped} dropped, "
              f"{len(divs)} dividends")
    days = [r["day"] for r in load("QQQ") if r["day"] >= date(2001, 2, 1)]
    for name in ("VXN", "VIX", "IRX"):
        s = load_series(name)
        _, filled = align(days, s)
        print(f"{name}: {len(s)} values {min(s)} to {max(s)}; {filled} trading days filled from the day before")
    cboe = parse_cboe(_cached("VXN_cboe.csv", CBOE.format("VXN")))
    yv = load_series("VXN")
    both = [d for d in cboe if d in yv and d <= date(2015, 12, 31)]
    gaps = [abs(cboe[d] - yv[d]) for d in both]
    print(f"VXN Yahoo vs Cboe, {len(both)} shared days to 2015: median gap {median(gaps):.3f}, "
          f"max {max(gaps):.2f} -> {'OK' if median(gaps) < 0.1 else 'CHECK FAILED'}")


if __name__ == "__main__":
    sys.exit(main())
