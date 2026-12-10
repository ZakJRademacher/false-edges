from datetime import date, time

import pytest

from optbot.market_calendar import UnknownYear, next_trading_day, session, trading_days_ahead


def test_regular_day():
    open_, close = session(date(2026, 12, 7))
    assert (open_.time(), close.time()) == (time(9, 30), time(16, 0))
    assert open_.tzinfo is not None and str(open_.tzinfo) == "America/New_York"


def test_christmas_closed():
    assert session(date(2026, 12, 25)) is None


def test_christmas_eve_half_day():
    assert session(date(2026, 12, 24))[1].time() == time(13, 0)


def test_weekend_closed():
    assert session(date(2026, 12, 5)) is None
    assert session(date(2026, 12, 6)) is None


def test_unknown_year_raises():
    with pytest.raises(UnknownYear):
        session(date(2030, 1, 2))


def test_trading_days_ahead_skips_holiday():
    assert trading_days_ahead(date(2026, 12, 24), date(2026, 12, 28)) == 1


def test_trading_days_ahead_same_day_is_zero():
    assert trading_days_ahead(date(2026, 12, 4), date(2026, 12, 4)) == 0


def test_next_trading_day_crosses_new_year():
    assert next_trading_day(date(2026, 12, 31)) == date(2027, 1, 4)
