"""The whole harness on an invented market: no download, no account, about a minute.

    python examples/demo.py
    python examples/demo.py --save          # also writes results/demo.json, which the pages quote

The market is made up, so the truth is known. Some rules pick companies by rolling dice. One picks companies that
were given a real head start. A harness worth trusting has to tell them apart, and has to say how small an edge it would miss.
"""
import json
import math
import random
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from harness import companies, luck, portfolio, prices  # noqa: E402

YEARS, COMPANIES, SLOTS, MONTH, DICE = 7, 120, 12, 21, 16
HEAD_START = 0.20                           # what the good tenth earns a year on top of everyone else
SWING = 0.08                                # how far a typical rule strays from its index in a year
START = date(2016, 1, 4)
TRIES = json.loads((Path(__file__).resolve().parents[1] / "results" / "rules.json").read_text(encoding="utf-8"))["counts"]["tries"]   # every rule and rerun so far


@dataclass
class Market:
    days: list[date]
    raw: dict[str, list[prices.Bar]]
    good: set[str]
    ended: dict[str, tuple[date, float]]    # ticker: last real day, and the loss to book


def make_market(seed: int = 7) -> Market:
    rng = random.Random(seed)
    days = [d for i in range(YEARS * 366) if (d := START + timedelta(days=i)).weekday() < 5][:YEARS * 12 * MONTH]
    names = [f"T{i:03d}" for i in range(COMPANIES)]
    good = set(rng.sample(names[3:], SLOTS))
    market = [rng.gauss(0.0004, 0.010) for _ in days]
    raw = {}
    for name in names:
        price, bars = rng.uniform(20, 200), []
        for m in market:
            start = price
            price *= 1 + m + rng.gauss(HEAD_START / 252 if name in good else 0.0, 0.015)
            bars.append((start, price))
        raw[name] = [prices.Bar(d, o, max(o, c), min(o, c), c, 1e6) for d, (o, c) in zip(days, bars)]

    def stop(name, at, last_move):
        """Trading stops, and the feed goes on printing the last price with no trades behind it."""
        end = raw[name][at]
        c = end.close * (1 + last_move)
        raw[name][at:] = [prices.Bar(end.day, end.open, max(end.open, c), min(end.open, c), c, 9e6)]
        raw[name] += [prices.Bar(d, c, c, c, c, 0) for d in days[at + 1:]]
        return days[at]

    ended = {"T000": (stop("T000", 700, -0.60), 0.30), "T001": (stop("T001", 900, 0.25), 0.0), "T002": (stop("T002", 500, 0.0), 0.30)}
    reborn = days.index(next(d for d in days if d > days[500] + timedelta(days=400)))
    raw["T002"][reborn:] = [prices.Bar(d, 400.0, 400.0, 400.0, 400.0, 5e5) for d in days[reborn:]]          # another company takes the ticker
    return Market(days, raw, good, ended)


def monthly(daily: portfolio.Daily) -> list[float]:
    return [math.prod(1 + r for _, r in daily[i:i + MONTH]) - 1 for i in range(0, len(daily), MONTH)]


def run(market: Market, clean: dict[str, list[prices.Bar]], choose, slots: int = SLOTS, half_spread: float = 0.0015) -> list[float]:
    """A rule's monthly returns. `choose(names)` sees only the companies still trading on the day it picks."""
    picks = {}
    for i in range(0, len(market.days) - 1, MONTH):
        day = market.days[i]
        alive = [t for t in clean if t not in market.ended or day < market.ended[t][0]]
        picks[day] = [portfolio.Pick(t, t, half_spread, *((market.ended[t][0], None, market.ended[t][1]) if t in market.ended else ())) for t in choose(alive)]
    return monthly(portfolio.rebalance(picks, clean, market.days, slots))


def judged(rule: list[float], index: list[float], tries: int, draws: int) -> tuple[luck.Range, str]:
    gaps = [a - b for a, b in zip(rule, index, strict=True)]
    narrow, wide = luck.resample(gaps, 3, draws), luck.resample(gaps, 6, draws)
    return narrow, luck.verdict(narrow, wide, tries, luck.worst_drop(rule) - luck.worst_drop(index))


def false_alarms(rules: int, draws: int, edge: float = 0.0, seed: int = 11) -> float:
    """The share of rules with this true yearly edge that would look good if each were the only one tried."""
    rng, hits = random.Random(seed), 0
    for _ in range(rules):
        gaps = [rng.gauss(edge / 12, SWING / math.sqrt(12)) for _ in range(12 * YEARS)]
        hits += all(luck.resample(gaps, block, draws).chance <= luck.ONE_TRY for block in (3, 6))
    return hits / rules


def main(rules: int = 5000, draws: int = 1000) -> dict:
    out = {}
    market = make_market()
    clean = {t: prices.drop_filler(b) for t, b in market.raw.items()}
    print("1. Cleaning the prices")
    for t, what in (("T000", "collapsed"), ("T001", "was bought"), ("T002", "closed, and its ticker was reused")):
        spans = prices.listings(t, clean[t])
        print(f"   {t} {what}: {len(market.raw[t]) - len(clean[t])} fake prices removed, {len(spans)} owner{'s' if len(spans) > 1 else ''} of the ticker")
        out[t] = len(spans)
    sizes = [(market.days[1500], 400.0 * 50e6 * 0.9)]
    late = [b for b in clean["T002"] if b.day > market.ended["T002"][0]]
    print(f"   Is the new T002 the company that reported 50 million shares worth $18 billion? {companies.fits(late, sizes, [(market.days[1500], 50e6)])}")
    print(f"   Is it one that reported a million shares? {companies.fits(late, sizes, [(market.days[1500], 1e6)])}")

    print(f"\n2. {DICE} rules that roll dice, and one with a real head start, against the average company over seven years")
    index = run(market, clean, lambda names: names, slots=COMPANIES, half_spread=0.0)

    def roll(seed, **kw):
        dice = random.Random(seed)
        return run(market, clean, lambda names: dice.sample(names, SLOTS), **kw)

    yearly = lambda rule: 1200 * mean(a - b for a, b in zip(rule, index, strict=True))
    free, paid = [yearly(roll(s, half_spread=0.0)) for s in range(DICE)], [roll(s) for s in range(DICE)]
    results = [judged(r, index, DICE + 1, 5_000)[1] for r in paid]
    out["dice free"], out["dice paid"], out["dice cleared"] = mean(free), mean(yearly(r) for r in paid), results.count(luck.CLEARED)
    print(f"   Dice, with free trading:  {out['dice free']:+5.1f} points a year on average, as it should be")
    print(f"   Dice, after costs:        {out['dice paid']:+5.1f} on average, from {min(map(yearly, paid)):+.1f} to {max(map(yearly, paid)):+.1f}. {out['dice cleared']} of {DICE} cleared the bar")
    r, out["head start"] = judged(run(market, clean, lambda names: [n for n in names if n in market.good]), index, DICE + 1, 20_000)
    print(f"   Head start, after costs:  {1200 * r.mean:+5.1f} ({1200 * r.low:+.1f} to {1200 * r.high:+.1f}): {out['head start']}")

    print(f"\n3. How often does this fool me? {rules:,} worthless rules, each judged as if it were the only one")
    out["false alarms"] = share = false_alarms(rules, draws)
    print(f"   About {share:.0%} look good. Try 100 of them and the chance that at least one does is {1 - (1 - share) ** 100:.0%}.")

    print("\n4. And how small an edge would it miss?")
    error = SWING / math.sqrt(YEARS)
    for tries in (1, TRIES):
        out["needed 1" if tries == 1 else "needed tries"] = need = luck.edge_needed(error, tries)
        print(f"   After {tries:>3} {'tries' if tries > 1 else 'try'}, an edge must be about {100 * need:.0f} points a year to be seen 8 times in 10.")
    out["found"] = found = false_alarms(rules // 5, draws, edge=out["needed 1"], seed=12)
    print(f"   Checked by simulation for one rule: {found:.0%} of rules with that edge were found.")
    return out


def save(out: dict) -> None:
    """Rounded, so that the last decimals of another computer's arithmetic don't change the file."""
    path = Path(__file__).resolve().parents[1] / "results" / "demo.json"
    kept = {k.replace(" ", "_"): round(v, 3) if isinstance(v, float) else v for k, v in out.items()}
    path.write_text(json.dumps({**kept, "dice_rules": DICE, "tries": TRIES}, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    result = main()
    if "--save" in sys.argv[1:]:
        save(result)
