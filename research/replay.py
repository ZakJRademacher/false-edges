"""Replay the two setups over past days to check how often they fire (plan Task 9, design §4.3).

    .venv\\Scripts\\python research\\replay.py --days 63

Read-only: fetches each day's minute bars from Robinhood (the session refuses order tools), runs
morning_signal minute by minute from 9:35 to 10:30 and late_signal at close - 30 min, exactly as the bot
would see the bars live (a bar counts once it has completed). Setups and skips go to replay.db, never the
live log. Pass: 1.5-2.0 signals per trading day combined (each setup fires at most once a day).
"""
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from optbot import config as c  # noqa: E402
from optbot import stats  # noqa: E402
from optbot.market_calendar import session  # noqa: E402
from optbot.rules import late_signal, morning_signal  # noqa: E402
from optbot.types import Signal, Skip  # noqa: E402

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


def play_out(signal: Signal, bars: list) -> tuple[str, datetime, float]:
    """Follow a signal minute by minute, as the bot manages a trade: (exit reason, exit time, R in QQQ terms).

    R is the QQQ move in the trade's direction divided by the stop distance: -1 at the stop, +2 at the
    target. A bar that touches both stop and target counts as the stop (the cautious reading of one bar),
    and a bar opening past a level exits at its open. With no hit, the trade exits at the last close
    before exit_by.
    """
    sign = 1 if signal.direction == "call" else -1
    stop_at = signal.ref_price - sign * signal.stop_distance
    target_at = None if signal.target_distance is None else signal.ref_price + sign * signal.target_distance
    r = lambda price: sign * (price - signal.ref_price) / signal.stop_distance  # noqa: E731
    last = signal.ref_price
    for b in bars:
        if b.t < signal.at:
            continue
        if b.t >= signal.exit_by:
            break
        worst, best = (b.l, b.h) if sign == 1 else (b.h, b.l)
        if sign * (worst - stop_at) <= 0:
            return "stop", b.t, r(b.o if sign * (b.o - stop_at) <= 0 else stop_at)
        if target_at is not None and sign * (best - target_at) >= 0:
            return "target", b.t, r(b.o if sign * (b.o - target_at) >= 0 else target_at)
        last = b.c
    return "time", signal.exit_by, r(last)


SPREAD_DOLLARS = 4.0    # assumed bid-ask cost of one contract ($0.04 a share), paid once across entry and exit


def option_estimate(stop_distance: float, r_qqq: float) -> dict | None:
    """Rough option result for a QQQ result, with no historical option prices to go on.

    Picks the delta that puts the bot's planned risk (delta x stop x 100 + spread) at $50, kept inside the
    0.30-0.55 band; None where even 0.30 risks more than $90 (the bot would skip). The option's P&L is
    delta x QQQ move x 100 minus the spread. Ignores time decay and delta changing as QQQ moves.
    """
    delta = min(max((c.R_TARGET - SPREAD_DOLLARS) / (stop_distance * 100), c.DELTA_MIN), c.DELTA_MAX)
    risk = delta * stop_distance * 100 + SPREAD_DOLLARS
    if risk > c.R_MAX:
        return None
    pnl = delta * r_qqq * stop_distance * 100 - SPREAD_DOLLARS
    return {"delta": delta, "risk": risk, "pnl": pnl, "r": pnl / risk}


def score(results: dict[date, dict], bars_by_day: dict) -> dict:
    """Each signal played to its exit, grouped by setup, with the option estimate alongside."""
    out = {"morning": [], "late": []}
    for d, day in sorted(results.items()):
        for setup, sig_ in day.items():
            if isinstance(sig_, Signal):
                reason, when, r = play_out(sig_, bars_by_day[d])
                out[setup].append({"day": d, "reason": reason, "r": r, "est": option_estimate(sig_.stop_distance, r)})
    return out


def _print_score(name: str, trades: list[dict]) -> None:
    if not trades:
        print(f"  {name}: no trades")
        return
    rs = [t["r"] for t in trades]
    mean, low, high = stats.r_interval(rs)
    reasons = Counter(t["reason"] for t in trades)
    print(f"  {name}: {len(trades)} trades, {sum(r > 0 for r in rs)} won, "
          f"exits {reasons['target']} target / {reasons['stop']} stop / {reasons['time']} time")
    rng = f"likely range {low:+.2f} to {high:+.2f}" if low is not None else "too few for a range"
    print(f"    QQQ terms:        average {mean:+.2f}R ({rng})")
    est = [t["est"] for t in trades if t["est"]]
    if est:
        m, lo, hi = stats.r_interval([e["r"] for e in est])
        rng = f"likely range {lo:+.2f} to {hi:+.2f}" if lo is not None else "too few for a range"
        print(f"    option estimate:  average {m:+.2f}R ({rng}), about ${sum(e['pnl'] for e in est):+,.0f} "
              f"over {len(est)} trades; {len(trades) - len(est)} skipped as risk above ${c.R_MAX:.0f}")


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
