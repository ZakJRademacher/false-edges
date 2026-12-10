"""Small value types shared by the rules, contract choice, orders and log."""
from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(frozen=True)
class Bar:
    """One completed 1-minute QQQ bar, stamped with its start time in New York."""
    t: datetime
    o: float
    h: float
    l: float
    c: float
    v: int


@dataclass(frozen=True)
class Signal:
    setup: str                      # "morning" or "late"
    direction: str                  # "call" or "put"
    at: datetime
    ref_price: float                # QQQ price the stop and target are measured from
    stop_distance: float            # QQQ dollars
    target_distance: float | None   # QQQ dollars; None = no target, exit by time or stop
    exit_by: datetime
    facts: dict = field(default_factory=dict, compare=False)


@dataclass(frozen=True)
class Skip:
    setup: str
    at: datetime
    reason: str


@dataclass(frozen=True)
class OptionQuote:
    option_id: str
    expiry: date
    strike: float
    kind: str                       # "call" or "put"
    bid: float
    ask: float
    delta: float | None
    tick: float = 0.01              # the contract's price step at this price (QQQ: 0.01 everywhere)


@dataclass(frozen=True)
class OrderState:
    broker_order_id: str | None
    state: str                      # working, filled, cancelled, rejected, unknown
    filled_qty: int
    avg_price: float | None


@dataclass(frozen=True)
class Choice:
    quote: OptionQuote
    planned_risk: float             # dollars for one contract
