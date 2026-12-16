import math
import random

import pytest

from harness import luck


def test_the_range_of_a_constant_gap_is_that_gap():
    r = luck.resample([0.01] * 24, block=3, draws=200)
    assert (r.mean, r.low, r.high, r.chance) == pytest.approx((0.01, 0.01, 0.01, 0.0))


def test_the_spread_of_the_draws_matches_the_textbook_for_unrelated_months():
    """With blocks of one, the draws' spread is the sample's own spread over the square root of its length."""
    rng = random.Random(1)
    xs = [rng.gauss(0, 1) for _ in range(100)]
    sd = math.sqrt(sum((x - sum(xs) / 100) ** 2 for x in xs) / 100)
    r = luck.resample(xs, block=1, draws=20_000)
    assert (r.high - r.low) / 2 == pytest.approx(1.96 * sd / 10, rel=0.03)


def test_blocks_keep_a_bad_stretch_together():
    """Twelve bad months in a row make the average less certain than the same months scattered."""
    together = [-1.0] * 12 + [1.0] * 12
    scattered = [-1.0, 1.0] * 12
    wide, narrow = (luck.resample(x, block=6, draws=2000) for x in (together, scattered))
    assert wide.high - wide.low > 3 * max(narrow.high - narrow.low, 1e-9)


def test_the_allowed_chance_shrinks_with_every_try():
    assert luck.allowed_chance(1) == 0.025 and luck.allowed_chance(126) == pytest.approx(0.000198, abs=1e-6)


GOOD, WIDE = luck.Range(0.05, 0.01, 0.09, 0.0001), luck.Range(0.05, 0.005, 0.1, 0.0001)


@pytest.mark.parametrize("narrow, wide, tries, other, want", [
    (GOOD, WIDE, 126, {}, luck.CLEARED),
    (GOOD, WIDE, 1000, {}, luck.CANT_TELL),                                           # 0.0001 isn't enough after a thousand tries
    (GOOD, luck.Range(0.05, -0.01, 0.1, 0.0001), 126, {}, luck.CANT_TELL),             # falls apart with longer blocks
    (GOOD, WIDE, 126, {"deeper_fall": 0.06}, luck.CANT_TELL),                          # fell over five points further than the market
    (GOOD, WIDE, 126, {"second_test_ahead": False}, luck.CANT_TELL),
    (luck.Range(0.05, -0.01, 0.09, 0.0001), WIDE, 1, {}, luck.CANT_TELL),
    (luck.Range(-0.05, -0.09, -0.01, 1.0), luck.Range(-0.05, -0.1, -0.005, 1.0), 126, {}, luck.WORSE),
    (luck.Range(-0.05, -0.09, -0.01, 1.0), luck.Range(-0.05, -0.1, 0.01, 0.9), 126, {}, luck.CANT_TELL),       # longer blocks reach above zero
    (luck.Range(-0.05, -0.09, -0.01, 0.99), luck.Range(-0.05, -0.1, -0.005, 0.99), 126, {}, luck.CANT_TELL)])  # below zero, within luck: the same bar both ways
def test_verdicts(narrow, wide, tries, other, want):
    assert luck.verdict(narrow, wide, tries, **other) == want


def test_worst_drop_counts_the_start_as_a_peak():
    assert luck.worst_drop([-0.5, 1.0, -0.2]) == pytest.approx(0.5) and luck.worst_drop([0.1, 0.1]) == 0


def test_growth_is_not_the_average():
    """Lose half, then gain half: the average is zero and a quarter of the money is gone."""
    assert luck.growth([-0.5, 0.5], per_year=2) == pytest.approx(-0.25)


def test_the_edge_a_test_can_see():
    """Seven years of gaps that swing 8 points a year: the average is known to 8 / sqrt(7) = 3.02 points.
    One rule needs 1.96 + 0.84 of those, 8.5 points. The 126th needs 3.54 + 0.84, 13.3 points."""
    error = 0.08 / math.sqrt(7)
    assert luck.edge_needed(error, tries=1) == pytest.approx(0.0847, abs=0.0002)
    assert luck.edge_needed(error, tries=126) == pytest.approx(0.1325, abs=0.0005)


def test_blocks_too_long_to_show_any_spread_are_refused():
    """A wrapped block as long as the history always has the same average, so the range would shrink to a point and look certain."""
    with pytest.raises(ValueError):
        luck.resample([0.5, -0.4, 0.3], block=3)
    with pytest.raises(ValueError):
        luck.resample([0.5, -0.4, 0.3, 0.1, 0.2], block=3)
    assert luck.resample([0.5, -0.4, 0.3, 0.1, 0.2, -0.3], block=3, draws=500).high > 0.1
