"""Daily prices, and two faults that make dead companies look alive."""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class Bar:
    day: date
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True, slots=True)
class Span:
    ticker: str
    first: date
    last: date


def drop_filler(bars: list[Bar]) -> list[Bar]:
    """Remove the flat prices some feeds go on printing after a company is gone.

    A day with no trades, at exactly the last close, is not a price. One that moved is kept.
    """
    kept: list[Bar] = []
    for b in bars:
        if kept and b.volume == 0 and b.open == b.high == b.low == b.close == kept[-1].close:
            continue
        kept.append(b)
    return kept


def listings(ticker: str, bars: list[Bar], gap_days: int = 30) -> list[Span]:
    """Split a ticker's history wherever it stops for more than `gap_days`: the next owner is another company."""
    found: list[Span] = []
    for b in bars:
        if found and (b.day - found[-1].last).days <= gap_days:
            found[-1] = Span(ticker, found[-1].first, b.day)
        else:
            found.append(Span(ticker, b.day, b.day))
    return found
