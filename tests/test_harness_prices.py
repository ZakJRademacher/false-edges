from datetime import date, timedelta

import pytest

from harness.prices import Bar, drop_filler, listings

DAY = date(2020, 1, 6)


def bar(i, close, volume=1000, **other):
    return Bar(DAY + timedelta(days=i), other.get("open", close), other.get("high", close), other.get("low", close), close, volume)


def test_flat_prices_after_the_last_trade_are_dropped():
    real = [bar(0, 10), bar(1, 11)]
    assert drop_filler(real + [bar(2, 11, 0), bar(3, 11, 0)]) == real


def test_a_quiet_day_whose_price_moved_is_kept():
    quiet = [bar(0, 10), bar(1, 12, 0)]
    assert drop_filler(quiet) == quiet


def test_a_flat_day_with_trades_is_kept():
    flat = [bar(0, 10), bar(1, 10, 500)]
    assert drop_filler(flat) == flat


def test_a_ticker_used_again_years_later_is_a_second_listing():
    found = listings("ABC", [bar(0, 10), bar(1, 10), bar(400, 50), bar(401, 51)])
    assert [(x.first, x.last) for x in found] == [(DAY, DAY + timedelta(days=1)), (DAY + timedelta(days=400), DAY + timedelta(days=401))]


@pytest.mark.parametrize("gap, want", [(30, 1), (31, 2)])
def test_a_halt_of_up_to_thirty_days_is_the_same_company(gap, want):
    assert len(listings("ABC", [bar(0, 10), bar(gap, 10)])) == want
