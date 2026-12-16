# Stock research, round 8: spin-offs (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak queued it on 2026-12-11. When a company splits off a division, holders of the parent are handed shares they
did not choose and often sell them at once, whatever the price. Published studies found the spun-off companies
then beat the market over their first one to three years.

## Finding spin-offs

A spun-off company registers its shares on SEC **Form 10-12B** before it trades. From SEC's quarterly form
indexes, 2015 Q1 to 2022 Q4, a company counts as a spin-off when all of these hold:

1. it filed a 10-12B (first filing used; amendments count only if the original is missing);
2. it filed no 10-K or 10-Q before that date (leaves out old companies moving to a new exchange);
3. the filing's text mentions an "information statement" and a "spin-off", "spinoff", "separation" or
   "distribution" (leaves out companies registering for other reasons, such as leaving bankruptcy);
4. it is on the rebuilt company list (`universe2.json`) with a listing that starts after the first 10-12B and
   within 540 days of it.

**Audit, written from memory before building** (ticker, first month of trading): FTV 2016-07, ADNT 2016-10,
ASIX 2016-10, VSM 2016-11, AA 2016-11, CNDT 2017-01, HGV 2017-01, VREX 2017-01, BHF 2017-08, NVT 2018-05,
WH 2018-06, GTX 2018-10, REZI 2018-10, FTDR 2018-10, ETRN 2018-11, DOW 2019-04, KTB 2019-05, CTVA 2019-06,
CARR 2020-04, OTIS 2020-04, VNT 2020-10, CNXC 2020-12, OGN 2021-06, VSCO 2021-08, KD 2021-11, CEG 2022-02,
EMBC 2022-04, ESAB 2022-04. The list must find at least **24 of these 28**, or the run stops and is reported.

## Rule L: hold new spin-offs for their first year

- **When:** each month end, trade at the next trading day's open.
- **Who:** every spin-off whose listing began at most 312 trading days earlier and that passes round 1's filter
  ($5 raw close, $10M median daily dollar volume over 60 trading days). The filter needs 60 trading days of
  prices, so each is bought about three months after it starts trading and held for about a year.
- **Weights:** equal, at most 10% each; anything left over sits in T-bills. Costs, delistings (-30%) and ticker
  changes as round 1.
- **Period:** 2016 to 2022-12-30, scored from the first trade, monthly against SPY (block bootstrap, 3-month
  blocks, 10,000 draws, seed 20261211).

A listing's start is cut to shortly before the company's first 10-K or 10-Q (the company list works that way),
so some buys come a few weeks later than "three months after trading starts".

## Bar

Ten rules have now been tried: **p at most 0.025 / 10 = 0.0025**, the 95% range above zero, and a worst drop
within 5 points of SPY's. Verdict words as before.

## Exploratory (never used for the verdict)

Held two years instead of one; costs doubled; delisting at -100%; without dead companies; against MDY (a
mid-size company fund), since most spin-offs are mid-size; without the single best stock.

## What we expect

A few dozen names over seven years is a small sample, so the range will be wide and the result most likely
inconclusive even if the effect is real. Later studies also find it weaker since about 2010.

## Change made before the run (no returns had been calculated)

The list came out at 114 companies and passed its audit (24 of 28; GTX, ETRN and DOW are missing, and VSCO is
there under its later ticker). Reading it showed that 25 start on 2016-01-04, the first day of the price data:
they began trading in 2015 (PayPal, for example), so their first year cannot be timed. **They are left out**,
which leaves 89. The text test also lets in a few companies that were not spin-offs (some small banks, and firms
leaving bankruptcy or moving exchange); the rule stays as written rather than being hand-picked.

---

Results go below this line after the run.

## Results (run once, 2026-12-11, on the rebuilt company list)

Full output: `docs/stock-round8.json`. 89 spin-offs found, 50 passed the trading filter and were bought, usually
6 at a time, for a median of 12 months.

| | L: new spin-offs, first year |
|---|---|
| Months | 2016-06 to 2022-12 (79) |
| Excess over SPY a year | +0.4% (-7.0% to +7.8%) |
| p (bar 0.0025) | 0.45 |
| Worst drop (SPY) | 19.7% (23.9%) |
| Beta | 0.84 |
| Per year (SPY) | 10.9% (10.8%) |
| After tax (SPY) | 8.3% (10.5%) |
| **Verdict** | **inconclusive** |

L matched SPY with a slightly smaller worst fall. With only about 6 names at 10% each, some 40% of the money sat
in T-bills, which explains part of the calmer ride. After tax it trails SPY by about 2 points a year, because
positions turn over every year.

**One stock again.** Without Cerence (spun out of Nuance in 2019) L trails SPY by 2.7% a year. Exploratory:
holding for two years -2.6% with a 50.9% worst drop; costs doubled +0.0%; delistings at -100% -0.7%; against
mid-size companies (MDY) +2.0% (-7.2% to +10.9%).

**Independent check (a separate program, its own implementation):** +0.28% a year, the same 50 names, worst drop 19.66%, beta
0.843, -2.78% without Cerence; no false price jump at a ticker change; 15 of 15 sampled filing dates correct.
The small gap is how the 60-day trading history carries over a ticker change. Its per-year figures are higher
for both sides (11.59% and 11.56%) for the part-year reason noted in round 7. It named five companies that were
not spin-offs (AVYA, CATC, DRTT, EPSN, XPEL); they stayed in, as decided before the run.
