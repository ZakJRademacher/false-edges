"""The two setups as pure functions: completed 1-minute bars in, Signal / Skip / None out.

None means "nothing yet, keep watching". A Skip means the setup is over for today, with a reason
the review page shows. Bars are stamped with their START time in New York, so the 9:59 bar
closes at 10:00.
"""
from datetime import datetime, time, timedelta

from optbot import config as c
from optbot.market_calendar import session
from optbot.types import Bar, Signal, Skip


def _at(now: datetime, t: time) -> datetime:
    return now.replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)


def _bar_at(bars: list[Bar], t: datetime) -> Bar | None:
    return next((b for b in bars if b.t == t), None)


def morning_signal(bars: list[Bar], now: datetime) -> Signal | Skip | None:
    """Opening-range breakout (design §4.1).

    - Range = the five bars stamped 9:30-9:34. Once now >= 9:35, if any is missing:
      Skip("morning", now, "range incomplete").
    - Before 9:35: None.
    - Look at bars stamped 9:35 up to (not including) 10:30, in order. The FIRST one whose close
      is above the range high -> direction "call"; below the range low -> "put".
      ref_price = that bar's close.
      stop_distance = max(abs(ref_price - range_mid), ref_price * c.MIN_STOP_PCT)
      target_distance = c.TARGET_MULTIPLE * stop_distance
      exit_by = c.MORNING_EXIT on today's date; at = now.
      facts must include "range_high", "range_low", "range_mid", "breakout_time" (bar.t ISO
      string) and "volume_ratio" (breakout bar volume / average volume of the five range bars).
    - No breakout yet and now >= 10:30: Skip("morning", now, "no breakout by 10:30").
    - Otherwise None.
    """
    range_end = _at(now, time(9, 30)) + timedelta(minutes=c.RANGE_MINUTES)
    if now < range_end:
        return None
    range_bars = [_bar_at(bars, range_end - timedelta(minutes=c.RANGE_MINUTES - i)) for i in range(c.RANGE_MINUTES)]
    if None in range_bars:
        return Skip("morning", now, "range incomplete")
    high = max(b.h for b in range_bars)
    low = min(b.l for b in range_bars)
    mid = (high + low) / 2
    cutoff = _at(now, c.MORNING_ENTRY_CUTOFF)

    for b in bars:
        if not range_end <= b.t < cutoff or low <= b.c <= high:
            continue
        stop = max(abs(b.c - mid), b.c * c.MIN_STOP_PCT)
        avg_volume = sum(r.v for r in range_bars) / len(range_bars)
        return Signal(
            setup="morning",
            direction="call" if b.c > high else "put",
            at=now,
            ref_price=b.c,
            stop_distance=stop,
            target_distance=c.TARGET_MULTIPLE * stop,
            exit_by=_at(now, c.MORNING_EXIT),
            facts={"range_high": high, "range_low": low, "range_mid": mid,
                   "breakout_time": b.t.isoformat(),
                   "volume_ratio": b.v / avg_volume if avg_volume else None},
        )

    if now >= cutoff:
        return Skip("morning", now, f"no breakout by {c.MORNING_ENTRY_CUTOFF:%H:%M}")
    return None


def late_signal(prev_close: float, bars: list[Bar], now: datetime) -> Signal | Skip | None:
    """Late-day follow-through (design §4.2). Decides at close - 30 min, exits by close - 5 min."""
    open_close = session(now.date())
    if open_close is None:
        return None
    close = open_close[1]
    entry_at = close - c.LATE_ENTRY_BEFORE_CLOSE
    if now < entry_at:
        return None
    ten = _bar_at(bars, _at(now, c.LATE_SIGNAL_TIME) - timedelta(minutes=1))  # the bar closing at 10:00
    if ten is None:
        return Skip("late", now, "no 10:00 price")
    move = ten.c / prev_close - 1
    if abs(move) < c.LATE_THRESHOLD:
        return Skip("late", now, f"move {abs(move):.2%} below {c.LATE_THRESHOLD:.2%}")
    ref = bars[-1].c
    return Signal(
        setup="late",
        direction="call" if move > 0 else "put",
        at=now,
        ref_price=ref,
        stop_distance=ref * c.LATE_STOP,
        target_distance=None,
        exit_by=close - c.LATE_EXIT_BEFORE_CLOSE,
        facts={"prev_close": prev_close, "price_at_10": ten.c, "morning_return": move,
               "entry_price_ref": ref},
    )
