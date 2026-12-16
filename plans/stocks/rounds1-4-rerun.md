# Stock research, rounds 1 to 4 rerun: rules A to E on the rebuilt company list (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Rules A to E (rounds 1 to 4) are the last ones still scored on the first company list, which held about half of the
large companies that later disappeared, and on prices where no holding was ever delisted. Zak asked for this rerun on
2026-12-12, so every stock rule rests on the same data.

## The rules do not change

| Rule | What it buys | Plan |
|---|---|---|
| A | the top tenth of earnings surprises, held 60 trading days, 20 slots of 5% | round 1 |
| B | the 25 best on profitability, cash yield and 12-1 month return, monthly | round 1 |
| B capped | the same, no stock above 8% | round 2 |
| C | the top tenth of report scores on release day, held 60 trading days, 20 slots | round 3 |
| D | every stock ten trading days before its expected earnings date, 20 slots | round 3 |
| E | rule D's trades in the top tenth of report scores, 20 slots | round 4 |

Same years (2016-01-01 to 2022-12-30), same filter ($5, $10 million a day), same costs, same order when slots are full.

## What does change: the data, all decided before running

1. **Company list:** `universe2.json` (6,210 companies) in place of `universe.json` (5,192). Earnings release dates are
   fetched from SEC for the companies that are new on it.
2. **Filler bars dropped and the newest-tag lookup**, both already in the shared code since rounds 3 and 7. Rule B has never
   been run with either; rule A never with them; rules D and E never with the filler bars gone.
3. **Delistings are now booked, so how they pay matters for the first time.** Round 1's flat -30% was written when none was
   ever booked. Most listings end in a takeover paid in full, and a 30% charge on those would be a plain error. Main result:
   round 12's treatment (a listing that ends within a year after a deal filing pays its last price, any other ending loses
   30%). The flat -30% is reported beside it. **If the two give different verdicts, the harsher one stands.**
4. **Ticker changes keep their value**, not their share count.
5. **Share counts are carried through splits** and must be believable, as in the round 5 rerun: for rule B's cash yield, and for
   the report score's "shares grew by no more than 2%" item (rules C and E), where a split read as the company issuing shares.
6. **Out-of-date figures count as missing in rule B** (over 200 days old), as in every rule since round 3.
7. **Companies priced as another company are left out** (the nine from the round 5 rerun, and any the audit finds).
8. **False price jumps are corrected** with the round 5 rerun's table, plus any the audit proves. International Paper's
   adjusted prices are negative; a ticker with a price of zero or less uses the split-adjusted ones (dividends left out).

**The picks are made and audited before any return is computed:** every company held by a main rule, for the days it is
held, is checked for adjustment changes over 12% and overnight moves over 30%; rule B's picks also for such faults in the
year before, which its momentum ranking would seek out. Busy trading for a company's supposed size and ticker changes are
listed too. Real moves are left alone. Then the returns are computed, once.

## Scoring and bar

As before: A, C, D and E weekly against SPY (13-week blocks), B monthly (3-month blocks), 10,000 draws, seed 20261211, 95%
range, one-sided p; worst drop within 5 points of SPY's. B must also beat the QUAL/MTUM blend. Seventeen rules and one rerun have
been tried; these are six more looks at the same years: **p at most 0.025 / 24 = 0.0010** for each.

The complement test is added, as in every round since round 6 (worst drop at most two thirds of SPY's, Sharpe at least SPY's).

## How much each change matters (never used for the verdict)

For every rule: the new list with the old handling (changes 3 to 8 off); the old list with every fix; the old list with the old
handling, next to the figure first recorded (they differ by the filler bars and the lookup alone).

## Exploratory (never used for the verdict)

Costs doubled; without dead companies; every ending -100%; without the best stock (the one adding most to the return).
For E, the bottom tenth.

## What we expect

About the same answers. More dead companies can be bought, but most were taken over, often at a premium, so A to E may come out
slightly better. B without GameStop's January 2021 should still trail SPY. A pass would be surprising.

## What the pick audit found (2026-12-12, before any return was computed)

Checked: 73 adjustment changes or overnight moves in what the main rules held, 107 companies traded heavily for their size, the
two ticker changes while held, and every held company's name against its ticker (1,307 companies).

- **One new false price jump, corrected:** TGNA 2017-06-01 (showed -79%, really about -3%: holders got one Cars.com share for every three).
  It had been noticed in round 3's independent check and never corrected.
- **The other 72 are real:** 16 are splits, spin-offs and special dividends, properly adjusted, and 56 are
  takeover bids, earnings shocks, the 2020 crash and GameStop.
- **No new company priced as another.** Names that differ are later renames (Beyond as NXH, Owens & Minor as ACH).
- **Left as it is:** SPDR Gold Trust files reports like a company, so rule A can buy it. One holding.
- The companies new to the list with no earnings date (324) are mostly shell companies formed to buy another one, which
  have no earnings to release; a sample of 12 was checked at SEC.

The picks are remade after the correction, because rule B's momentum reads the same prices.

---

Results go below this line after the run.


## Results (scored once, 2026-12-12; 2016-01-04 to 2022-12-30, rule B from its first trade on 2017-02-01)

Full output: `docs/stock-rounds1-4-rerun.json`. **Rule E was corrected afterwards and is now
inconclusive; see the correction and the independent check at the end.**

| | First result | Rerun: minus SPY per year | Every ending -30% | Worst drop (SPY) | Beats SPY? |
|---|---|---|---|---|---|
| A, earnings surprise | -3.4% | **-3.1%** (-9.7% to +3.6%), p 0.81 | -3.5% | 38.3% (31.7%) | **inconclusive** |
| B, monthly tilt | +6.8% | **+6.9%** (-16.6% to +43.5%), p 0.37 | +4.8% | 49.7% (23.9%) | **inconclusive** |
| B, no stock above 8% | +3.5% | **+3.6%** (-16.5% to +33.1%), p 0.43 | +1.5% | 49.7% (23.9%) | **inconclusive** |
| C, report score on release day | -7.6%, fail | **-3.2%** (-8.2% to +1.9%), p 0.89 | -4.5% | 32.3% (31.7%) | **inconclusive** |
| D, held into the earnings date | -7.8% | **-5.1%** (-16.6% to +6.6%), p 0.80 | -6.0% | 46.8% (31.7%) | **inconclusive** |
| E, strong report, held into it | -9.5%, fail | **-7.2%** (-14.5% to +0.5%), p 0.97 | -7.6% (-14.9% to -0.1%) | 31.5% (31.7%) | **fail** |

None complements SPY either: every worst drop is about SPY's or far deeper, and every Sharpe ratio is lower. For E the main range just
touches zero and the flat -30% range does not, so by the rule set beforehand the harsher verdict stands.

**Without its best stock:** A -3.2% (Sleep Number), **B -4.3% (GameStop)**, B capped -4.3% (GameStop), C -4.2% (Big 5 Sporting Goods), D -5.6%
(RH), E -8.1% (Sleep Number). B's whole lead is still one stock.

**How much each change matters** (minus SPY per year):

| | A | B | B capped | C | D | E |
|---|---|---|---|---|---|---|
| Old list, old handling | -3.6% | +5.9% | +2.6% | -7.6% | -7.8% | -9.4% |
| New list, old handling | -3.4% | +5.8% | +2.5% | -7.4% | -6.3% | -8.4% |
| Old list, every fix | -3.2% | +6.8% | +3.5% | -4.6% | -6.7% | -8.8% |
| New list, every fix (the rerun) | -3.1% | +6.9% | +3.6% | -3.2% | -5.1% | -7.2% |

The first row comes out within a point of the first results, as it should: only the filler bars and the lookup differ.

**What moved rule C,** measured one at a time after the run, on the new list from -7.4%: TEGNA's false crash corrected, to -6.2%; takeovers paid in
full and ticker changes kept at their value, to -4.9%; splits no longer read as share issues, to -3.2% (43 of 522 holdings
changed).

**Exploratory** (minus SPY per year): costs doubled A -4.1%, B +5.5%, C -4.2%, D -8.1%, E -9.7%; without dead companies A -2.8%, B +7.0%, C -3.3%, D -2.4%,
E -7.2%; every ending -100% A -5.0%, B +0.1%, C -7.7%, D -7.9%, E -8.7%. E's bottom tenth +2.3% (-9.0% to +14.1%): the weakest reports
still did better into earnings than the strongest.

**Reading.** No answer changed in the direction that matters: none of these rules beat SPY or sat usefully beside it. The missing dead
companies, the reason for the rerun, changed each rule by two points a year at most. The data faults mattered as much, and
nearly all pushed the same way: they had made the rules look worse than they were. So "buying strong reports reliably loses to SPY" (round
3's fail) does not hold up; "shows no edge" does.

**Correction to this plan (2026-12-12, after the run).** "Why" and change 3 above say no holding had ever been delisted in the first runs. That
is wrong. Counted on the original prices, the first runs booked 1 ending for A, 5 for C, 4 for D and 1 for E, each as a 30% loss,
and most were takeovers paid in full (Red Hat, WellCare, Kansas City Southern, Xilinx). Only companies whose prices carried on flat
after they left were never booked. The treatment chosen in change 3 stands, for a better reason than the one given: the old
charge was costing rule C 1.1 points a year and rule D 0.9.

## One labelled correction, written down before it is run (2026-12-12)

The independent check found that the company list ends ETP (Energy Transfer Partners) on 2018-03-08, though it traded about
$180 million a day until it became ET on 2018-10-18. Rule E held it across the false end, so the flat treatment charged it a 30%
loss for an ending that never happened. E's "fail" rests on that treatment by 0.1 points, so this can change its verdict.

All 35 endings booked by the six rules were then checked against the raw prices: the other 34 have no prices after their
recorded end. Only ETP's end is moved. Picks, rules, scoring and the bar stay the same, all six rules are scored again, and the first
scoring stays in `docs/stock-rounds1-4-rerun.json`. The corrected one goes to `docs/stock-rounds1-4-corrected.json` and stands.

Left alone: IHS Markit (rule A, 2022) was a takeover whose deal filing came more than a year before its end, so the rule
written beforehand charges it 30%.

**Corrected result.** Only rule E changed; A, B, B capped, C and D came out identical.

| Rule E | First scoring | Corrected |
|---|---|---|
| Minus SPY per year | -7.2% (-14.5% to +0.5%) | **-7.2%** (-14.5% to +0.4%), p 0.97 |
| Every ending -30% | -7.6% (-14.9% to -0.1%) | -7.4% (-14.8% to +0.1%) |
| Beats SPY? | fail | **inconclusive** |

The difference is small and the old verdict hung on it. E still trailed SPY by 7 points a year and nearly all of its range is below zero; it
just can't be called a reliable loser. No rule of rounds 1 to 4 now has a range wholly below zero.

## Independent check (a separate program, its own implementation, 2026-12-12)

From the written rules and an export of the candidates and uncorrected prices, without the code or the results. Minus SPY a year:

| | This run | Check | Every ending -30%: this run | Check |
|---|---|---|---|---|
| A | -3.07% | -3.10% | -3.5% | -3.52% |
| B | +6.87% | +6.93% | +4.8% | +4.90% |
| B capped | +3.57% | +3.65% | +1.5% | +1.61% |
| C | -3.25% | -3.28% | -4.5% | -4.56% |
| D | -5.11% | -5.14% | -6.0% | -6.00% |
| E (corrected) | -7.20% | -7.24% | -7.45% | -7.49% |

Worst drops, endings and verdicts match too. B without GameStop -4.4%. Ten of rule C's scores and ten of rule A's surprises, re-worked from SEC's raw
files, all matched. It worked out the five price corrections itself and found no other false jump.

- **B first came out at +3.76%**, because the brief didn't say that B is scored from its first trade (February 2017; the 12-month ranking has no
  prices before 2016). The check had counted 2016 as cash. This run's own returns with 2016 in cash give +3.79%, and the check rescored from
  February 2017 gives +6.93%. Which start is used moves B by three points a year and changes no verdict.
- **It found ETP's false end**, corrected above.
- IHS Markit's takeover, charged 30% by the written rule, costs A 0.2 points a year.

**Limit.** 97 listings in the rebuilt company list stop while their ticker still has prices, some because the ticker passed to another company, some
wrongly like ETP. None but ETP was held across its end by rules A to F or J. Rounds 9 to 12 could be touched by a few holdings of a small
weight each; they were not rescored.
