"""Trading sessions from the published holiday schedule. Unknown years raise, so the bot never guesses."""
import json
from datetime import date, datetime, time, timedelta
from functools import cache
from importlib.resources import files

from optbot.config import NY


class UnknownYear(Exception):
    """The calendar file has no schedule for this year."""


@cache
def _calendar() -> dict:
    return json.loads(files("optbot").joinpath("data/nasdaq_calendar.json").read_text())


def _year(day: date) -> dict:
    year = _calendar()["years"].get(str(day.year))
    if year is None:
        raise UnknownYear(f"No market calendar for {day.year}; add it from the published schedule")
    return year


def session(day: date) -> tuple[datetime, datetime] | None:
    """Open and close for a trading day in New York time, or None when the market is shut."""
    year = _year(day)
    if day.weekday() >= 5 or day.isoformat() in year["closed"]:
        return None
    cal = _calendar()
    close = year["early_close"].get(day.isoformat(), cal["regular_close"])
    return (datetime.combine(day, time.fromisoformat(cal["regular_open"]), NY),
            datetime.combine(day, time.fromisoformat(close), NY))


def next_trading_day(day: date) -> date:
    day += timedelta(days=1)
    while session(day) is None:
        day += timedelta(days=1)
    return day


def trading_days_ahead(from_day: date, to_day: date) -> int:
    """How many trading sessions after from_day, up to and including to_day."""
    count, day = 0, from_day
    while day < to_day:
        day += timedelta(days=1)
        if session(day) is not None:
            count += 1
    return count
