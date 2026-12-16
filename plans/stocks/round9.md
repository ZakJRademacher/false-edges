# Stock research, round 9: insider buying (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak queued it on 2026-12-11. Officers and directors sell for many reasons but mostly buy for one. Published
studies found stocks bought by several insiders at once beat the market over the next 6 to 12 months, most
clearly in smaller companies.

## Data

SEC's quarterly Insider Transactions Data Sets (Forms 3, 4 and 5), 2015 Q3 to 2022 Q4, matched to the rebuilt
company list (`universe2.json`) by SEC company number, so no ticker guessing. Names and addresses are not kept.

A **purchase** counts when: the form is an original Form 4 (no amendments); the transaction is an open-market
purchase (code P, shares acquired) of common stock (titles naming preferred, notes, bonds, warrants or units
are left out); the filer is an officer or director (a holder of over 10% alone does not count); it is worth at
least $10,000; and it was filed no more than 10 days after it was made. Several people on one form count as one.

## Rule M: cluster buying

- **Signal:** on a filing day, at least **3 different** officers or directors have purchases filed in the 30
  calendar days ending that day.
- **When:** each month end, trade at the next trading day's open. Only filings dated before that day count.
- **Who:** every company with a signal in the previous 126 trading days (about six months) that passes round
  1's filter ($5 raw close, $10M median daily dollar volume).
- **Weights:** equal, at most 5% each; anything left over sits in T-bills. Costs, delistings (-30%) and ticker
  changes as round 1.
- **Period:** 2016-01 to 2022-12-30, monthly against SPY (block bootstrap, 3-month blocks, 10,000 draws, seed
  20261211).

## Bar

Eleven rules have now been tried: **p at most 0.025 / 11 = 0.0023**, the 95% range above zero, and a worst drop
within 5 points of SPY's. Verdict words as before.

## Exploratory (never used for the verdict)

At least 2 buyers; at least 5 buyers; held 12 months; clusters of 3 or more **sellers** (code S, the other
side); costs doubled; delisting at -100%; without dead companies; against MDY (mid-size companies); without the
single best stock.

## What we expect

The $10M daily-volume floor removes the small companies where the effect is strongest, and insiders buy most
after falls, so the basket should look like beaten-down stocks: more swing than SPY, a deep fall in early 2020
and a strong rebound. Most likely inconclusive.

---

Results go below this line after the run.

## Results (run once, 2026-12-11, on the rebuilt company list)

Full output: `docs/stock-round9.json`. 65,319 insider purchase filings, 56,453 of them for companies on the list.
700 companies were bought, usually about 60 at a time (32 to 182).

| | M: at least 3 insiders buying |
|---|---|
| Months | 2016-04 to 2022-12 (81) |
| Excess over SPY a year | -2.2% (-14.2% to +9.2%) |
| p (bar 0.0023) | 0.64 |
| Worst drop (SPY) | 45.2% (23.9%) |
| Beta; CAPM alpha a year | 1.41; -7.3% |
| Per year (SPY) | 6.3% (11.1%) |
| After tax (SPY) | 3.7% (10.9%) |
| **Verdict** | **inconclusive** |

M behaved as expected for a basket of beaten-down stocks: far more swing than SPY, its worst month in March 2020
and its best in January 2021. Nothing exploratory beat SPY: 2 buyers -2.5%, 5 buyers -4.7%, held a year -2.1%,
costs doubled -3.3%, without its best stock (Filana Therapeutics) -3.2%, against mid-size companies -0.9%.
Companies with 3 or more insiders selling also trailed, by 4.2% (-10.3% to +1.9%), so buying beat selling by
about 2 points, but both lost to SPY. The test leaves out the smallest companies, where published studies found the
effect strongest, so it says nothing about those.

**Independent check (a separate program, its own implementation):** -2.35% a year, the same 700 companies, worst drop 45.18%,
beta 1.414, -3.33% without Filana; no false price jump at a ticker change (largest +3.65%). Applying the plan's
purchase definition to SEC's raw 2019 Q2 file matched all 883 filings; two of them reach $10,000 only when the
trades on one form are added up, which is how the script reads the plan.
