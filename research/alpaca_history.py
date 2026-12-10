"""Score the two setups over years of QQQ minute bars from Alpaca's free market data.

    .venv\\Scripts\\python research\\set_alpaca_keys.py          (once: saves your Alpaca keys)
    .venv\\Scripts\\python research\\alpaca_history.py --start 2016-01

Read-only market data; nothing here can trade. Each finished month is saved under data/raw/ (git-ignored),
so later runs only fetch what's new. Asks for the full consolidated feed and falls back to IEX (one
exchange) if the free plan refuses it. Holidays and early closes before 2026 are worked out from the data:
a weekday with no bars was a holiday, and a day whose bars stop before 13:30 closed at 13:00.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

from optbot import market_calendar  # noqa: E402
from optbot.config import NY  # noqa: E402
from optbot.types import Bar  # noqa: E402

URL = "https://data.alpaca.markets/v2/stocks/bars"
CACHE = ROOT / "data" / "raw"
RATE_LIMIT_WAIT_S = 60


def load_keys() -> tuple[str, str]:
    """A free Alpaca account's market-data keys, from the environment (never stored in the repo)."""
    key_id, secret = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET_KEY")
    if not key_id or not secret:
        raise SystemExit("Set ALPACA_KEY_ID and ALPACA_SECRET_KEY (free Alpaca market-data keys).")
    return key_id, secret


def _http_get(url: str, headers: dict) -> tuple[int, dict]:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read() or b"{}")
        except ValueError:
            return exc.code, {}


def fetch_month(year: int, month: int, keys: tuple[str, str], get=_http_get, sleep=time.sleep,
                feed: str = "sip", symbol: str = "QQQ") -> tuple[list[dict], str]:
    """Every 1-minute bar Alpaca has for the month (all sessions), and the feed it came from."""
    end = date(year + (month == 12), month % 12 + 1, 1)
    headers = {"APCA-API-KEY-ID": keys[0], "APCA-API-SECRET-KEY": keys[1]}
    bars, token = [], None
    while True:
        q = {"symbols": symbol, "timeframe": "1Min", "start": f"{date(year, month, 1)}T00:00:00Z",
             "end": f"{end}T00:00:00Z", "limit": 10000, "adjustment": "raw", "feed": feed}
        if token:
            q["page_token"] = token
        status, body = get(f"{URL}?{urllib.parse.urlencode(q)}", headers)
        if status == 429:
            sleep(RATE_LIMIT_WAIT_S)
            continue
        if status == 403 and feed == "sip":
            return fetch_month(year, month, keys, get, sleep, feed="iex", symbol=symbol)
        if status in (401, 403):
            raise SystemExit(f"Alpaca refused the keys ({status}: {body.get('message', '')}). "
                             "Check them and run set_alpaca_keys.py again.")
        if status != 200:
            raise SystemExit(f"Alpaca error {status}: {body}")
        bars += (body.get("bars") or {}).get(symbol) or []
        token = body.get("next_page_token")
        if not token:
            return bars, feed


def parse_bars(raw: list[dict]) -> list[Bar]:
    """Regular-hours bars (9:30 to 15:59 New York time), stamped in New York time."""
    out = []
    for b in raw:
        t = datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
        if (9, 30) <= (t.hour, t.minute) < (16, 0):
            out.append(Bar(t, float(b["o"]), float(b["h"]), float(b["l"]), float(b["c"]), int(b["v"])))
    return out


def infer_calendar(bars_by_day: dict[date, list[Bar]]) -> dict[str, dict]:
    """Holidays (weekdays with no bars) and 13:00 early closes, for the span the data covers."""
    years: dict[str, dict] = defaultdict(lambda: {"closed": [], "early_close": {}})
    d, last = min(bars_by_day), max(bars_by_day)
    while d <= last:
        if d.weekday() < 5:
            y = years[str(d.year)]
            bars = bars_by_day.get(d)
            if not bars:
                y["closed"].append(d.isoformat())
            elif (bars[-1].t.hour, bars[-1].t.minute) < (13, 30):
                y["early_close"][d.isoformat()] = "13:00"
        d += timedelta(days=1)
    return dict(years)


def install_calendar(years: dict[str, dict]) -> None:
    """Add inferred years to the market calendar for this run only. Published years are never replaced."""
    known = market_calendar._calendar()["years"]
    for year, sched in years.items():
        known.setdefault(year, sched)


def load_month(year: int, month: int, keys, today: date, symbol: str = "QQQ") -> tuple[list[Bar], str]:
    path = CACHE / f"{symbol}-{year}-{month:02d}.json"
    if path.exists():
        cached = json.loads(path.read_text())
        return [Bar(datetime.fromisoformat(t), o, h, low, c, v) for t, o, h, low, c, v in cached["bars"]], cached["feed"]
    raw, feed = fetch_month(year, month, keys, symbol=symbol)
    bars = parse_bars(raw)
    if (year, month) < (today.year, today.month):  # only finished months are kept
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"feed": feed, "bars": [[b.t.isoformat(), b.o, b.h, b.l, b.c, b.v] for b in bars]}))
    return bars, feed


def main():
    import replay
    from replay import _print_score, replay_day, score

    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2016-01", help="first month, YYYY-MM")
    args = ap.parse_args()
    keys = load_keys()
    today = datetime.now(NY).date()
    y, m = map(int, args.start.split("-"))
    bars, feeds = [], set()
    while (y, m) <= (today.year, today.month):
        month_bars, feed = load_month(y, m, keys, today)
        bars += month_bars
        feeds.add(feed)
        print(f"\r  {y}-{m:02d}: {len(month_bars):6d} bars ({feed})", end="", flush=True)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    print()

    by_day: dict[date, list[Bar]] = defaultdict(list)
    for b in bars:
        if b.t < datetime.now(NY) - timedelta(days=1):
            by_day[b.t.date()].append(b)
    install_calendar(infer_calendar(by_day))
    days = sorted(d for d in by_day if market_calendar.session(d) is not None)
    results = {d: replay_day(d, by_day[d], by_day[prev][-1].c) for prev, d in zip(days, days[1:])}
    scored = score(results, by_day)

    print(f"\nQQQ, {min(results)} to {max(results)}: {len(results)} trading days, feed {'/'.join(sorted(feeds))}, "
          f"rules {replay.c.RULES_VERSION}")
    for year in sorted({d.year for d in results}):
        print(f"\n{year}")
        for name in ("morning", "late"):
            _print_score(name, [t for t in scored[name] if t["day"].year == year])
    print("\nAll years")
    for name in ("morning", "late"):
        _print_score(name, scored[name])
    _print_score("both", scored["morning"] + scored["late"])

    out = CACHE / "trades.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", "setup", "exit", "r_qqq", "r_option_est"])
        for name in ("morning", "late"):
            for t in scored[name]:
                w.writerow([t["day"], name, t["reason"], round(t["r"], 4), round(t["est"]["r"], 4) if t["est"] else ""])
    print(f"\n  every trade written to {out}")


if __name__ == "__main__":
    main()
