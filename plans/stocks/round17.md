# Stock research, round 17: two fundamental rules and one that mixes both (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock or a fund.

## Why

Earlier fundamental rules bought cheapness, earnings news or a mix. Never tested alone: plain **quality**, and **steady dividend
growth**. The third rule asks whether a price signal helps a fundamental one, since cheap shares fell 55% in rule F. Zak asked for
technical and fundamental rules alike on 2026-12-13.

## The rules

**V1. High-quality companies.** Two tests of one idea, each with its own usual measure of profit:

- *Main, outside the US:* the most profitable 30% of big companies by operating profit against book equity (Ken French's developed
  markets excluding the US, value-weighted), less 0.30% a year, against that whole market. 1990-07 to 2022-12 (390 months).
- *Second, US:* after each quarter end, among the 500 largest companies (round 16's list), the 50 with the highest gross profit for
  each dollar of assets (rule B's measure, unchanged; most banks report no gross profit and drop out), 2% each, at the next open. From
  its first trade in April 2016 to 2022-12 (81 months), against SPY.

**V2. Steady dividend growers.** A real fund, so fees, trading costs and dead companies are already in the price:

- *Main:* **VIG**, which holds US companies that have raised their dividend at least ten years running, against SPY. Dividends
  reinvested. 2006-06, the first full month in Yahoo's record, to 2022-12 (199 months; first written as 2006-05 and 200, corrected before
  the run).
- *Second:* **NOBL**, S&P 500 companies with at least 25 years of rises, against SPY. 2013-11 to 2022-12 (110 months).

**V3. Cheap, healthy and rising.** After each quarter end, at the next open:

1. Round 5's companies: above $5, a median of at least $10 million traded a day, an operating profit, and a believable share count.
2. **Cheap:** the 100 lowest on enterprise value / operating profit.
3. **Rising:** of those, the ones whose adjusted close is above its own 200-day average.
4. **Healthy:** of those, the 25 with the best round 3 report score (at least seven of ten checks available); ties go to the cheaper
   company, then the lower CIK.

4% each. If fewer than 25 are left, the rest earns the T-bill rate. From its first trade in January 2017 to 2022-12 (72 months), against SPY.

**Order of a day, for every rule on US shares.** Signals use closes up to the day before. At the open, sales come first, then purchases.
T2 and T3 buy each stock with its set share of the portfolio's value at the previous close, or the cash left if that is less. T1, V1 and
V3 set every holding to its share of the portfolio's value at that open, as in earlier rounds, choosing among stocks that trade that
morning. In T2 and T3 an order on a stock with no price waits for its next open, and a company sold in the morning isn't bought
again that morning. SPY is measured from the same opening price as the rule's first purchase. When a company changes ticker, its new
prices are joined on so that the first new open equals the last old close, for signals and for holdings.

Figures are only those filed before the trading day, and stale ones (over 200 days) count as missing. Ties in V1 go to the bigger company,
then the lower CIK. **Earliest possible first trades:** V1 2016-04-01, V3 2017-01-03; the real dates are recorded here before scoring.

## Costs, endings and data faults

V1's US test and V3 follow the rounds 1 to 4 rerun: 0.05%, 0.15% or 0.30% each way by trading volume; deal endings pay the last price, others
lose 30%, a flat 30% beside it, and **the harsher verdict stands**. **Picks are made and audited before any return is computed:** share
counts, names against tickers, overnight moves over 30%, adjustment changes over 12% while held and in the 200 days before, ticker
changes, and that **every booked ending has no prices after it**. V2 pays 0.05% once, to buy.

## Scoring and bar

- **Does it beat the market?** Monthly, 3-month blocks. p at most **0.025 / 51 = 0.00049**, the 95% range above zero, worst drop within 5
  points of the market's; a pass must also hold with blocks twice as long. 1,000,000 draws, seed 20261211. Round 15's plan explains the 51 and
  the order of the verdicts.
- **V1 and V2 pass only if** the main test meets all of that and the second test's average is also above zero. If not, the
  verdict is inconclusive. Even a pass for V1 would mainly say that quality beats foreign markets, not that it beats SPY.
- **Does it complement the market?** Round 6's test: worst drop at most two thirds of the market's and Sharpe at least the market's, with
  the second test's Sharpe at least its market's too. Any rule that does its job then faces round 15's third question.
- **Growth a year** beside the market's, over the months really scored, is shown next to every average gap.

## Also reported, never used for the verdicts

1. **What each step adds to V3:** cheap alone; cheap and rising; cheap and healthy; all three. This is the question the rule exists for.
   Each holds 25 of the same 100 at 4%: the cheapest, the cheapest that are rising, the healthiest, and the rule itself.
2. V1's US test and V3 without their best stock; costs doubled; against the 500 in equal parts.
3. V1 since 2013-07, after the paper that made it well known; and the *least* profitable companies.
4. V2 in SPY's ten worst months.
5. US big companies that are both cheap and profitable, from 1963, before costs (Ken French's library). It has no price signal, so it only
   bears on the first two parts of V3.
6. How alike the three are, and how alike each is to rules B, F, O and U (correlation of monthly excess returns).

## How unseen this is

- **V1 is the least fresh.** In round 13's side tests US quality alone made 11.1% a year against 9.6%, which is partly why it was picked.
  So US factor data isn't used as evidence here. The main test's returns were scored in round 14 only inside a mix.
- **V2:** VIG and NOBL haven't been scored here. Their records are public, and I know roughly that VIG fell less in 2008 and kept close to
  SPY. Both funds still exist; dividend funds that closed aren't counted.
- **V3** uses years that seventeen rules have already been scored on, and rule F's 55% fall suggested it.

## What we expect

V1 slightly ahead outside the US, with similar falls. V2 a little behind SPY with somewhat smaller falls, short of the two-thirds line.
V3 better than cheap alone, mostly from missing part of early 2020, and still not ahead of SPY. A pass would be surprising.

## Limits known in advance

About a fifth of large companies that disappeared are still missing from the list, which flatters V1's US test and V3 a little. V1's two
tests measure quality differently, so a disagreement may come from the measure rather than the country. Taxes are not counted.

## Before the run

Tests first, on made-up companies worked out by hand: the order of V3's steps, a short list leaving cash, stale figures, endings, and the fund
returns with dividends. Then picks, the audit (recorded here), one scoring run behind a marker file, and an independent recomputation
given this plan, each rule's scored start date, and no results.

## What the pick audit found (2026-12-13, before any return)

First purchases: T3 2016-10-18, T2 2017-01-04, T1 2017-02-01, V1 2016-04-01, V3 2017-01-03, all as forecast.

- **The 500 were missing their biggest names.** Alphabet, Meta, Visa, Mastercard, Comcast, Nike and dozens of others have several share
  classes and give no single total on the cover page. The newest diluted average count now stands in; seven that give none (Alphabet,
  Visa, Berkshire, Disney, Simon Property, Constellation Brands, Hershey) have a rounded count entered by hand, used only to place them.
  About twenty fast-traded companies a quarter still have no count, such as DraftKings and Carvana.
- **Twenty-four spin-offs, splits and payouts were booked wrongly** (United Technologies, Aptiv, Yum, Pentair, Wyndham, XPO, U-Haul, Trane and others), which
  would have looked like crashes. Each is corrected by what was handed over at its first price, which leaves every overnight move within
  about 4%. For four the price is missing or was not used and no overnight move is assumed. Payouts under 5% (Merck, IBM) are left.
- **Left out:** SPDR Gold Trust (a fund) and NAMI Corp (a shell priced as Pinnacle Foods); one day of false Nordstrom prices; and Alcoa's and
  Fox's prices from before those companies existed.
- **Endings:** 28 while held, none with later prices of its own. Monsanto and Valspar were bought for cash in full, but the vote was over a year
  earlier, so the deal rule would have charged 30%; they pay their last price. The flat 30% version still charges them.
- V3 keeps round 5's saved figures, so its company list is the one that rule had.

---

# Results (one run, 2026-12-13)

**None of the three beats its market, and none complements it.**

| | Period | Grew a year (market) | Average gap a year, 95% range | p | Worst drop (market) | Sharpe (market) |
|---|---|---|---|---|---|---|
| V1 high quality, 22 other countries (main) | 390 months from 1990-07 | 5.6% (5.2%) | +0.3 (-0.9 to +1.5) | 0.31 | 53% (56%) | 0.27 (0.24) |
| V1 US shares (second) | from 2016-04-01 | 10.8% (11.6%) | -0.5 (-5.8 to +4.7) | 0.57 | 32% (24%) | 0.61 (0.69) |
| V2 dividend growers, VIG (main) | 199 months from 2006-06 | 9.2% (9.0%) | -0.1 (-2.1 to +2.1) | 0.53 | 41% (51%) | 0.64 (0.56) |
| V2 dividend growers, NOBL (second) | 110 months from 2013-11 | 10.7% (10.9%) | -0.3 (-3.6 to +3.2) | 0.55 | 23% (24%) | 0.73 (0.71) |
| V3 cheap, healthy and rising | from 2017-01-03 | 0.6% (11.1%) | -8.9 (-25.3 to +6.5) | 0.87 | 47% (24%) | 0.09 (0.63) |

Beats the market: all three inconclusive. Complements: all three "doesn't". The flat 30% loss on endings changes no verdict.

Exploratory, never used for the verdicts:
- **V2 is the nearest to useful.** It matched SPY's growth with a somewhat smaller worst drop and a better Sharpe ratio in both funds, but the bar asked
  for a drop a third smaller and it got a fifth (VIG) or almost nothing (NOBL). Against holding less SPY it was ahead by 1.3 points a year
  (+0.1 to +2.5) for VIG and 0.8 (-2.0 to +3.7) for NOBL. In SPY's ten worst months it lost 8.5% on average against 10.1%. The first range
  only just clears zero, and it is one of dozens of comparisons, so it isn't evidence of an edge. Both are funds that survived.
- **V1**: the least profitable big companies abroad trail by 2.8 points a year (-4.4 to -1.2). Avoiding bad companies mattered more than
  picking the best. US companies both cheap and profitable (1963 on) grew 6.0% against 10.2%, but that group often holds very few companies.
- **V3**: waiting for rising prices made the cheap rule worse. Cheap and healthy alone grew 7.2%; asking for a rising price too took it to 0.6%, 8.4 points a
  year less (-24.7 to +4.4). The range is too wide to call that a real effect.
- Correlations of returns above the market's (70 shared months): the new rules' highest with B, F or O is 0.39 (V3 with O).

## Independent check

A separate program rebuilt V1 (both tests), V2 (both funds) and V3 from the raw inputs and the plan, without seeing any result. Growth agrees within 0.01 points a year on
every test, average gaps within 0.01, Sharpe ratios to two decimals; the largest difference in a worst drop is 0.08 points (V3). No verdict changes.
