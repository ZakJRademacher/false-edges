# Round 19: the r/RealDayTrading method (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock or a fund.

Zak asked on 2026-12-13 for the subreddit's strategies to be listed and tested, then supplied its wiki (488 pages) and said to start with its
main method. An earlier draft of this file rested on OneOption's free pages; this one rests on the wiki. Page numbers are the wiki's.

## What is tested, and what isn't

Seven rules, each run once: the core method in two written forms, the short mirror of both, and three SPY day patterns.
**The list is closed.** Nothing is added because of what these show.

- **The written rules, not the traders.** The wiki says reading a chart is a skill that takes two years and that its rules are a starting point
  (pages 41, 134, 446, 452). A fail applies to this version of the written rules, on these companies and years. It doesn't show that a skilled person can't.
- **Left for later, untested:** holding for days, Heikin-Ashi reversals, holding losers until they recover, trendlines and "algo lines", anything with options.
- **Not in the text:** its videos, about a dozen chart pages, and three extra bear-market methods that it announces but never describes (page 483).

## Words used

- **Bars:** 5-minute, regular hours, 78 a day. A decision uses finished bars only and trades at the **next bar's open**.
- **Normal hourly swing:** the average true range, as a share of the hour's close, of the last 50 full hours before today. Hours start at 9:30, six a day; the last half hour is
  left out. True range counts the close before it, but only within the same day (page 70).
- **Relative strength (RS):** the stock's percentage move from the open of the 12th bar back to this close, divided by its normal hourly swing, less the same for SPY. This is the wiki's
  "real relative strength" (pages 70 and 71) with the price divided out of both halves, so a split can't distort it. Only today's bars are used, so it starts at 10:30.
- **Smoothed RS:** the average of today's last 12 RS readings, or as many as there are (pages 72 and 73).
- **3 and 8 averages:** exponential averages of 5-minute closes, weight 2 / (n + 1), started at today's first bar.
- **VWAP:** today's volume-weighted average of (high + low + close) / 3.
- **Busy:** today's dollars traded so far (each bar's close times volume) **above 1.5 times** the average to the same time over the last 20 full days (page 143). Dollars, so that a split can't distort it.
- **Yesterday's close, high and low** are first scaled by the split and dividend factor between the two days, from the daily file's raw and adjusted closes. A
  difference no bigger than the adjusted prices' rounding counts as none. Alpaca's true daily open isn't used.
- **Daily chart good:** at yesterday's close, above its 50, 100 and 200-day averages, and the last two daily Heikin-Ashi candles green with no lower wick
  (page 134, rules 3 and 4). **Bad** is the exact mirror. Adjusted daily prices from 2016-01-04, the first there are; Heikin-Ashi starts at a company's first bar. Fewer than 200 days is neither good nor bad.

## The companies

Each month, the **200 most-traded** companies of the round 7 list: median daily dollar volume over the month before, price at least $10 (page 134), listed the whole
of the month before, and still listed on the 1st. Ties go by ticker. Foreign filers, funds and companies without SEC accounts aren't on that list. One share class each.

## The stock rules

Five places, a fifth of the money each, no borrowing. One place a company. Nothing is held overnight.

**To buy, all of these must hold when the signal bar ends** (pages 134 and 135): SPY is above yesterday's close; the stock is above yesterday's close; it is above VWAP;
its daily chart is good; it is busy; RS and smoothed RS are both above zero. If more qualify than there are places, the highest smoothed RS go first.

| | Rule | Signal | Exit |
|---|---|---|---|
| D1 | Strong stock, 3/8 cross (page 105) | The stock's 3 average crosses above its 8 after being at or below it | Its 3 average is below its 8 |
| D2 | Strong stocks when SPY turns up (pages 84, 134, 148) | **SPY's** 3 average crosses above its 8 | RS is zero or below |
| D3 | D1 mirrored: short weak stocks | 3 crosses below 8 | 3 is above 8 |
| D4 | D2 mirrored | SPY's 3 crosses below its 8 | RS is zero or above |

The places, the shorts, the need for every condition at once and the same-day close are my design, not the wiki's. Its "3 to 5" is a watchlist.

Signals from the bar ending 10:30 to the one ending 15:30. Anything still held is closed at the open of the 15:55 bar. A place freed at an open can be refilled at that open.

**My choices where the wiki leaves a gap or disagrees with itself:** one 10:30 start (it says 30, 45 and 60 minutes); 5 places (it says 3 to 5); the 3/8 cross on SPY as the sign
that a dip is over, which page 148 gives, in place of a hand-drawn trendline (page 134); no fixed stop, since it exits on the signal; no test for "room to the next
resistance", which needs drawn lines. It also says "undecided" markets shouldn't be traded but doesn't define one, so up or down on the day decides.

## The SPY patterns

All the money in SPY, long or short, one trade a day per rule. QQQ is the second test. Early-closing days are skipped.
A **gap** is an open above yesterday's high or below yesterday's low (page 109), with those levels lowered by any dividend that day. Written for a gap up; a gap down is the mirror.

| | Rule | Entry | Exit |
|---|---|---|---|
| S1 | Gap reversal (page 113) | In the first hour, the first bar to close below the day's opening price: short | Yesterday's close is reached (gap filled), or a bar closes above the day's high up to the bar before it |
| S2 | Gap and go (pages 199, 240) | The first six bars all close at or above the opening price: buy at 10:00 | A bar closes below the opening price |
| S3 | Trend day (pages 250 to 253) | Three long stacked bars of one colour on heavy volume, all inside the first 45 minutes: join them | A large opposite bar off the day's extreme |

- All close at the open of the 15:55 bar at the latest. S1 makes no trade if the gap is already filled when it would enter. Its target counts as filled only if price trades a cent past it.
- **S3's pattern:** three bars in a row, each closing below its open (for a down day); each body at least the average size for that time of day over the last 20 full days; each bar's
  high, for the second and third, no higher than the middle of the body before it ("little to no overlap"); and the three bars' volume together above its 20-day average for those
  times. The first such three count. No gap is required: the wiki says the pattern "can" follow one. **S3's exit** (page 252, for a short): a green bar whose body covers the red body before it, where either of
  the two made the day's low; or a hammer, a bar that makes the day's low, with a lower wick at least twice its body and an upper wick no longer than its body.

The wiki claims S1 has much better odds than S2 (pages 113 and 114). The gap between them, in win rate and in average result, is reported with a range.

## Costs

A side costs half the spread plus 0.01% for slippage. For a stock, half the spread is the larger of half a cent and 0.01% of the price: about 0.02% a side for a $100 stock and 0.06%
for a $10 one. For SPY and QQQ it is half a cent. Set at about today's level for every year, as in earlier rounds, so no commission, though most brokers charged one until late 2019. No borrowing fee for same-day shorts. Results at no cost and at double, and the cost at which each rule breaks even, are shown.

## How each is judged

D1 to D4 are scored from **2016-11-01** and S1 to S3 from **2016-03-01**, to 2022-12-30. Alpaca's daily prices start on 2016-01-04, so no stock has a 200-day average before mid-October 2016; the SPY
patterns need only 20 days. **2023 on stays sealed.** Every trading day counts, with zero on days without a trade.
75 tries came before, so with these seven, one claim each, the bar for question 1 is **p at most 0.025 / 82 = 0.00030**. 5-day blocks, 1,000,000 draws, seed 20261211.

1. **Does it make money after costs?** *Pass:* the average day's 95% range is above zero, p clears the bar, the range with 10-day blocks is above zero too, the average is positive in both
   2016 to 2019 and 2020 to 2022, and, for S1 to S3, positive on QQQ. *Fail:* the whole range is below zero. Otherwise *inconclusive*. Under 100 trades is *too few to judge*.
   A fail needs only the ordinary 95% range, as in earlier rounds, so "fail" is easier to reach than "pass".
2. **Does it beat SPY?** Only asked of a rule that passes question 1, with the same conditions: the rule's day plus T-bill interest on the idle overnight cash, less SPY's day with dividends.
   For the rest, both growth rates are shown without a verdict.
3. **Does picking strong (or weak) stocks help?** D1 to D4, described with a range and no verdict. The range is over days, each day the average of its trades. Two views:
   - **The whole trade:** before costs, less the average of all the other listed companies over the same bars in the same direction, and less SPY the same way.
   - **Strength alone:** for every signal, the move over the next 30 minutes less the average of the other companies that met every condition **except** RS and the stock's own cross at that bar.
     Signals with no such company, or after 15:25, are left out and counted.

**Then, reported but never used for a verdict:**
- **Entries apart from exits:** for every signal, whether or not a place was free, the average move after 5, 15, 30 and 60 minutes and to 15:55, less the same average of the other companies.
  This follows the wiki's own "walk-away" check (pages 349 to 354).
- **The page 134 claim** that more of its rules met means better trades: every 3/8 cross with RS above zero, nothing else required, grouped by how many of SPY direction, VWAP, two Heikin-Ashi days and the three averages were met.
- Win rate and profit factor beside the wiki's targets of 75% and 2.0; trades a day; the result without its best day and best company; each year.

## Checks before any return is computed

- Five-minute prices against the daily file for every company and day: open, high, low, close and volume. Days that disagree by more than 1% on the close are listed and looked at.
- Missing bars and halts counted. A missing bar carries the last price, gives no signal and can't be traded; a sale waits for the next bar that traded. A position that never trades again that day is closed at the next day's open, and counted.
- The company lists: known names present, dead companies gone after their last day, no ticker twice in a month.
- Counts of signals and trades for each rule by year, and names picked most often.
- Ten trades a rule printed with their bars and worked through by hand against this plan, up to the entry.

## What we expect

Before costs, small and close to nothing. After costs, D1 and D3 clearly behind, because a 3/8 cross on 5-minute bars trades many times a day.
D2 and D4 less often, so less behind. S1 to S3 near zero. If RS carries anything, it should show in question 3 before costs.

## Limits known in advance

- The 200 most-traded companies have tight spreads but are also the most watched. The wiki's traders also use smaller ones.
- Bars come from the full tape, so opens and highs can include odd prints. Real fills could be worse than the next open.
- The short-sale limit after a 10% fall is ignored, which flatters D3 and D4.
- The comparison companies in question 3 still differ in sector and in how much they swing.
- 2016 to 2022 was mostly a rising market and these years have been used for other rules, though not with 5-minute stock prices. SPY's minute prices were loaded before, for other rules.
- The wiki was written from 2021 to 2023, so its authors had seen the last part of this period.

## Outside critique, before locking (2026-12-13)

Changed because of it: the start month, dollars for volume, the dividend and split factor, the hammer exit, SPY's smaller spread, reopening after a halt, one claim a rule, and "strength alone" in question 3.
Kept: RS in percentages, because the two forms are the same formula; the earlier rounds' way of drawing ranges, so results compare; and costs at today's level.

**Amended the same day, before any code or download:** the start dates. The locked version had every rule starting in March 2016, when no 200-day average exists.

**Settled in a code review, before any scoring:** a bar that never traded gives no entry or exit signal for SPY, QQQ and stocks alike (SPY itself stopped four times in March 2020). S3's
bar sizes are compared as a share of price. "A cent past the target" is used for S1's entry check as well as its exit. A company's averages never reach back into another owner of its ticker.
Four tickers on the company list are left out: GLD, USO and EEM are funds, and B's prices belong to another company. Yesterday's high and low for a gap come from the
five-minute bars, because the daily file holds stray prices (SPY's low on 2017-08-17 is 4.6% under any minute of that day).

**Data check, before any scoring (2026-12-13):** 310,080 company-days, one missing. All 100 sampled entries were rebuilt from the raw prices by a separate script and every condition held.
On 2019-10-09, 2021-10-25 and 2022-01-26 Alpaca has no prices for 26 to 109 of the 200 companies for hours at a time, so the stock rules skip those days (three trades) and leave them out of
the averages. Trades found: D1 1,736, D2 2,022, D3 748, D4 879; on SPY S1 532, S2 203, S3 106.

## Results (scored once, 2026-12-13; docs/stock-round19.json). Checked by a second program the same day

None passes. Question 2 (against SPY) was asked of none.

| | Trades | A year after costs (95% range) | Before costs | Won, after costs | Growth with T-bill interest / SPY | Verdict |
|---|---|---|---|---|---|---|
| D1 strong stock, 3/8 cross | 1,734 | -2.1% (-3.9 to -0.1) | +0.3% | 26% | -0.9% / 11.9% | fail |
| D2 strong stocks, SPY turns up | 2,015 | -3.4% (-5.7 to -1.2) | -0.7% | 37% | -2.3% / 11.9% | fail |
| D3 weak stock, 3/8 cross, short | 748 | -0.9% (-3.1 to +2.1) | +0.2% | 29% | +0.2% / 11.9% | inconclusive |
| D4 weak stocks, SPY turns down, short | 879 | -2.2% (-4.8 to +0.1) | -0.9% | 43% | -1.0% / 11.9% | inconclusive |
| S1 gap reversal | 532 | -0.6% (-3.5 to +2.4) | +1.2% | 43% | +0.4% / 12.4% | inconclusive |
| S2 gap and go | 203 | +0.6% (-1.3 to +2.5) | +1.3% | 41% | +1.7% / 12.4% | inconclusive |
| S3 trend day | 106 | -0.2% (-2.6 to +2.2) | +0.2% | 58% | +0.9% / 12.4% | inconclusive |

- **Picking strong or weak stocks** added nothing reliable (question 3, in 0.01% a trade): the whole trade less the other companies, D1 +0.9 (-3.5 to +6.2), D2 -1.6 (-5.0 to +1.6), D3 -1.5 (-8.2 to +5.2), D4 -0.4 (-7.2 to +6.5).
  Strength alone: D1 +3.2 (-2.3 to +9.5), D2 -1.2 (-4.2 to +1.7), D3 -3.2 (-10.7 to +3.7), D4 -3.1 (-7.1 to +0.5). A trade costs 4.2 to 4.4.
- **Entries apart from exits:** no horizon is reliably ahead of the other companies for any of the four, so a better exit had nothing to work with.
- **Gap reversal against gap and go:** the wiki says reversals have much better odds. Win rate +1.4 points (-6.4 to +9.1) on SPY, average result slightly worse. No support for the claim.
- **Page 134:** for longs, meeting more of the four rules didn't help (29%, 30%, 31%, 30%, 29% won for none to all four). For shorts it rose from 29% to 32%, worth about 0.02% a trade before costs of 0.04%.

## Second program (2026-12-13)

Written from the plan alone, without seeing these results. It stopped before writing a report, so its saved figures were compared directly.

| Rule | Yearly average after costs, first / second program | Trades |
|---|---|---|
| D1 | -2.06% / -2.15% | 1,734 on 541 days / 542 days |
| D2 | -3.43% / -3.54% | 2,015 on 602 days / 603 days |
| D3 | -0.90% / -0.98% | 748 on 241 days / 243 days |
| D4 | -2.17% / -2.25% | 879 on 311 days / 315 days |
| S1, S2 on SPY | -0.58%, +0.58% / the same to the last digit | 532, 203 / the same |
| S3 on SPY | -0.16% / -0.12% | 106 / 106 |

The second program found a few more trading days for D1 to D4. Which signals differ wasn't traced. No verdict changes. D4 is the closest call: the top of its range is +0.07% here and -0.05% there, so "inconclusive" is one step from "fail".
