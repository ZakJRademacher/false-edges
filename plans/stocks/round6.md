# Stock research, round 6: things to hold beside an index (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends an investment.

## Why

Zak's fallback goal is "something that complements a long-term index holding approach". These three rules do
not try to beat SPY's return. They try to give a similar return per unit of risk with **shallower falls**, and
they are judged on that, not on beating SPY. Zak queued them on 2026-12-11.

## The rules

**G. Trend-following on SPY.** On each month's last trading day, if SPY's total-return close (dividends
reinvested) is above the average of its last 10 month-end total-return closes (this one included), hold SPY for
the next month; otherwise hold T-bills (13-week rate, ^IRX). Switches happen at that day's close; 5 bps cost
per switch. Period: from the first month with 10 month-ends (end of 1999-10) to 2022-12-30.

**H. Calm basket.** After each quarter end, among companies in the universe (round 1's filter), take the 500
largest by market value (previous raw close x latest share count, figures as round 3 fixed them), and hold the
100 whose daily returns over the previous 252 trading days swung least (lowest standard deviation; at least
200 days of returns), at 1% each, traded at the next open with round 1's costs. Delistings and ticker changes
as round 1. Period: 2016-2022 (individual stocks exist only from Alpaca's start), scored from the first trade.
Subject to round 1's coverage caveat.

**I. Stocks, bonds and gold.** 60% SPY, 30% IEF (7-10 year Treasuries), 10% GLD, total return, rebalanced to
those weights at each quarter's last close, 5 bps on traded value. Period: from the first quarter end after GLD
starts (2004-12-31) to 2022-12-30.

Prices for G and I: Yahoo daily closes and dividends (`scripts/daily_history.py`), nothing after 2022-12-30.

## How each is judged (against SPY over the same months)

Monthly returns. **Sharpe** = mean monthly return over the T-bill / its standard deviation x sqrt(12).
**Worst drop** = the deepest fall from a month-end peak.

- **Does its job:** worst drop at most **two-thirds of SPY's**, and Sharpe at least SPY's.
- **Doesn't:** worst drop more than two-thirds of SPY's, or the 95% range of (its Sharpe - SPY's) entirely
  below zero.
- **Unclear:** anything else.

The Sharpe difference's range: circular block bootstrap of the paired months, 12-month blocks, 10,000 draws,
seed 20261211. Also reported: return per year (compounded), the worst drop of a 50/50 mix with SPY, and how
often G and I trade. These rules aim at a different target from rounds 1-5, so they are judged as their own
group and do not use the p-value bar.

## Exploratory (never used for the verdict)

1. G with a 12-month average instead of 10.
2. G on 2016-2022 only (the stock rounds' years).
3. H with the 50 calmest instead of 100.
4. I rebalanced once a year instead of quarterly.

## What we expect

Trend rules usually cut the worst drop sharply (2000-02, 2008) but lag in choppy years, so G should do its job
on drops with Sharpe close to SPY's. Calm baskets have historically matched the market's return with about
three-quarters of its swings. The 60/30/10 mix should roughly halve the worst drop at a lower return. Taxes
are not modelled: G's switches would realise gains in a taxable account.

---

Results go below this line after the run.

## Results (run once, 2026-12-11)

Full output: `docs/stock-round6.json`.

| | G: trend on SPY | H: calm basket | I: 60/30/10 |
|---|---|---|---|
| Months | 1999-11 to 2022-12 (278) | 2017-02 to 2022-12 (71) | 2005-01 to 2022-12 (216) |
| Worst drop (SPY, same months) | **20.1%** (50.8%) | 24.1% (23.9%) | **28.6%** (50.8%) |
| Sharpe (SPY) | 0.62 (0.38) | 0.66 (0.63) | 0.70 (0.55) |
| Sharpe gap, 95% range | +0.24 (-0.15 to +0.64) | +0.03 (-0.49 to +0.58) | +0.15 (-0.03 to +0.34) |
| Per year (SPY) | 7.6% (6.5%) | 10.3% (11.1%) | 7.5% (8.7%) |
| Trades | 31 switches | 27 rebalances | 72 rebalances |
| **Verdict** | **does its job** | **doesn't** | **does its job** |

**G** cut the worst fall from 51% to 20% (it was in T-bills for most of 2001-02 and 2008) with a slightly
higher return over 1999-2022. The cost shows on 2016-2022 alone (exploratory): 6.6% a year against SPY's
11.4%, Sharpe 0.50 against 0.68, because quick falls (2018, 2020) switched it out near the bottom and back in
higher. With a 12-month average (exploratory) the result is about the same (worst drop 16.7%, 7.7% a year).
Switches realise gains, so in a taxable account G would do worse than shown; in a tax-free account this does
not apply.

**I** cut the worst fall to 28.6% for about 1.2 points a year less return; rebalanced yearly instead
(exploratory) it was nearly identical.

**H** fell as far as SPY (24.1% against 23.9%), so it fails the drop test. Its first trade is the end of 2016:
it needs 252 trading days of prices to measure swings and the price data starts in January 2016.

Neither Sharpe gap's range clears zero, so "does its job" here means the drop test was met with a Sharpe at
least SPY's; it does not show the higher Sharpe is reliable.

**Independent check (a separate program, its own implementation from the raw price files):** G 7.60% a year, worst drop
20.11%, Sharpe 0.619, 32 switches (it also counts the switch signalled at the last close, 2022-12-30); I 7.53%,
28.63%, 0.696, 72 rebalances. Matches.
