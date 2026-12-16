"""Which company did a ticker belong to, and when?

Filings name companies by number and prices name them by ticker. Nothing free joins the two for companies that are gone, so each
join is a claim with a strength, tested against the size the company itself reported.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import median

from harness.prices import Bar

CURRENT, NAMED, GUESSED = 2, 1, 0           # the regulator's own list; the ticker in a filing's name; a guess that fitted the prices
PLAUSIBLE = (0.2, 1.5)                      # value in public hands over price x shares: insiders hold some, so under 1 is normal


@dataclass(frozen=True, slots=True)
class Claim:
    company: str
    ticker: str
    first: date
    last: date
    backing: int

    def overlaps(self, other: "Claim") -> bool:
        return self.first <= other.last and other.first <= self.last


def fits(bars: list[Bar], floats: list[tuple[date, float]], shares: list[tuple[date, float]]) -> bool | None:
    """Does this ticker's price match the company's reported size? None when there's nothing to compare.

    `floats` is the dollar value in public hands as filed, and `shares` the number of shares, each with its date.
    """
    ratios = []
    for day, value in floats:
        near = [b for b in bars if day - timedelta(days=10) <= b.day <= day]
        counts = [(abs((d - day).days), n) for d, n in shares if abs((d - day).days) <= 365]
        if near and counts and value > 0:
            size = near[-1].close * min(counts, key=lambda c: c[0])[1]
            if size > 0:
                ratios.append(value / size)
    return PLAUSIBLE[0] <= median(ratios) <= PLAUSIBLE[1] if ratios else None


def settle(claims: list[Claim]) -> tuple[list[Claim], list[tuple[Claim, Claim]]]:
    """One owner per ticker at a time. The better-backed claim wins, and equal claims both go.

    Also returns each dropped claim with the rival that beat it. Read that list, biggest company first: a company that moves under a
    new parent loses its own past here, and no error is raised.
    """
    dropped: dict[int, tuple[Claim, Claim]] = {}
    for i, a in enumerate(claims):
        for j in range(i + 1, len(claims)):
            b = claims[j]
            if a.ticker != b.ticker or a.company == b.company or not a.overlaps(b):
                continue
            if a.backing <= b.backing:
                dropped.setdefault(i, (a, b))
            if b.backing <= a.backing:
                dropped.setdefault(j, (b, a))
    return [c for i, c in enumerate(claims) if i not in dropped], [dropped[i] for i in sorted(dropped)]
