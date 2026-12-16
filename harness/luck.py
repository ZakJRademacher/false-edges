"""Could luck explain it?

A rule's monthly gaps to its benchmark are redrawn at random many times, in blocks of neighbouring months so that a bad stretch
stays a bad stretch. The middle 95% of the redrawn averages is the range. The chance a rule is allowed shrinks with every rule tried.
"""
import math
import random
from dataclasses import dataclass
from itertools import accumulate
from statistics import NormalDist, mean

CLEARED, WORSE, CANT_TELL = "cleared the bar", "reliably worse", "can't tell"
ONE_TRY = 0.025                             # a 1-in-40 chance of a false alarm, if only one rule were ever tried
DEEPER_FALL = 0.05                          # how much further than the market a rule may fall and still pass


@dataclass(frozen=True, slots=True)
class Range:
    mean: float
    low: float
    high: float
    chance: float                           # the share of redraws at or below zero


def _at(ordered: list[float], share: float) -> float:
    spot = share * (len(ordered) - 1)
    i = int(spot)
    j = min(i + 1, len(ordered) - 1)
    return ordered[i] + (ordered[j] - ordered[i]) * (spot - i)


def resample(gaps: list[float], block: int, draws: int = 100_000, seed: int = 20261211) -> Range:
    """Redraw the gaps in blocks, wrapping round at the end. Running totals make a block cost two look-ups, whatever its length."""
    n, rng = len(gaps), random.Random(seed)
    if block < 1 or n < 2 * block:          # blocks as long as the history all have the same average, which looks like certainty
        raise ValueError(f"{n} gaps are too few for blocks of {block}: it takes at least two blocks")
    total = [0.0, *accumulate([*gaps, *gaps])]
    lengths = [block] * (n // block) + ([n % block] if n % block else [])
    means = []
    for _ in range(draws):
        drawn = 0.0
        for length in lengths:
            start = rng.randrange(n)
            drawn += total[start + length] - total[start]
        means.append(drawn / n)
    means.sort()
    return Range(mean(gaps), _at(means, 0.025), _at(means, 0.975), sum(m <= 0 for m in means) / draws)


def allowed_chance(tries: int) -> float:
    return ONE_TRY / tries


def verdict(narrow: Range, wide: Range, tries: int, deeper_fall: float = 0.0, second_test_ahead: bool = True) -> str:
    """`wide` is the same test with blocks twice as long. `deeper_fall` is the rule's worst fall less the market's.
    The luck test is the same both ways: reliably worse needs both ranges below zero and the chance above zero under the bar."""
    if all(r.high < 0 and 1 - r.chance <= allowed_chance(tries) for r in (narrow, wide)):
        return WORSE
    sure = all(r.low > 0 and r.chance <= allowed_chance(tries) for r in (narrow, wide))
    return CLEARED if sure and deeper_fall <= DEEPER_FALL and second_test_ahead else CANT_TELL


def edge_needed(error: float, tries: int, chance_to_see_it: float = 0.80) -> float:
    """The true edge a rule must have for this test to clear it most of the time.

    `error` is the uncertainty of the average: its 95% range is about 1.96 of these either side.
    """
    normal = NormalDist()
    return error * (normal.inv_cdf(1 - allowed_chance(tries)) + normal.inv_cdf(chance_to_see_it))


def growth(returns: list[float], per_year: int = 12) -> float:
    """What the money really grew by a year. The plain average is never lower."""
    return math.prod(1 + r for r in returns) ** (per_year / len(returns)) - 1


def worst_drop(returns: list[float]) -> float:
    """The deepest fall from any earlier high, the start included."""
    value = peak = 1.0
    worst = 0.0
    for r in returns:
        value *= 1 + r
        peak = max(peak, value)
        worst = max(worst, 1 - value / peak)
    return worst
