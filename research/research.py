"""Score the v2 rule candidates fixed in plans/research-plan-v2.md. Read-only research; nothing here trades.

    .venv\\Scripts\\python research\\research.py                    (training years, all four candidates)
    .venv\\Scripts\\python research\\research.py --held-out M1      (held-out years, ONE candidate, once)

Uses the months alpaca_history.py cached in data/raw/. The held-out run leaves a marker in data/raw/ and
refuses to run a second time, so the held-out years can't be looked at repeatedly.
"""
import argparse
import sys
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

import alpaca_history as ah  # noqa: E402
import replay  # noqa: E402
from optbot import config as c  # noqa: E402
from optbot import stats  # noqa: E402
from optbot.market_calendar import session  # noqa: E402
from optbot.rules import late_signal  # noqa: E402
from optbot.types import Signal  # noqa: E402

TRAIN = (date(2016, 1, 1), date(2022, 12, 31))
HELD_OUT = (date(2023, 1, 1), date(2026, 11, 30))
MINUTE = timedelta(minutes=1)
MARKER = ah.CACHE / "held_out_used.txt"


def _exit(day: date):
    return session(day)[1] - c.LATE_EXIT_BEFORE_CLOSE


def _close_at(bars, t):
    """Close of the bar that finishes at t (stamped t - 1 minute), or None."""
    return next((b.c for b in bars if b.t == t - MINUTE), None)


def m1(day: date, bars: list) -> Signal | None:
    """First five minutes set the direction; stop at the far side of that range; hold to close - 5 min."""
    opens = session(day)[0]
    first = [next((b for b in bars if b.t == opens + i * MINUTE), None) for i in range(c.RANGE_MINUTES)]
    if None in first or first[-1].c == first[0].o:
        return None
    up = first[-1].c > first[0].o
    ref, high, low = first[-1].c, max(b.h for b in first), min(b.l for b in first)
    stop = max(ref - low if up else high - ref, ref * c.MIN_STOP_PCT)
    return Signal("morning", "call" if up else "put", opens + c.RANGE_MINUTES * MINUTE, ref, stop, None, _exit(day),
                  {"range_high": high, "range_low": low})


def m2(day: date, bars: list, prev_close: float) -> Signal | None:
    """The v1 breakout with no target, held to close - 5 min."""
    s = replay.replay_day(day, bars, prev_close)["morning"]
    return replace(s, target_distance=None, exit_by=_exit(day)) if isinstance(s, Signal) else None


def l1(day: date, bars: list, prev_close: float, threshold: float = c.LATE_THRESHOLD) -> Signal | None:
    """Direction of the move from the previous close to close - 30 min, if at least `threshold` (0.25%)."""
    entry = session(day)[1] - c.LATE_ENTRY_BEFORE_CLOSE
    ref = _close_at(bars, entry)
    if ref is None or abs(ref / prev_close - 1) < threshold:
        return None
    return Signal("late", "call" if ref > prev_close else "put", entry, ref, ref * c.LATE_STOP, None, _exit(day),
                  {"prev_close": prev_close, "move": ref / prev_close - 1})


def l2(day: date, bars: list, prev_close: float) -> Signal | None:
    """The v1 late signal, only when the close - 60 -> close - 30 move points the same way."""
    entry = session(day)[1] - c.LATE_ENTRY_BEFORE_CLOSE
    s = late_signal(prev_close, [b for b in bars if b.t + MINUTE <= entry], entry)
    if not isinstance(s, Signal):
        return None
    before, now = _close_at(bars, entry - timedelta(minutes=30)), _close_at(bars, entry)
    if before is None or now is None or (now - before) * (1 if s.direction == "call" else -1) <= 0:
        return None
    return s


CANDIDATES = {"M1": lambda d, b, p: m1(d, b), "M2": m2, "L1": l1, "L2": l2}


def load_days(start: date, end: date, symbol: str = "QQQ") -> dict:
    """Regular-hours bars by day from the cached months (fetching any month not yet cached)."""
    by_day, keys = {}, None
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        if not (ah.CACHE / f"{symbol}-{y}-{m:02d}.json").exists() and keys is None:
            keys = ah.load_keys()
        for b in ah.load_month(y, m, keys, date.today(), symbol)[0]:
            by_day.setdefault(b.t.date(), []).append(b)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    ah.install_calendar(ah.infer_calendar(by_day))
    return by_day


def run(name: str, by_day: dict, start: date, end: date) -> list[dict]:
    days = sorted(d for d in by_day if session(d) is not None)
    trades = []
    for prev, d in zip(days, days[1:]):
        if start <= d <= end:
            s = CANDIDATES[name](d, by_day[d], by_day[prev][-1].c)
            if s is not None:
                reason, _, r = replay.play_out(s, by_day[d])
                trades.append({"day": d, "reason": reason, "r": r, "est": replay.option_estimate(s.stop_distance, r)})
    return trades


def summary(trades: list[dict]) -> dict:
    est = [t["est"] for t in trades if t["est"]]
    q, o = stats.r_interval([t["r"] for t in trades]), stats.r_interval([e["r"] for e in est])
    return {"n": len(trades), "won": sum(t["r"] > 0 for t in trades), "qqq": q, "opt": o,
            "dollars": sum(e["pnl"] for e in est)}


def show(name: str, trades: list[dict]) -> dict:
    s = summary(trades)
    (qm, ql, qh), (om, ol, oh) = s["qqq"], s["opt"]
    print(f"  {name}: {s['n']} trades, {s['won'] / s['n']:.0%} won | QQQ {qm:+.3f}R ({ql:+.3f} to {qh:+.3f}) | "
          f"option est {om:+.3f}R ({ol:+.3f} to {oh:+.3f}), ${s['dollars']:+,.0f}")
    years = sorted({t["day"].year for t in trades})
    print("      by year (option est):", "  ".join(
        f"{y} {stats.r_interval([t['est']['r'] for t in trades if t['day'].year == y and t['est']])[0]:+.2f}"
        for y in years))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--held-out", choices=sorted(CANDIDATES), help="score ONE candidate on the held-out years")
    args = ap.parse_args()
    if args.held_out:
        if MARKER.exists():
            raise SystemExit(f"The held-out years were already used ({MARKER.read_text().strip()}). Not running again.")
        by_day = load_days(HELD_OUT[0] - timedelta(days=10), HELD_OUT[1])
        MARKER.write_text(f"{args.held_out} on {date.today()}\n")
        print(f"Held-out years {HELD_OUT[0]} to {HELD_OUT[1]}, candidate {args.held_out} (one run only)")
        s = show(args.held_out, run(args.held_out, by_day, *HELD_OUT))
        print("  PASS: range above zero" if s["opt"][1] > 0 else "  FAIL: range not above zero")
        return

    by_day = load_days(*TRAIN)
    print(f"Training years {TRAIN[0]} to {TRAIN[1]} (held-out years not loaded)")
    results = {name: show(name, run(name, by_day, *TRAIN)) for name in CANDIDATES}
    qualify = {n: s for n, s in results.items() if s["opt"][1] > 0}
    if not qualify:
        print("\nNo candidate's option-estimate range is above zero: none goes to the held-out years.")
    else:
        best = max(qualify, key=lambda n: qualify[n]["opt"][0])
        print(f"\nQualify: {', '.join(qualify)}. Selected for the single held-out run: {best}")


if __name__ == "__main__":
    main()
