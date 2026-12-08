"""Replay the two setups over past days to check how often they fire (plan Task 9, design §4.3).

    .venv\\Scripts\\python scripts\\replay.py --days 63

Read-only: fetches each day's minute bars from Robinhood (the session refuses order tools), runs
morning_signal minute by minute from 9:35 to 10:30 and late_signal at close - 30 min, exactly as the bot
would see the bars live (a bar counts once it has completed). Setups and skips go to replay.db, never the
live log. Pass: 1.5-2.0 signals per trading day combined (each setup fires at most once a day).
"""
import argparse
import statistics
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from optbot import config as c  # noqa: E402
from optbot import log  # noqa: E402
from optbot.config import NY  # noqa: E402
from optbot.market_calendar import session  # noqa: E402
from optbot.rules import late_signal, morning_signal  # noqa: E402
from optbot.types import Signal, Skip  # noqa: E402

DB = ROOT / "replay.db"
MINUTE = timedelta(minutes=1)


def replay_day(day: date, bars: list, prev_close: float | None) -> dict:
    """{"morning": Signal | Skip, "late": Signal | Skip} for one day, using only completed bars."""
    opens, close = session(day)
    out = {}
    for m in range(c.RANGE_MINUTES, 61):                      # 9:35 .. 10:30
        now = opens + m * MINUTE
        r = morning_signal([b for b in bars if b.t + MINUTE <= now], now)
        if r is not None:
            out["morning"] = r
            break
    entry = close - c.LATE_ENTRY_BEFORE_CLOSE
    upto = [b for b in bars if b.t + MINUTE <= entry]
    out["late"] = late_signal(prev_close, upto, entry) if prev_close else Skip("late", entry, "no previous close")
    return out


def _reason_group(reason: str) -> str:
    return f"move below {c.LATE_THRESHOLD:.2%}" if reason.startswith("move ") else reason


def summarise(results: dict[date, dict]) -> dict:
    signals = Counter(s for day in results.values() for s, r in day.items() if isinstance(r, Signal))
    skips = Counter(_reason_group(r.reason) for day in results.values() for r in day.values() if isinstance(r, Skip))
    days = len(results)
    return {"days": days, "signals": {s: signals[s] for s in ("morning", "late")},
            "per_day": round(sum(signals.values()) / days, 2) if days else 0.0, "skips": dict(skips)}


def usable_days(days: list[date], bars_by_day: dict) -> list[date]:
    """Days with real bars whose previous trading day also has real bars (for the previous close).
    Robinhood keeps real minute bars for about six weeks; older days come back as synthesized filler,
    which the parser drops, leaving them empty."""
    return [d for prev, d in zip(days, days[1:]) if bars_by_day[prev] and bars_by_day[d]]


def _trading_days_before(today: date, n: int) -> list[date]:
    days, d = [], today - timedelta(days=1)
    while len(days) < n + 1:                                  # one extra for the first day's previous close
        if session(d) is not None:
            days.append(d)
        d -= timedelta(days=1)
    return sorted(days)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=63)
    ap.add_argument("--account", default="XXXX", help="last 4 digits of the MCP account (only used to sign in)")
    args = ap.parse_args()

    from optbot.robinhood import RobinhoodSession
    from optbot.robinhood_broker import RobinhoodBroker

    days = _trading_days_before(datetime.now(NY).date(), args.days)
    session_ = RobinhoodSession(read_only=True)
    try:
        broker = RobinhoodBroker(session_, account_number="")    # reads market data only
        bars_by_day = {}
        for d in days:
            bars_by_day[d] = broker.minute_bars(d, session(d)[1])
            print(f"\r  fetched {d}  ({len(bars_by_day)}/{len(days)})", end="", flush=True)
        print()
    finally:
        session_.close()

    DB.unlink(missing_ok=True)
    for suffix in ("-wal", "-shm"):
        Path(f"{DB}{suffix}").unlink(missing_ok=True)
    conn = log.open_log(DB)
    usable = usable_days(days, bars_by_day)
    if not usable:
        raise SystemExit("no days with real minute bars to replay")
    previous = dict(zip(days[1:], days))
    results, short_days = {}, []
    for d in usable:
        bars = bars_by_day[d]
        if len(bars) < 360 and session(d)[1].hour == 16:
            short_days.append((d.isoformat(), len(bars)))
        results[d] = replay_day(d, bars, bars_by_day[previous[d]][-1].c)
        for setup, r in results[d].items():
            if isinstance(r, Signal):
                log.record_setup(conn, d, setup, r.at, r.direction, {**r.facts, "ref_price": r.ref_price,
                                 "stop_distance": r.stop_distance})
            else:
                log.record_skip(conn, d, setup, r.at, r.reason)

    no_data = len(days) - 1 - len(usable)
    if no_data:
        print(f"  {no_data} of {len(days) - 1} requested days left out: Robinhood has no real minute bars for them")
    s = summarise(results)
    print(f"\nReplay of {s['days']} trading days ({min(results)} to {max(results)}), rules {c.RULES_VERSION}")
    print(f"  morning signals {s['signals']['morning']:3d}  ({s['signals']['morning'] / s['days']:.0%} of days)")
    print(f"  late signals    {s['signals']['late']:3d}  ({s['signals']['late'] / s['days']:.0%} of days)")
    print(f"  signals per day {s['per_day']:.2f}   pass: 1.5-2.0 -> {'PASS' if 1.5 <= s['per_day'] <= 2.0 else 'FAIL'}")
    print("  skip reasons:")
    for reason, n in sorted(s["skips"].items(), key=lambda kv: -kv[1]):
        print(f"    {n:3d}  {reason}")
    morning = [r for day in results.values() for k, r in day.items() if k == "morning" and isinstance(r, Signal)]
    late_moves = [abs(r.facts["morning_return"]) for day in results.values()
                  for k, r in day.items() if k == "late" and isinstance(r, Signal)]
    if morning:
        print(f"  morning: median signal time {statistics.median_low(sorted(r.at for r in morning)):%H:%M}, "
              f"median stop {statistics.median(r.stop_distance / r.ref_price for r in morning):.2%} of QQQ")
    if late_moves:
        print(f"  late: median |move to 10:00| {statistics.median(late_moves):.2%}")
    if short_days:
        print(f"  days with few bars (data gap?): {short_days}")
    print(f"  setups and skips written to {DB.name}")


if __name__ == "__main__":
    main()
