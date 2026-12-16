"""Turn a rule's choices into daily returns, after costs.

Starts with 1.0 in cash. Each day runs in this order: holdings whose company has stopped trading are booked, trades happen at the
open and pay half the bid-ask spread, idle cash earns the Treasury-bill rate, and everything is valued at the close.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from harness.prices import Bar

Prices = dict[str, list[Bar]]
Daily = list[tuple[date, float]]
DUST = 1e-12


@dataclass(frozen=True, slots=True)
class Listing:
    """The ticker a company moved to."""
    ticker: str
    last: date | None = None
    then: "Listing | None" = None


@dataclass(frozen=True, slots=True)
class Pick:
    company: str
    ticker: str
    half_spread: float
    last: date | None = None                # the last day this ticker meant this company; None: the end of its prices
    then: Listing | None = None
    loss: float | None = None               # lost if it stops trading; None: the account's usual assumption


@dataclass(frozen=True, slots=True)
class Entry:
    day: date
    pick: Pick
    rank: float                             # on a busy day, the highest go first


def half_spread(dollars_a_day: float) -> float:
    """What one trade costs, by how much of the company changes hands on a middling day."""
    return 0.0005 if dollars_a_day > 100e6 else 0.0015 if dollars_a_day > 25e6 else 0.0030


@dataclass(slots=True)
class _Held:
    pick: Pick
    ticker: str
    last: date
    then: Listing | None
    shares: float
    price: float


class Account:
    def __init__(self, prices: Prices, end: date, bills: dict[date, float] | None = None, ending_loss: float = 0.30):
        self._prices, self._end, self._bills, self._ending_loss = prices, end, bills or {}, ending_loss
        self._by_day: dict[str, dict[date, Bar]] = {}
        self._rate, self._value = 0.0, 1.0
        self.cash, self.held = 1.0, {}

    def bar(self, ticker: str, day: date, last: date | None = None) -> Bar | None:
        """That day's prices, unless the ticker has passed to another company."""
        if ticker not in self._by_day:
            self._by_day[ticker] = {b.day: b for b in self._prices.get(ticker, [])}
        return None if last and day > last else self._by_day[ticker].get(day)

    def _last(self, ticker: str, stated: date | None) -> date:
        bars = self._prices.get(ticker)
        return stated or (bars[-1].day if bars else date.min)

    def book_endings(self, day: date) -> None:
        for key, h in list(self.held.items()):
            if h.last >= day or h.last >= self._end:
                continue
            if h.then:
                self._follow(h, day)
            else:
                loss = self._ending_loss if h.pick.loss is None else h.pick.loss
                self.cash += h.shares * h.price * (1 - loss)
                del self.held[key]

    def _follow(self, h: _Held, day: date) -> None:
        """Same company, new ticker. Its value carries over, not its share count: the two series can be on different scales."""
        new = h.then
        opens = next((b.open for b in self._prices.get(new.ticker, []) if b.day >= day), None)
        if opens:
            h.shares, h.price = h.shares * h.price / opens, opens
        h.ticker, h.last, h.then = new.ticker, self._last(new.ticker, new.last), new.then

    def worth_at_open(self, day: date) -> float:
        bars = ((h, self.bar(h.ticker, day, h.last)) for h in self.held.values())
        return self.cash + sum(h.shares * (b.open if b else h.price) for h, b in bars)

    def buy(self, key, pick: Pick, day: date, dollars: float) -> bool:
        """Trade that many dollars at the open (negative sells). False when there's no price today."""
        h = self.held.get(key)
        bar = self.bar(h.ticker, day, h.last) if h else self.bar(pick.ticker, day, pick.last)
        if not bar:
            return False
        if dollars < 0 and (h.shares if h else 0.0) + dollars / bar.open < -DUST:
            raise ValueError(f"{pick.company}: tried to sell more than is held")
        if not h:
            h = self.held[key] = _Held(pick, pick.ticker, self._last(pick.ticker, pick.last), pick.then, 0.0, bar.open)
        h.shares += dollars / bar.open
        self.cash -= dollars + abs(dollars) * pick.half_spread
        if h.shares <= DUST:
            del self.held[key]
        return True

    def sell_all(self, key, day: date) -> bool:
        h = self.held[key]
        bar = self.bar(h.ticker, day, h.last)
        return bool(bar) and self.buy(key, h.pick, day, -h.shares * bar.open)

    def close(self, day: date) -> float:
        """Value everything at the close. Returns the day's gain."""
        self._rate = self._bills.get(day, self._rate)
        self.cash *= 1 + self._rate / 252
        for h in self.held.values():
            if bar := self.bar(h.ticker, day, h.last):
                h.price = bar.close
        before, self._value = self._value, self.cash + sum(h.shares * h.price for h in self.held.values())
        return self._value / before - 1 if before else 0.0                  # nothing left to gain or lose


def rebalance(choices: dict[date, list[Pick]], prices: Prices, days: list[date], slots: int = 25, **account) -> Daily:
    """Hold an equal part of each pick. A choice made on one day is traded at the NEXT day's open.

    Names that drop out are sold, and the rest are topped up or trimmed. Only the dollars that change hands pay a cost. If a name
    that should go has no price that day it stays, and the new ones are bought only as far as the cash stretches.
    """
    book = Account(prices, days[-1], **account)
    due = {after: picks for made, picks in sorted(choices.items()) if (after := next((d for d in days if d > made), None))}
    daily = []
    for day in days:
        book.book_endings(day)
        if day in due:
            part = book.worth_at_open(day) / slots
            wanted = {p.company: p for p in due[day][:slots]}
            leaving = [k for k, h in book.held.items() if k not in wanted or h.ticker != wanted[k].ticker]
            stuck = [k for k in leaving if not book.sell_all(k, day)]
            for key, pick in wanted.items():
                bar = book.bar(pick.ticker, day, pick.last)
                change = part - (book.held[key].shares * bar.open if bar and key in book.held else 0.0)
                if stuck and change > 0:
                    change = min(change, max(0.0, book.cash) / (1 + pick.half_spread))
                if abs(change) > DUST:
                    book.buy(key, pick, day, change)
        daily.append((day, book.close(day)))
    return daily


def hold_fixed(entries: Iterable[Entry], prices: Prices, days: list[date], slots: int = 20, hold: int = 60, **account) -> Daily:
    """Buy on each entry's day and sell at the open `hold` trading days later. Never borrows, and skips entries when every slot is full."""
    book = Account(prices, days[-1], **account)
    by_day: dict[date, list[Entry]] = {}
    for e in entries:
        by_day.setdefault(e.day, []).append(e)
    sales: dict[int, list[tuple[str, _Held]]] = {}
    daily = []
    for i, day in enumerate(days):
        book.book_endings(day)
        for key, bought in sales.pop(i, []):
            if book.held.get(key) is bought and not book.sell_all(key, day):    # it may have vanished since, and been bought again
                sales.setdefault(i + 1, []).append((key, bought))           # no price today, so try again tomorrow
        todays = sorted(by_day.get(day, []), key=lambda e: (-e.rank, e.pick.company))
        part = book.worth_at_open(day) / slots if todays else 0.0
        for e in todays:
            key, room = e.pick.company, max(0.0, book.cash) / (1 + e.pick.half_spread)
            if key not in book.held and len(book.held) < slots and book.buy(key, e.pick, day, min(part, room)):
                sales.setdefault(i + hold, []).append((key, book.held[key]))
        daily.append((day, book.close(day)))
    return daily
