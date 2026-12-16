# Stock research, round 5: deep value (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak wants to explore deep value investing (2026-12-11): buy the companies the market prices most cheaply
against what they earn, and hold them while the price catches up. He chose to test it on the current data
first and fix the data only if the results are strong.

## Read this first: the result will be too kind

Deep value buys the companies most likely to go bankrupt, and the company list is missing about 40% of the
companies that died in 2016-2022 (round 1's coverage check: 60% of dead companies matched against 89% of
survivors). Bankruptcies that are missing cannot drag the result down. So **any good result here is an upper
bound**, and nothing can pass until the company list is fixed (SEC filing histories, which need a contact
email) and this rule is rerun unchanged.

## Rule F: cheapest on operating profit

- **When:** after each quarter end (March, June, September, December), trade at the next trading day's open.
- **Who:** companies in the universe that day (round 1's filter: $5 raw close, $10M median dollar volume).
- **Cheapness:** enterprise value / operating profit, both from figures filed before the trading day, as
  round 3 fixed them (newest tag; a figure more than 200 days old counts as missing):
  - operating profit = operating income (`OperatingIncomeLoss`), trailing twelve months; must be above zero;
  - enterprise value = previous raw close x latest shares outstanding + long-term debt - cash (missing debt or
    cash counts as zero; a company with no share count is left out); must be above zero.
- **Buy** the 25 cheapest (lowest enterprise value / operating profit) at 1/25 each; sell names that drop out;
  costs on traded dollars only. Companies with no operating income figure (most banks and insurers) are left
  out.

Everything else as round 1 (`plans/stocks/round1.md`): costs, delistings at -30% (bounds -100% and 0%),
ticker changes followed, T-bill cash, validation years 2016-01-01 to 2022-12-30. Rule F is scored from its first
trade.

## Scoring and bar

Monthly returns minus SPY's; block bootstrap (10,000 draws, seed 20261211, 3-month blocks); 95% range;
one-sided p; annualised x12. Drop limit: worst drop within 5 points of SPY's. **Seven rules have now been
tried on these years**, so rule F's p must be at most **0.025 / 7 = 0.0036**. Verdict words as before; a pass
reads "pass on incomplete data, an upper bound".

Also reported: per-year and after-tax returns, CAPM alpha and beta, a 20% sleeve, and the monthly difference
against **VTV** (Vanguard's large-value index fund), to tell whether the rule beats plain value investing.

## Exploratory (never used for the verdict)

1. **Cheapest on book value:** the 25 with the highest shareholders' equity / market value (equity above zero).
2. **Quality-checked value:** the 50 cheapest on enterprise value / operating profit, then the 25 with the
   best round 3 report score among them.
3. Held a year: rebalanced once a year (after December) instead of every quarter.
4. Costs doubled; delisting loss at -100% (most relevant here) and at 0%; without dead companies.

## What we expect

Value stocks trailed growth stocks for most of 2016-2020 and rebounded in 2022, so a fair rule likely trailed
SPY over these years even before the missing bankruptcies; a strong result would be surprising and would need
the data fix before anyone trusts it.

---

Results go below this line after the run.

## Results (run once, 2026-12-11; 2016-01-04 to 2022-12-30; on the incomplete company list)

Full output: `docs/stock-round5.json`.

| | Rule F: 25 cheapest on EV / operating profit, quarterly |
|---|---|
| Excess over SPY per year | **-2.5%** (95% range -16.8% to +10.6%), p 0.63 |
| Minus VTV (large-value fund) | -2.0% (-16.0% to +11.2%) |
| Worst drop vs SPY's | **57.0% vs 23.9%** (limit not met) |
| CAPM alpha, beta | -11.3%, **1.72** |
| Per year, before / after tax | 4.3% / 2.3% vs SPY 11.1% / 10.9% |
| **Verdict** | **inconclusive** (and fails the drop limit) |

First trade 2016-04-01; 27 quarterly rebalances; 23,230 company-quarters with a positive EV / operating
profit; 55 of 675 picks were companies that later died, and none was held when it delisted, so the delisting
settings (-100% / 0%) change nothing.

Exploratory: cheapest on book value +4.0% (-17.8% to +25.6%), +4.5% over VTV; quality-checked value -1.5%;
held a year -4.2%; costs doubled -3.2%; without dead companies -1.2%.

**Reading.** The cheapest companies were cheap for a reason in these years: highly cyclical and indebted
(beta 1.7), they fell 57% into the 2020 low against SPY's 24%, and over the whole period trailed both SPY and
the plain value fund. Cheapest on book value did better (exploratory) but with a range from -18% to +26%,
which says nothing either way. Because the company list misses dead companies, the true results are likely
no better than these.

**Independent check (a separate program, its own implementation from exported inputs):** -2.61% a year vs SPY, -2.14% vs
VTV, worst drop 56.9% vs 23.9%, beta 1.715, no position ended by a delisting. It found one data fault: at the
DDR to SITC ticker change (2018) the two tickers' adjusted prices are on different bases, a false 94% drop in
a held position; holding the value continuous there gives -2.10% vs SPY and a 55.2% worst drop. The verdict is
unchanged. Following ticker changes by share count is used in every round, so this kind of fault is an open
item for the company-list rebuild.
