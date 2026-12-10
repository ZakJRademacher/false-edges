"""Scripted minute bars for the replay tests (copied from the private bot's trading-day tests)."""
from datetime import date, datetime, time, timedelta

from optbot.config import NY
from optbot.market_calendar import session
from optbot.types import Bar


def bars_for(day: date, path: dict[str, float]) -> list[Bar]:
    """One bar per minute of the session. Each close holds the last price set at or before that minute."""
    start, close = session(day)
    marks = sorted((datetime.combine(day, time.fromisoformat(k), NY), v) for k, v in path.items())
    out, t = [], start
    while t < close:
        p = [v for m, v in marks if m <= t][-1]
        out.append(Bar(t, p, p + 0.2, p - 0.2, p, 1000))
        t += timedelta(minutes=1)
    return out


# Monday: breakout up at 9:40 (stop $1, target $2 -> hit at 10:05), up ~1% by 10:00 -> late call.
TREND_UP = {"09:30": 610.0, "09:40": 611.0, "10:05": 613.5, "10:10": 612.0}
FLAT = {"09:30": 605.2}
