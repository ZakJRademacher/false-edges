# Stock research, round 7: share buybacks and sector rotation (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak queued both on 2026-12-11. Companies shrinking their share count have tended to beat those issuing shares
(one of the sturdier published findings); sector rotation by momentum trades a handful of funds, so no single
stock can make or break it.

## Rule J: share shrinkers

- **When:** after each quarter end (March, June, September, December), trade at the next trading day's open.
- **Who:** companies in the universe that day (round 1's filter).
- **Share change:** diluted weighted-average shares (`WeightedAverageNumberOfDilutedSharesOutstanding`) for the
  latest period in the latest 10-Q or 10-K filed before the trading day, divided by the same period a year
  earlier **as reported in that same filing** (so stock splits are already restated), minus 1. A quarter is
  used when the filing has one for its latest period end, else the year. Left out: no such pair; the latest
  period ending more than 200 days before the trading day; a change below -40% or above +100% (almost always a
  restructuring or a data error, not a buyback or issuance).
- **Buy** the 25 with the most negative change (ties lowest CIK), at 1/25 each; sell names that drop out;
  costs on traded dollars only.
- **Company list:** the rebuilt list (`universe2.json`) if it passes its gate (`plans/stocks/dead-companies.md`);
  otherwise the current list, with the result marked as on incomplete data (a pass would then need a rerun).

Scored monthly against SPY like rule F (`plans/stocks/round5.md`).

## Rule K: sector momentum

- **Funds:** the Select Sector SPDR funds XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY (all from Dec 1998), plus
  XLRE and XLC once each has 13 month-ends of history.
- **Each month end:** momentum = total return (dividends reinvested) from 12 month-ends ago to 1 month-end ago
  (the latest month is skipped, the usual definition). Hold the 3 highest at 1/3 each for the next month,
  traded at that close; 5 bps on traded value.
- **Period:** first signal at the end of January 2000, returns February 2000 to December 2022. Yahoo daily
  closes and dividends, as round 6.
- **Scored** on monthly returns minus SPY's total return: block bootstrap (3-month blocks, 10,000 draws, seed
  20261211), annualised x12.

## Bar

Rules tried on these years before this round: seven (A, B, B capped, C, D, E, F); J and K make nine. Each must
reach **p at most 0.025 / 9 = 0.0028**, its 95% range above zero, and a worst drop within 5 points of SPY's.
Verdict words as before.

## Exploratory (never used for the verdicts)

- J: the 50 biggest shrinkers; the 25 biggest *issuers* (the other side); costs doubled; without dead companies.
- K: 6-month momentum; the top 5 funds; 2016-2022 only.

## What we expect

The buyback effect was strongest before 2010 and in small stocks; with a $10M daily-volume floor it is likely
smaller here. Sector momentum is known to be weak and to give long flat stretches; it most likely reads
inconclusive.

---

Results go below this line after the run.

## Results (run once, 2026-12-11, on the rebuilt company list)

Full output: `docs/stock-round7.json`.

| | J: 25 biggest share shrinkers | K: top 3 sector funds |
|---|---|---|
| Months | 2016-04 to 2022-12 (81) | 2000-02 to 2022-12 (275) |
| Excess over SPY a year | +3.8% (-14.3% to +29.8%) | +1.4% (-1.7% to +4.5%) |
| p (bar 0.0028) | 0.41 | 0.19 |
| Worst drop (SPY) | 43.7% (23.9%) | 41.3% (50.8%) |
| Per year (SPY) | 9.2% (11.1%) | 8.0% (6.4%) |
| After tax (SPY) | 6.1% (10.9%) | not scored |
| **Verdict** | **inconclusive** | **inconclusive** |

**J's average is one stock.** GameStop had cut its share count by 21%, so J held it in January 2021, when it
rose about 17-fold; that month beat SPY by 72 points. With GameStop never held, J trails SPY by 3.5% a year;
without that one month, by 7.0%. J also compounded slower than SPY, after a far deeper fall. The 25 biggest
share issuers trailed by 12.4% (exploratory; range -25.8% to +0.8%).

**K** was a little ahead over 23 years with a smaller worst fall, but the range includes zero, and on 2016-2022
alone (exploratory) it matched SPY (+0.0%, -5.4% to +6.0%).

**Independent check (a separate program, its own implementation):** J +3.66% a year, worst drop 43.61%, beta 1.320, two
delistings (BWLD, SONC), no false price jump at a ticker change, and -3.65% without GameStop; K +1.39%, 41.32%,
7.97% a year. 20 of 20 share changes re-derived from raw SEC filings matched. Its J and SPY per-year figures are
higher (9.60% and 11.64%) because it counts 2016 as nine months; this script counts the part year as a whole
one. Both sides shift alike and no verdict uses them.
