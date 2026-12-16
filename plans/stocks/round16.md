# Stock research, round 16: three technical rules on single shares (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

The technical rules so far were tested on index options, sector funds and whole markets. Single shares have only been
bought on company reports and events, apart from price momentum inside two mixes (rules B and O). These three use prices and
trading volume only. Zak asked for technical and fundamental rules alike on 2026-12-13.

Three kinds of price signal, chosen because they bet on different things: strength over a year, a fresh break upwards, and a
short fall inside a rise. Moving-average crossovers and MACD mostly repeat the trend rule, and Bollinger Bands mostly repeat the
third one, so they are left out.

## Who can be bought (T1 to T3 on US shares)

The **500 largest companies** by market value, chosen after each quarter end from the rebuilt list (`universe2.json`) with round 1's
filter (above $5, a median of $10 million traded a day). Share counts are carried through splits and must be believable, as in the
round 5 rerun. A company that leaves the 500 isn't bought again, but a holding isn't sold for that reason.

## The rules

**T1. The past year's winners.** Two tests of one idea:

- *Main, outside the US:* big companies in the top 30% by return over the year to a month ago (Ken French's developed markets
  excluding the US, value-weighted), less 0.60% a year, against that whole market. 1990-11 to 2022-12 (386 months).
- *Second, US:* after each month end, the 50 of the 500 with the best 12-month return skipping the last month, at 2% each, traded at
  the next open. From its first trade in February 2017 to 2022-12 (71 months), against SPY.

**T2. Breakouts to new highs.** Buy at the next open after a stock closes above every close of the previous 252 trading days. Sell at
the next open after it closes below every close of the previous 100. 50 places at 2% each; on a crowded day the stock with the most
trading against its own 60-day average goes first. One position per company, never borrowing; spare cash earns the T-bill rate.
From its first trade (about January 2017) to 2022-12-30, against SPY.

**T3. Oversold bounce in an uptrend.** Buy at the next open when a stock's 2-day RSI closes below 10 while its close is above its own
200-day average. Sell at the next open after a close above the 5-day average, or after ten trading days. 20 places at 5% each, lowest
RSI first, spare cash as T2. Options rule R1's signal, on shares. From its first trade (about October 2016) to 2022-12-30, against SPY.

T2's 100-day exit and 50 places, and T3's ten-day limit, are my own round numbers, set now and not tuned.

**Order of a day, for every rule on US shares.** Signals use closes up to the day before. At the open, sales come first, then purchases.
T2 and T3 buy each stock with its set share of the portfolio's value at the previous close, or the cash left if that is less. T1, V1 and
V3 set every holding to its share of the portfolio's value at that open, as in earlier rounds, choosing among stocks that trade that
morning. In T2 and T3 an order on a stock with no price waits for its next open, and a company sold in the morning isn't bought
again that morning. SPY is measured from the same opening price as the rule's first purchase. When a company changes ticker, its new
prices are joined on so that the first new open equals the last old close, for signals and for holdings.

**Exact terms.** Signals use closes adjusted for splits and dividends; the filter and the 500 use raw prices. T1's return runs from the
month-end close twelve months before the pick to the one a month before it. T2's windows leave out the signal day, and "trading against
its average" is that day's dollar volume divided by the median of the 60 days before. T3's RSI is Wilder's, started on the first two
changes of the last 200 closes; the averages include the signal day; a stock still held after ten closes is sold at the next open. All
ties go to the bigger company, then the lower CIK.

**Earliest possible first trades**, since prices start on 2016-01-04: T3 2016-10-18, T2 2017-01-04, T1 2017-02-01. The real dates are recorded here
before scoring.

## Costs, endings and data faults

As the rounds 1 to 4 rerun: 0.05%, 0.15% or 0.30% each way by trading volume; a listing that ends within a year after a deal filing
pays its last price, any other ending loses 30%, a flat 30% is reported beside it, and **the harsher verdict stands**.

**Picks are made and audited before any return is computed.** These rules hunt for extreme prices, so bad data looks like a
signal. Checked: overnight moves over 30% and adjustment changes over 12% while held **and in the 252 trading days before buying**; names
against tickers; ticker changes; and that **every booked ending has no prices after it**.

## Scoring and bar

- **Does it beat the market?** T1 monthly (3-month blocks), T2 and T3 weekly (13-week blocks). p at most **0.025 / 51 = 0.00049**, the 95%
  range above zero, also with blocks twice as long, and a worst drop within 5 points of the market's. 1,000,000 draws, seed 20261211. Round
  15's plan explains the 51 and the order of the verdicts.
- **T1 passes only if** the main test meets all of that and the US average is also above zero. If not, it is
  inconclusive. Even a pass would mainly say that winners beat foreign markets, not that they beat SPY.
- **Does it complement the market?** Round 6's test: worst drop at most two thirds of the market's and Sharpe at least the market's. T1 is
  judged on its main test, and its US Sharpe must also be at least SPY's. Any rule that does its job then faces round 15's third question.
- **Growth a year** beside the market's, over the months really scored, is shown next to every average gap.

## Also reported, never used for the verdicts

1. Each US rule without its best stock, by what it added.
2. Against the **500 in equal parts**, renewed each quarter: does the signal add anything to simply owning these companies?
3. Costs doubled, and no costs. T3 trades most, so this matters most there.
4. T1: 1927 to 1962 in the US, before the years the first momentum studies used; and the 50 *worst* past performers.
5. T2 with a 50 or 200-day exit. T3 without the uptrend condition.
6. How alike the three are, and how alike each is to rules B, K and G (correlation of monthly excess returns).

## How unseen this is

- **The US years 2016 to 2022 are well used.** Seventeen rules have been scored on them, and I know roughly which shares soared:
  GameStop, Tesla, Nvidia. The rules are standard ones, but that knowledge can't be undone.
- **T1's main test** uses returns that round 14 scored only inside a mix with value and quality. Momentum outside the US hasn't been
  looked at alone here. It is widely published.
- T2 and T3 have no long free history, so six or seven years is all they get.

## What we expect

T1 a point or two a year ahead outside the US, short of the bar, and weak in the US after 2020. T2 close to the market with more
trading. T3 positive before costs and behind after them. A pass would be surprising.

## Limits known in advance

About a fifth of large companies that disappeared are still missing from the list, which flatters US results a little. Taxes are not
counted, and they would hurt T3 most: nearly all its gains are short-term. No fund copied T1's main test for most of those years.

## Before the run

Tests first, on made-up prices worked out by hand: the high and low windows exclude the current day, RSI, crowded days, the ten-day
exit, endings and cash. Then picks, the audit (recorded here), one scoring run behind a marker file, and an independent
recomputation given this plan, each rule's scored start date, and no results.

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
| T1 past winners, 22 other countries (main) | 386 months from 1990-11 | 6.6% (5.5%) | +1.0 (-1.6 to +3.6) | 0.22 | 54% (56%) | 0.33 (0.27) |
| T1 US shares (second) | from 2017-02-01 | 11.8% (11.0%) | +1.4 (-7.5 to +10.0) | 0.37 | 25% (24%) | 0.58 (0.62) |
| T2 breakouts to new highs | from 2017-01-04 | 7.5% (11.1%) | -3.5 (-11.5 to +4.5) | 0.80 | 23% (32%) | 0.47 (0.63) |
| T3 oversold bounce in an uptrend | from 2016-10-18 | 4.4% (11.7%) | -7.1 (-15.0 to +1.2) | 0.95 | 36% (32%) | 0.26 (0.67) |

Beats the market: T1, T2, T3 inconclusive. Complements: all three "doesn't". The flat 30% loss on endings changes no verdict (T1 US 10.6%, T2 6.1%,
T3 4.1% a year). Weekly drops for T2 and T3, monthly for T1.

Exploratory, never used for the verdicts:
- **T1** is the only one ahead on both tests, by amounts luck explains easily. Without Moderna the US version grows 11.0%, level with SPY.
  In the US from 1927 to 1962 past winners led by 3.4 points (+0.9 to +5.7), with a 78% worst drop. Past losers trail: -3.5 points abroad
  (-6.3 to -0.7) and -4.9 in the US (-16.0 to +7.0).
- **T2** trails with the 50-day and 200-day exits too (6.1% a year each), so the exit length isn't the reason.
- **T3 is eaten by costs**: 6,289 trades. With no costs it grows 11.8%, level with SPY; with double costs it loses 2.6% a year. Buying every dip,
  uptrend or not, grew 12.5% but fell 49%.
- Correlations of returns above SPY's (70 shared months): T1 with T2 0.58; none above 0.40 with rules B, K or G.

## Independent check

A separate program rebuilt T1 (both tests), T2 and T3 from the raw inputs and the plan, without seeing any result. Growth agrees within 0.01 points a year on
every test, average gaps within 0.01, Sharpe ratios to two decimals; the largest difference in a worst drop is 0.01 points. No verdict changes.
