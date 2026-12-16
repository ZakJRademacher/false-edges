# Stock research, round 10: merger arbitrage (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak queued it on 2026-12-11, asking for small deals to be looked at too. When a company agrees to be bought for
cash, its shares trade a little below the price until the deal closes. Buying then earns the gap if it closes
and loses much more if it collapses. Published studies found a few points a year above T-bills, with small falls
in most markets and larger ones in crashes.

## Finding deals

From SEC's quarterly form indexes, 2016 Q1 to 2022 Q4: preliminary and final merger proxies (**PREM14A,
DEFM14A**) by companies on the rebuilt list (`universe2.json`). Tender offers are left for round 11.

- The **cash price** is read from the first 400,000 characters of the filing: the first sentence giving holders
  "the right to receive" a dollar amount per share in cash. Deals paid partly or wholly in shares, with a choice
  of payment, or with contingent value rights are left out, since they need a short position or a guess.
- Proxies by one company within 365 days of its first are one deal; the first with a cash price is used.

**Audit, written from memory before building** (ticker, price, year of the first proxy): LNKD 196.00 2016, VAL
113.00 2016, MON 128.00 2016, GNW 5.43 2016, WFM 42.00 2017, PNRA 315.00 2017, SPLS 10.25 2017, AKRX 34.00 2017,
CA 44.50 2018, DNB 145.00 2018, KND 9.00 2018, RHT 190.00 2018, ATHN 135.00 2018, ULTI 331.50 2019, ZAYO 35.00
2019, CY 23.85 2019, MLNX 125.00 2019, TRCO 46.50 2019, MDSO 92.25 2019, WAGE 51.35 2019, TIF 135.00 2019, LOGM
86.05 2020, VAR 177.50 2020, NUAN 56.00 2021, PFPT 176.00 2021, RP 88.75 2021, KRA 46.50 2021, MGLN 95.00 2021,
SAFM 203.00 2021, TWTR 54.20 2022, ATVI 95.00 2022, CTXS 104.00 2022, ZEN 77.50 2022, TGNA 24.00 2022, SAVE 33.50
2022, MGI 11.00 2022. (The year may be one out.)

The run stops unless it finds at least **28 of these 36** at the right price, and at least **3 of the 4 that
collapsed** (GNW, AKRX, TGNA, SAVE): missing collapses would flatter the rule.

## Rule N: buy the target, wait for the cash

- **Buy** at the first trading day's open after the filing, when the last close before it is 1% to 20% below the
  cash price (a wider gap is more likely a misread price).
- **Who:** raw close above $5 and 60-day median dollar volume above **$1 million** (not the usual $10 million, so
  small deals are in; the smallest pay the highest trading cost).
- **Sell:** when the listing ends, at the last close. A completed cash deal pays out, so the usual 30% delisting
  loss does not apply. Otherwise after 252 trading days, whether the deal is pending or has collapsed.
- **Size:** 20 slots of 5%; when several come on one day the most traded goes first, and with every slot full a
  deal is skipped. Idle money sits in T-bills.
- **Period:** first trade (about 2016-04, after 60 days of prices) to 2022-12-30.

## Bars (two separate questions)

1. **Does it beat SPY?** Twelfth rule tried: p at most 0.025 / 12 = 0.0021, the 95% range above zero, and a worst
   drop within 5 points of SPY's. Monthly, block bootstrap as before.
2. **Does it complement SPY?** Round 6's test: worst drop at most two thirds of SPY's and a Sharpe ratio at least
   SPY's.

## Exploratory (never used for the verdicts)

Small deals only (median dollar volume up to $10 million) and larger deals only; sold at the next open once the
close is more than 20% below the cash price; costs doubled; gap of 1% to 5% only and 5% to 20% only; delisting at
-30%; and the share of deals whose listing ended within the hold.

## What we expect

It should fail the first question: earning T-bills plus a few points cannot beat SPY over strong years. It has a
fair chance on the second, though spring 2020 hit these trades hard.

---

Results go below this line after the run.

## Results (run once, 2026-12-11, on the rebuilt company list)

Full output: `docs/stock-round10.json`. The audit found 36 of 36 known deals, all 4 collapses among them. 505 cash
deals found; 178 met the buying conditions (median gap 2.0%) and 174 were bought.

| | N: merger arbitrage on cash deals |
|---|---|
| Months | 2016-03 to 2022-12 (82) |
| Excess over SPY a year | -10.6% (-20.2% to -0.6%), p 0.98 |
| **Does it beat SPY?** | **fail** |
| Per year (SPY; T-bills alone) | 1.5% (11.4%; 1.1%) |
| Worst drop (SPY) | 5.4% (23.9%) |
| Beta | 0.08 |
| Sharpe (SPY) | 0.14 (0.68); gap -0.54 (-1.36 to +0.23) |
| **Does it complement SPY?** | **unclear** |

**The wins were too small to pay for the collapses.** The typical deal made 1.7%, but 6 of 178 lost more than 20%
(Rogers -59%, Akorn -59%, Magnachip -43%, Sparton -42%, Sportsman's Warehouse -37%, Pacific Biosciences -34%),
which pulled the average down to 1.1% a deal. With about 57% of the money in deals and the rest in T-bills, the
rule earned only 0.4 points a year more than T-bills alone.

"Unclear" on the second question is the plan's wording: the fall was far smaller than SPY's, but the Sharpe ratio
was lower, though not reliably so. It was about as calm as cash because it earned about as much as cash.

**Small deals** (47, exploratory) did no better: 1.4% a year, worst drop 1.9%, mostly in T-bills for lack of deals.
Gaps of 5% to 20% did best (1.9% a year, Sharpe 0.49) on few deals. Selling after a fall of over 20% below the
price made it worse (0.6% a year).

**A scoring fault, found by the independent check and fixed.** The rule's first trade was on 2016-03-31, and the
scorer set that one day against SPY's whole March (+6.7%), giving -11.5% a year. From the same day it is -10.6%.
The trades and both verdicts are unchanged, and no earlier round is affected (their scored periods began with a
month or with the data). Both figures are in the JSON.

**Independent check (a separate program, its own implementation):** the same 178 deals and 174 purchases, -10.81% a year, 1.25%
growth, worst drop 5.53%, beta 0.076. It charges a trading cost when a deal pays out and this script does not;
with that cost added, this script gives -10.80%, 1.25% and 5.55%. It confirmed that the five worst deals really
collapsed, and found 19 of 20 sampled deals correct; the other (UCP) also paid in shares, and was never bought.
**Limits:** deals that collapse before their proxy is filed are missed, which flatters the rule a little.
