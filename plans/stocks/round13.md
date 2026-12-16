# Stock research, round 13: factors, and trend-following across asset classes (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a fund.

## Why

Zak queued both on 2026-12-11 and chose on the same day to take them before round 11. Cheap stocks, recent
winners and profitable companies have each beaten the market over many decades in published studies, and trend
rules across several asset classes have cut the worst falls. These have far longer free histories than the
stock-picking rules tested so far.

## Data

- **Factors:** Ken French's data library, monthly returns of US stock portfolios, all listed companies including
  those that later died. Only months to 2022-12 are read or saved, so the sealed years stay sealed.
- **Asset classes:** Yahoo daily closes with dividends reinvested: SPY (US shares), EFA (foreign developed
  shares), IEF (7-10 year Treasuries), VNQ (US property), DBC (commodities).

## Rule O: an equal mix of three factors, large companies only

One third each, reset monthly, in the library's value-weighted **big-company** portfolios:

- **value:** the 30% highest book-to-market (BIG HiBM);
- **momentum:** the 30% with the best returns over the year to a month ago (BIG HiPRIOR);
- **quality:** the 30% most profitable (BIG HiOP).

**0.40% a year** is taken off for trading and fund fees (momentum trades a lot, the other two once a year).
**Period:** 1994-01 to 2022-12 (348 months), after the papers that made value (1992) and momentum (1993) famous.
Quality became famous only in 2013, so its earlier years flatter the mix a little. Compared with the library's
whole US market, which moves almost exactly like SPY; cash earns its one-month T-bill rate.

Judged on two questions:

1. **Does it beat the market?** Thirteenth rule tried: p at most 0.025 / 13 = 0.0019, the 95% range above zero,
   and a worst drop within 5 points of the market's (monthly, 3-month blocks, 10,000 draws, seed 20261211).
2. **Does it complement the market?** Round 6's test: worst drop at most two thirds of the market's and a Sharpe
   ratio at least the market's.

## Rule P: trend-following on five asset classes

Faber's published rule (2007), unchanged: 20% each in SPY, EFA, IEF, VNQ and DBC; at each month end a fund is held
for the next month if its total-return level is above the average of its last 10 month ends, otherwise its 20%
earns T-bills. 0.05% per switch. Reset to 20% monthly. **Period:** from the first month all five have 10 month ends
(about 2006-12) to 2022-12, almost all of it after publication. Judged only on question 2, against SPY, like round
6's rules.

## Exploratory (never used for the verdicts)

- **O:** each factor alone; small companies instead of big; 1963-07 to 2022 (the longest all three allow); 2013-07
  to 2022 (after the quality paper); costs doubled; the mix held only while the market is above its 10-month
  average; and **real funds**, an equal mix of MTUM, QUAL and VLUE against SPY from their start in 2013.
- **P:** the same five funds simply held; a 12-month average; half P and half SPY.

## What we expect

O is likely a little ahead of the market with similar falls, short of the strict p bar, and weaker after 2007. P
should cut the worst fall by more than half, with a return well below SPY's, since 2009-2021 was one long rise in
US shares.

---

Results go below this line after the run.

## Results (run once, 2026-12-11)

Full output: `docs/stock-round13.json`.

| | O: value, momentum, quality mix | P: trend on five asset classes |
|---|---|---|
| Months | 1994-01 to 2022-12 (348) | 2006-12 to 2022-12 (193) |
| Excess a year | +0.9% (-0.4% to +2.2%), p 0.09 | not judged |
| Per year (benchmark) | 10.6% (9.6%) | 4.7% (8.6%) |
| Worst drop (benchmark) | 50.1% (50.3%) | **11.3%** (50.8%) |
| Sharpe (benchmark) | 0.59 (0.53) | 0.58 (0.54); gap +0.04 (-0.40 to +0.44) |
| **Does it beat the market?** | **inconclusive** | - |
| **Does it complement the market?** | **doesn't** | **does its job** |

**O** was about a point a year ahead over 29 years, with a much narrower range than any stock rule so far, but it
misses the bar and falls exactly as far as the market. From 1963 the lead is 1.6% (+0.8% to +2.4%, exploratory),
but those are the years the factors were discovered in. Since 2013-07 it is 0.5%, and **real funds** doing the
same job (MTUM, QUAL, VLUE) trailed SPY by 0.5% a year (10.6% against 11.1% from 2013-08).

**P** cut the worst fall from 51% to 11%, at a cost of nearly 4 points a year. The trend rule did that, not the
spread of assets: the same five funds simply held fell 43.5% and also made 4.6% a year. Half P and half SPY
(exploratory) made 6.8% a year with a worst fall of 30.6%.

**Worth a proper test (exploratory, so not a finding):** O held only while the market was above its 10-month average
made 11.0% a year with a worst fall of 18.7% and a Sharpe of 0.80 against 0.53. The independent check ran the
market itself with the same filter: 9.9% a year, 17.9%, Sharpe 0.72. So most of the benefit is the trend filter,
and the factors add about a point a year. Both ideas were picked after seeing related results on these years, so
they need years or countries not used yet.

**Limits:** library portfolios hold hundreds of shares, which no small investor copies exactly; over the same
months they made 0.8 points a year more than the real funds. The trend rules trade at the same month-end close
that gives the signal. Taxes are not counted; each switch out of a fund realises gains in a taxable account.

**Independent check (a separate program, its own implementation from the raw files):** O 10.64% a year, worst drop 50.12%,
Sharpe 0.594, excess +0.89% (-0.39% to +2.21%), p 0.083; P 4.70%, 11.26%, 0.584; the filtered mix 10.98%, 18.67%,
0.803; the real funds 10.62% against 11.15%. All match.
