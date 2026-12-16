# Stock research, round 12: cheap, healthy small companies (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak queued it on 2026-12-11. Rounds 3 and 5 tested financial reports and cheapness on companies trading at least $10M a
day, and neither beat SPY. Published studies found those signals strongest in small companies, which few analysts follow
and large funds can't buy. A small account can. Only the mechanical part is tested here: no judgement about management,
products or fraud.

## Rule U: the healthiest of the cheapest small companies

- **Who:** companies on the rebuilt list (`universe2.json`) with a market value of **$50M to $2B** on the trading day (previous
  raw close x latest share count), a raw close above $5 and a median of at least **$250,000** traded a day over the last 60 days.
- **Share count check:** left out when the cover-page share count is less than half or more than twice the latest diluted
  average count. A wrong count makes a company look falsely cheap.
- **Cheap:** the 100 lowest on enterprise value / operating profit (round 5's measure, unchanged: a company with a loss, a
  negative enterprise value or no operating profit figure is left out, so most banks are out).
- **Healthy:** of those, the **50** with the best round 3 report score (ten yes/no checks, at least seven available); ties go
  to the cheaper company, then the lower CIK.
- **When:** picks are made after every quarter end and bought at the next day's open. The money is in four equal parts. All
  four buy the first picks; after that one part is renewed each quarter in turn, so **each holding is kept a year** and the
  result doesn't hang on one lucky month. Equal weights within a part. Parts are never evened up.

Figures are only those filed before the trading day, and stale ones (over 200 days) count as missing.

## Costs, measured rather than assumed

Half the gap between bid and ask, from Alpaca's historical quotes: 120 random company-days per row (companies worth $50M to
$2B, quarter-start days 2016-2022), first quotes after each time of day, New York time. The mean is used because a few very
wide gaps are part of the real cost.

| Median traded a day | 9:45 | 10:30 | 15:30 | **Charged each way** |
|---|---|---|---|---|
| $250,000 to $500,000 | 1.49% | 0.89% | 0.57% | **0.90%** |
| $500,000 to $1M | 1.12% | 0.59% | 0.44% | **0.60%** |
| $1M to $2.5M | 0.64% | 0.35% | 0.19% | **0.35%** |
| $2.5M to $5M | 0.43% | 0.24% | 0.13% | **0.30%** |
| $5M to $10M | 0.37% | 0.16% | 0.09% | **0.30%** |
| $10M to $25M | 0.22% | 0.12% | 0.11% | 0.30% (round 1's) |
| $25M to $100M | 0.17% | 0.11% | 0.06% | 0.15% (round 1's) |

The charge follows the 10:30 figure for the thinnest stocks and never drops below round 1's cost for busier ones. Buying in the
first minutes would cost more; the doubled-cost version covers that. Prices are still each day's open.

## When a company stops trading

- **Taken over** (a merger proxy or consent statement, PREM14A, DEFM14A, PREM14C or DEFM14C, or a takeover offer, SC TO-T, in the
  year before its last day; this labels 31 of 31 companies from the memory list correctly): paid at the
  last close. The usual 30% loss would be wrong for a deal that paid out.
- **Anything else:** last close less 30%, as before. The proceeds sit in T-bills until that part's next renewal.
- **Ticker change:** the position moves to the new ticker at the same value. Earlier rounds carried the share count across,
  which made a false 94% loss in round 5.

## Bar

U is the **seventeenth** rule tried: **p at most 0.025 / 17 = 0.0015**, the 95% range above zero, and a worst drop within 5
points of SPY's. Monthly from the first trade, 3-month blocks, 10,000 draws, seed 20261211. Round 6's complement test is
also run. Verdict words as before.

Also reported with a range, without a verdict: U against **IWM** (a small-company index fund) and **IWC** (a micro-cap one). If
U beats neither, the picking added nothing over owning small companies cheaply.

## Exploratory (never used for the verdicts)

1. Micro-caps only ($50M to $300M): the 50 cheapest, best 25. Small only ($300M to $2B): 100, best 50.
2. The 50 cheapest without the health check; the 50 least healthy of the 100 cheapest.
3. Costs doubled; no costs; every ending at -30%, at -100% and at 0%; without dead companies.
4. Price floor of $1 instead of $5.
5. Without the single best company.
6. **The long view:** Ken French's US portfolios of small, cheap, profitable companies since 1963, before costs, against the
   whole market, for 1963-1992, 1993-2015 and 2016-2022. Seven years can't settle a question sixty can inform.

## How complete the list is

`plans/stocks/round12-audit.md` was written from memory and committed before checking. The list has 28 of those 40 dead companies
on the dates remembered; three more (BONT, SN, SGYP) are there, with a listing that ends three to six months earlier or later.
Nine are missing (SMRT, CVO, CMLS, LGCY, ACET, FRSH, TNGO, MJCO, PNK). By typical public float:

| Public float | Still filing: on the list | Stopped filing by mid-2022: on the list |
|---|---|---|
| $50M to $300M | 83% of 1,436 | 77% of 615 |
| $300M to $2B | 91% of 1,588 | 80% of 604 |

The gap is smaller than for large companies, but missing bankruptcies still flatter the result a little.

## Checked before the run, without looking at returns

About 355 companies a quarter have every figure the rule needs (about 300 small, 55 micro-cap), so the 100 cheapest are the
cheapest 28% or so. The cheapest names were read for errors: they are ordinary cheap companies (La-Z-Boy, Hibbett, Ennis).

## What we expect

Small companies trailed SPY badly over these seven years, so beating SPY is unlikely whatever the picking adds. The more
useful question is whether U beats IWM after real trading costs.

---

Results go below this line after the run.


## Results (run once 2026-12-12; one labelled correction the same day; 2016-04-01 to 2022-12-30)

Full output: `docs/stock-round12.json` (first run) and `docs/stock-round12-corrected.json` (the correction, which stands).

| Rule U, held a year, in four parts | First run | Corrected |
|---|---|---|
| Minus SPY per year | -1.0% (-13.0% to +11.5%), p 0.567 | **-1.0%** (-13.0% to +11.5%), p 0.566 |
| Minus IWM / IWC (small / micro-cap funds) | +1.0% / +0.7% | +1.0% (-5.7% to +7.8%) / +0.7% (-5.7% to +7.4%) |
| Per year, before / after tax | 8.1% / 5.3% | 8.1% / 5.3% vs SPY 11.5% / 10.9% |
| Worst drop | 47.4% | **47.4%** vs SPY 23.9% (limit not met) |
| Sharpe, beta | 0.39, 1.36 | 0.39 vs SPY 0.69 (gap -0.30, -0.85 to +0.15), 1.36 |
| **Beats SPY?** | inconclusive | **inconclusive** (bar p 0.0015) |
| **Complements SPY?** | doesn't | **doesn't** |

1,350 picks (216 micro-cap) of 403 companies, 1,500 holdings, mean half-spread 0.35%; 58 holdings' listings ended, 55 in
takeovers. IWM made 8.4% a year and IWC 8.3%.

| Exploratory (corrected) | vs SPY | vs IWM | Per year | Worst drop |
|---|---|---|---|---|
| Micro-caps only | -3.3% | -1.3% | 6.4% | 49.2% |
| Small only | -0.8% | +1.2% | 8.4% | 45.4% |
| 50 cheapest, no health check | +1.8% | +3.7% (-4.8% to +12.5%) | 10.7% | 49.3% |
| 50 least healthy of the 100 | +3.2% | +5.2% (-2.5% to +12.9%) | 12.9% | 44.1% |
| Costs doubled / none | -1.5% / -0.4% | +0.4% / +1.5% | 7.5% / 8.7% | 48.0% / 46.8% |
| Every ending -30% / -100% / 0% | -2.6% / -6.7% / -1.0% | -0.7% / -4.7% / +1.0% | 6.2% / 1.8% / 8.1% | 50.5% / 57.7% / 47.4% |
| Without dead companies | -0.8% | +1.1% | 8.1% | 48.9% |
| $1 price floor | -0.8% | +1.1% | 8.0% | 49.6% |
| Without the best company (Sleep Number) | -1.2% | +0.7% | 7.9% | 47.3% |

**The long view** (French's small, cheap, profitable portfolio against the market, before costs): 22.9% vs 10.8% a year in
1963-1992, 17.6% vs 9.2% in 1993-2015, 1.7% vs 11.4% in 2016-2022. That portfolio is thin: at times one company before 1993.
Looked at afterwards, the broader small and cheap portfolio: +6.9% a year over the market (+3.1% to +11.0%), then +3.9%
(-0.7% to +8.7%), then +1.2% (-9.8% to +13.0%).

**What was corrected.** Found by me after the run or by the independent check: share counts dated before a split (BMI, VSEC, SLGN, UFPI, NSP, GSB,
MRTN, POWI, SGI); companies priced as another company (Fidelity & Guaranty Life as HRG, Wisconsin Public Service as WPS, Cenveo as CEN,
Broadview as BVN, and others in `stock_round5_rerun.NOT_THE_COMPANY`); EBS's false 52% drop on 2016-08-01; LSC Communications' ending,
labelled a takeover though its merger had been called off. The rule and every setting are unchanged.

**Independent check (a separate program, its own implementation from exported inputs, first-run data):** -1.10% a year vs SPY (-12.5% to +11.2%),
+0.80% vs IWM, worst drop 47.1%, Sharpe 0.39, beta 1.35; same counts and verdicts. Healthy minus least healthy: -4.05% a year (-8.66% to
+0.58%), so the difference could be luck. Re-scored 20 picks from the raw SEC files: every market value and cheapness matched, 19 of 20
scores did. The other, UVV (2019-09-30), is a reading difference: the check worked out gross profit as revenue minus cost
where mine had no usable figure (7 of 9 items met, not 7 of 8). It notes that the four parts start with shorter holdings,
and that spreads sampled at 10:30 may understate costs at the open.

**Reading.** Small, cheap, healthy companies did about what a small-company index fund did, with twice SPY's drop. Costs were not
the reason: without them it still trailed SPY. The health check did not help here. Picking the least healthy did better, but
that was looked at afterwards among a dozen versions and its range includes zero, so it is not a lead to act on.
