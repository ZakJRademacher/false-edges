"""Every expected figure here is worked out by hand in the test's own words."""
from datetime import date, timedelta

import pytest

from harness.portfolio import Account, Entry, Listing, Pick, half_spread, hold_fixed, rebalance
from harness.prices import Bar

D = [date(2020, 1, 6) + timedelta(days=i) for i in range(6)]


def bars(*prices, start=0):
    """Open and close of each day, given as pairs."""
    return [Bar(D[start + i], o, max(o, c), min(o, c), c, 1000) for i, (o, c) in enumerate(prices)]


def grown(daily):
    value = 1.0
    for _, r in daily:
        value *= 1 + r
    return value


@pytest.mark.parametrize("traded, want", [(200e6, 0.0005), (100e6, 0.0015), (25e6, 0.0030)])
def test_less_traded_companies_cost_more(traded, want):
    assert half_spread(traded) == want


def test_one_holding_bought_at_the_open_pays_half_the_spread():
    """All the money in one share: bought at 100, closes at 110. A 1% half-spread leaves 1.10 - 0.01 = 1.09."""
    got = rebalance({D[0]: [Pick("A", "A", 0.01)]}, {"A": bars((100, 100), (100, 110))}, D[:2], slots=1)
    assert grown(got) == pytest.approx(1.09)


def test_a_choice_is_traded_on_the_next_day_never_the_same_one():
    prices = {"A": bars((100, 200), (200, 200), (200, 200))}
    assert grown(rebalance({D[0]: [Pick("A", "A", 0.0)]}, prices, D[:3], slots=1)) == pytest.approx(1.0)


def test_dropping_a_name_sells_it_and_keeping_one_costs_only_the_difference():
    """Two halves, both flat. B is swapped for C: 0.5 sold and 0.5 bought at 1% each. A is untouched."""
    flat = {k: bars(*[(10, 10)] * 4) for k in "ABC"}
    a, b, c = (Pick(k, k, 0.01) for k in "ABC")
    got = rebalance({D[0]: [a, b], D[2]: [a, c]}, flat, D[:4], slots=2)
    first = 1 - 2 * 0.5 * 0.01                                             # 0.99 after buying both halves
    value = first                                                           # A and B are worth 0.5 each, cash is -0.01
    half = value / 2                                                        # new target 0.495: A trimmed by 0.005, B sold whole, C bought
    assert grown(got) == pytest.approx(value - 0.01 * (0.5 - half) - 0.01 * 0.5 - 0.01 * half)


def test_a_company_that_stops_trading_is_booked_as_a_loss():
    """Bought at 10, last close 10, then nothing: 30% is lost."""
    got = rebalance({D[0]: [Pick("A", "A", 0.0)]}, {"A": bars((10, 10), (10, 10))}, D[:4], slots=1, ending_loss=0.30)
    assert grown(got) == pytest.approx(0.70)


def test_a_paid_takeover_loses_nothing():
    got = rebalance({D[0]: [Pick("A", "A", 0.0, loss=0.0)]}, {"A": bars((10, 10), (10, 10))}, D[:4], slots=1)
    assert grown(got) == pytest.approx(1.0)


def test_prices_after_the_listing_ends_belong_to_someone_else():
    """The ticker jumps to 100 under a new owner. The holder of the old company doesn't get that."""
    prices = {"A": bars((10, 10), (10, 10), (100, 100), (100, 100))}
    got = rebalance({D[0]: [Pick("A", "A", 0.0, last=D[1])]}, prices, D[:4], slots=1, ending_loss=0.30)
    assert grown(got) == pytest.approx(0.70)


def test_a_new_ticker_for_the_same_company_is_followed_at_the_same_value():
    """The new series is on another scale (50, not 10). It rises 10%, and so does the holding."""
    prices = {"OLD": bars((10, 10), (10, 10)), "NEW": bars((50, 50), (50, 55), start=2)}
    got = rebalance({D[0]: [Pick("A", "OLD", 0.0, last=D[1], then=Listing("NEW", D[3]))]}, prices, D[:4], slots=1)
    assert grown(got) == pytest.approx(1.10)


def test_a_company_still_trading_on_the_last_day_is_not_an_ending():
    assert grown(rebalance({D[0]: [Pick("A", "A", 0.0)]}, {"A": bars(*[(10, 10)] * 3)}, D[:3], slots=1)) == pytest.approx(1.0)


def test_idle_money_earns_the_bill_rate():
    got = rebalance({}, {}, D[:2], bills={D[0]: 0.0252})
    assert [r for _, r in got] == pytest.approx([0.0001, 0.0001])


def test_fixed_holds_are_sold_at_the_open_after_the_set_number_of_days():
    """Half the money, bought at 10 on day 0 and sold at 12 two days later: 0.5 x 20% = 10%."""
    got = hold_fixed([Entry(D[0], Pick("A", "A", 0.0), 1)], {"A": bars((10, 10), (10, 10), (12, 99), (99, 99))}, D[:4], slots=2, hold=2)
    assert grown(got) == pytest.approx(1.10)


def test_the_best_ranked_entries_get_the_free_slots():
    prices = {"A": bars((10, 10), (10, 10)), "B": bars((10, 20), (20, 20))}
    entries = [Entry(D[0], Pick("A", "A", 0.0), 1), Entry(D[0], Pick("B", "B", 0.0), 2)]
    assert grown(hold_fixed(entries, prices, D[:2], slots=1, hold=5)) == pytest.approx(2.0)


def test_selling_more_than_is_held_is_refused():
    """Otherwise the cash from shares nobody owned would appear from nowhere."""
    book = Account({"A": bars((10, 10))}, D[0])
    book.buy("A", Pick("A", "A", 0.0), D[0], 0.5)
    with pytest.raises(ValueError):
        book.buy("A", Pick("A", "A", 0.0), D[0], -0.6)
    with pytest.raises(ValueError):
        book.buy("B", Pick("A", "A", 0.0), D[0], -0.1)
    assert book.cash == pytest.approx(0.5)


def test_a_holding_that_cannot_be_sold_does_not_pay_for_its_replacement():
    """A has no price on the day it's swapped for B, so there's no money to buy B. A goes on to double, B doubles too: 2.0, not 3.0."""
    a = [b for b in bars((10, 10), (10, 10), (0.1, 0.1), (20, 20)) if b.day != D[2]]
    got = rebalance({D[0]: [Pick("A", "A", 0.0)], D[1]: [Pick("B", "B", 0.0)]}, {"A": a, "B": bars((10, 10), (10, 10), (10, 10), (20, 20))}, D[:4], slots=1)
    assert grown(got) == pytest.approx(2.0)


def test_losing_everything_ends_at_nothing_and_stays_there():
    got = rebalance({D[0]: [Pick("A", "A", 0.0, loss=1.0)]}, {"A": bars((10, 10), (10, 10))}, D[:5], slots=1)
    assert [r for _, r in got] == pytest.approx([0, 0, -1, 0, 0])


def test_a_company_bought_again_is_held_for_its_full_time():
    """A vanishes after day 1 at no loss and is bought again on day 3, for 3 days. The first purchase's sale, due on day 4, must not touch it:
    the price doubles overnight into day 5, and only a holder gets that."""
    first, again = Pick("A", "A", 0.0, loss=0.0), Pick("A", "A2", 0.0)
    prices = {"A": bars((10, 10), (10, 10)), "A2": bars((10, 10), (10, 10), (20, 20), start=3)}
    got = hold_fixed([Entry(D[1], first, 1), Entry(D[3], again, 1)], prices, D[:6], slots=1, hold=3)
    assert grown(got) == pytest.approx(2.0)
