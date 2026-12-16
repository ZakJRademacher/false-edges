from datetime import date, timedelta

from harness.companies import CURRENT, GUESSED, NAMED, Claim, fits, settle
from harness.prices import Bar

DAY = date(2020, 6, 30)
BARS = [Bar(DAY - timedelta(days=i), 20, 20, 20, 20, 1000) for i in range(5, -1, -1)]


def claim(company, backing, first=2016, last=2022, ticker="ABC"):
    return Claim(company, ticker, date(first, 1, 1), date(last, 12, 31), backing)


def test_a_ticker_fits_when_its_price_times_shares_matches_the_filed_value():
    """$20 x 100 million shares = $2.0 billion. The filing says $1.8 billion is in public hands: 0.9 of it."""
    assert fits(BARS, [(DAY, 1.8e9)], [(DAY, 100e6)]) is True


def test_another_companys_price_does_not_fit():
    """The same price against a company of a million shares: $1.8 billion is 90 times too much."""
    assert fits(BARS, [(DAY, 1.8e9)], [(DAY, 1e6)]) is False


def test_nothing_to_compare_is_neither_yes_nor_no():
    assert fits(BARS, [], [(DAY, 100e6)]) is None
    assert fits(BARS, [(DAY - timedelta(days=900), 1.8e9)], [(DAY, 100e6)]) is None


def test_the_better_backed_claim_keeps_the_ticker():
    owner, other = claim("Owner", CURRENT), claim("Other", NAMED)
    kept, dropped = settle([other, owner])
    assert kept == [owner] and dropped == [(other, owner)]


def test_equal_claims_both_go_because_nothing_says_who_is_right():
    a, b = claim("A", NAMED), claim("B", NAMED)
    kept, dropped = settle([a, b])
    assert kept == [] and {d[0].company for d in dropped} == {"A", "B"}


def test_owners_at_different_times_both_stay():
    early, late = claim("Early", GUESSED, 2016, 2017), claim("Late", CURRENT, 2019, 2022)
    assert settle([early, late]) == ([early, late], [])


def test_every_dropped_claim_names_its_rival_so_it_can_be_checked_by_hand():
    """A whole history once vanished this way when a company moved under a new parent."""
    old, new = claim("Old parent", NAMED, 2016, 2022), claim("New parent", CURRENT, 2018, 2022)
    assert settle([old, new])[1] == [(old, new)]
