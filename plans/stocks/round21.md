# Stock research, rounds 21 to 23: edges other people say they found (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a share, fund or option. "Claim" means what a named person or company published;
a fail is about the rule as written here, not about anyone's honesty or skill.

## Why

Zak asked on 2026-12-13: find people who claim to have discovered edges, copy their strategies, and test them, with fundamental and technical
rules, on shares and on options. Two searches of the open web found 38 claims. This page **closes the list** at 35 rules before any of them is run, and gives
round 21's rules in full. Rounds 22 and 23 get their own pages, written before they are scored. No rule is added or dropped because of a result. A rule can only be
stopped at its data check, with the reason given.

## The closed list

- **Round 21, indexes and funds (21 rules, below):** C1 to C21.
- **Round 22, picking companies (7):** Greenblatt's Magic Formula; Minervini's Trend Template; copying Berkshire's ten largest holdings (Faber); CAN SLIM as AAII screens it;
  O'Shaughnessy's Trending Value; Kullamagi's episodic pivot; Dogs of the Dow.
- **Round 23, real option quotes, 2019 to 2022 (7):** tastytrade's 45-day strangle; Goyal and Saretto's cheap and dear straddles; Option Alpha's 30/10 put spread; the wheel;
  selling calendars into earnings ("Volatility Vibes"); buying straddles before earnings (Gao, Xing and Zhang); deep one-year calls instead of shares (Ayres and Nalebuff).

**Left out, with reasons:** no free prices before 2023 (same-day condors, tiny-delta weekly puts); rule not published (Universa); needs data we can't get (Zacks, Congress trades,
Town's analyst forecasts); too few signals (breadth thrust, midterm "sweet spot"); same idea as a rule already tested (Clenow, Faber, Connors' RSI, net-nets, short-seller lists).

## How the claims are judged

Each rule faces two separate questions.

1. **Does the claimed result show up?** The rule is run on the claimant's own years, as far as free data reaches, the claimant's way: their costs, their timing. Ours are shown beside it.
   - *Claimed leads* (yearly growth over the market; for C4 the Sharpe ratio): *shows up* if the rule has at least half the claimed lead.
   - *Claimed hit rates* (C5, C10, C12, C13): *shows up* if the rate is at least halfway from the plain rate (how often you'd win without the rule) to the claimed one. *No lead even as claimed:* the claimed rate is no better than the plain one.
   - *Can't say:* free data covers under half the claimed years (C1, C3, C11), or nothing was claimed in numbers (C9, C14 to C21).
2. **Did it work after it was published?** This is the one that counts, because nobody could have fitted the rule to those years. It runs from the month after
   publication to 2022-12.

The verdicts on question 2 are those of rounds 15 to 18, unchanged:

- **Beats the market?** *Pass:* the average yearly gap's 95% range is above zero with blocks of 3 and of 6 months, p at most the bar at both, worst fall within 5 points of the
  market's, and the rule also ahead on average in the claimant's years. *Fail:* the whole range is below zero. *Inconclusive:* anything else.
- **Complements it?** Round 6's test: worst fall at most two thirds of the market's, with a Sharpe ratio at least as high; the claimant's years can turn a yes into unclear.

**The bar.** 82 tries so far and 35 here make 117: p at most 0.025 / 117 = 0.00021. A million draws, seed 20261211. C11 and C12 have no known years after publication before 2023, so
neither can pass or fail question 2. The bar applies with blocks of 3 and of 6 months.

**Costs.** 0.05% of every dollar bought or sold in a fund, so a swap from one fund to another costs 0.10%. Funds' own fees are in their prices. Other costs are given with the rule.

**Timing.** A signal at a close is traded at the **next** trading day's close unless the claimant trades at the signal's own close, which is marked *same close*. Idle money earns T-bills.
Signals warm up beforehand; scoring starts on a month's first trading day with the position already held, and what is held then is charged as if just bought.
Nothing after 2022-12-30 is downloaded, saved or used.

## Round 21: the rules

### Shares and funds

| | Claim | Published | Claimed | After publication | Claimant's years, as free data allows |
|---|---|---|---|---|---|
| C1 | Dual Momentum (Antonacci) | 2014-11 | 17.4% a year against 9.6% for **world** shares, 1974 to 2013 | 2014-12 on: SPY, ACWX, AGG | 1997-06 to 2013-12: VFINX, VGTSX, VBMFX |
| C2 | Accelerating Dual Momentum (Hanly) | 2018-05 | $10,000 to $426,408 against $39,063, 1998 to early 2018 | 2018-06 on: SPY, SCZ, TLT | 1998-01 to 2018-04: VFINX, VINEX, VUSTX |
| C3 | Hedgefundie's 3x shares and 3x Treasuries | 2019-02 | Ahead of the S&P 500 with smaller falls | 2019-03 on: UPRO, TMF | 2009-07 to 2019-02 |
| C4 | 2x shares above the 200-day average (Gayed, Bilello) | 2016-03 | Sharpe 0.51 against 0.30, 1928 to 2015 | 2016-04 on: SSO | 1928-10 to 2015-10, French's market |
| C5 | January Barometer (Hirsch) | 1972 | February to December followed January 67.1% of the time, 1950 to 2022 (the often-quoted 84% counts January itself and leaves out flat years) | 1973-01 on, French's market | 1950-01 to 1972-12 |
| C6 | Growth-Trend Timing (Philosophical Economics) | 2016-02 | 1.5 points a year ahead of holding, 1930 to 2016 | 2016-03 on, French's market | 1949-03 to 2016-01 |
| C7 | Utilities as a warning (Gayed, Bilello) | 2014-04 | 13.9% against 9.8%, 1926 to 2013 | 2014-05 on: XLU, SPY | 1926-09 to 2013-07, French's industries |
| C8 | Vigilant Asset Allocation (Keller, Keuning) | 2017-07 | 10 to 16% a year against 7 to 8%, 1993 to 2016; the middle of that, 5.5 points, is used | 2017-08 on | 1997-06 to 2016-12: VFINX, VGTSX, VEIEX, VBMFX, VFISX, VFITX, VWESX |
| C9 | The 3% Signal (Kelly) | 2015-01 | "Beats the stock market", 2000-12 to 2013-06 | 2015-02 on: IJR, AGG | 2001-01 to 2013-06, VBMFX before 2004 |
| C10 | Double 7 (Connors) | 2008-11 | 80.4% of 153 SPY trades won, 1993 to 2007 | 2009-01 on: SPY | 1993-12 to 2007-12 |
| C11 | "Beat the Market" intraday SPY (Zarattini, Aziz, Barbon) | 2024-05 | 19.6% a year, Sharpe 1.33, 2007 to 2024 | none | 2016-02 to 2022-12 |
| C12 | MACD with a 200 average, "86% win rate" (YouTube) | unknown | 86% of trades win | none known | 2016-02 to 2022-12 |
| C13 | VIX spike-peak buy signal (McMillan) | 2013-05 | 6 wins, 1 loss, 2012-05 to 2013-05 | 2013-06 on, French's market | 1990-03 to 2013-05 |

- **C1:** at each month end, if the US fund's 12-month total return is above T-bills' over the same months, hold whichever of the US and foreign fund did better over 12 months; otherwise bonds.
- **C2:** at each month end, score = the sum of the 1, 3 and 6-month total returns, for US shares and foreign small companies. Hold the higher score if it is above zero, otherwise long Treasuries.
- **C3:** 40% UPRO and 60% TMF to the end of August 2019, when its author changed it, then 55% and 45%. Back to the weights at the close of each quarter's first trading day; the change is made at the close of 2019-09-03. Claimant's years use 40/60.
- **C4:** SPY's total-return level at a close against the average of its last 200 closes, this one included. Above: the 2x fund. Otherwise T-bills. In the claimant's years the fund is built: twice the day's return,
  less the T-bill return on the borrowed half and 1% a year. Reported beside it: their own assumption, 1% a year for everything and free switching.
- **C5:** if the S&P 500's price rose in January, hold shares from February to December, otherwise T-bills. January itself is held in shares. Trades at the January and December closes (*same close*). Also
  reported: how often February to December went the way January pointed, against always saying "up".
- **C6:** at each month end, unemployment for the month **before** (the latest then published) against its average over the 12 months ending there. At or below it: shares. Above it: shares only if the market's total-return level is above
  its 10-month average, otherwise T-bills. From 2016-02 the unemployment figures are those published at the time; the claimant's years use today's revised ones, as he did. Also reported against the plain trend exit.
- **C7:** at each week's last close, if utilities' total return over the last four weeks beat the market's, hold utilities for the next week, otherwise the market (French's 10 industries, daily, Utils).
- **C8:** score = 12 x the 1-month + 4 x the 3-month + 2 x the 6-month + the 12-month return, at each month end, for SPY, VEA, VWO, BND. If any is zero or below, hold whichever of SHY, IEF and LQD scores
  best; otherwise whichever one of the four scores best. (The authors call the two-fund version their best for its risk; it is reported beside this one.)
- **C9:** start with 80% IJR, 20% AGG. At each quarter's last close the IJR holding's target is 3% above its value after the last adjustment. Above target: sell the extra into AGG. Below: buy the gap from AGG, as far as it goes. When AGG passes 30%
  of the account, go back to 80/20. IJR's dividends go into AGG on the day. If SPY's quarterly close is 30% or more below its highest quarterly close in the last eight quarters, the next four signals to sell are not acted on, and the next target starts from what is held.
  *Same close.* No new deposits, which his book expects when bonds run out. Also reported without the skipping, which he is said to have dropped in 2020.
- **C10:** SPY above its 200-day average (closes, dividends not added) and at its lowest close of seven days: buy. Highest close of seven days: sell. *Same close.*
- **C11:** the band at each minute of the day is the average size of the move from the open over the last 14 days. Upper line: the higher of today's open and yesterday's close (less any dividend), times one plus the band; lower line: the lower of the two, times one minus it. At
  10:00, 10:30 and so on to 15:30: above the upper line go long, below the lower line go short. A long is closed when, at such a time, the price is below the higher of the upper line and the day's average traded price (VWAP); a short the other way round. Everything closes at
  the last bar. Trades at the next minute's open. Size: yesterday's account over today's open, times 2% divided by the sample deviation of the last 14 daily returns, at most 4 times, fixed all day; also with no borrowing. The 10:00 price is the close of the bar ending at 10:00, and a position can flip at one check. Costs: their $0.0045 a share, and ours, half a cent plus 0.01% a side. Judged on ours.
- **C12:** 15-minute bars, regular hours, joined from day to day. Close above the 200-bar exponential average, MACD (12, 26, 9) below zero and crossing above its signal line: buy at the next bar's open; stop at that average, target 1.5 times the distance to it. Shorts mirror it. If the price is
  already past the stop at the open, no trade. One position at a time, held overnight if need be; a gap past the stop fills at the open. Risk 1% of the account, at most 2 times the account. If one minute holds both stop and target, the stop counts. Main test QQQ, the video's market; second SPY. With a target 1.5 times the stop, a coin flip wins 40% of the time: that is the plain rate. Cost: half a cent plus 0.01% a side.
- **C13:** VIX closes 3.00 points or more above its close one, two or three days earlier: spiking starts. Then the first close, that day included, more than 3.00 points below the highest intraday VIX since the day spiking started: buy the market at that close (*same close*), hold 22 trading
  days, or leave at the close on which VIX ends above that peak. New signals while holding are ignored. Judged as shares when in and T-bills when out. Also reported: traded a day later, and with new signals restarting the 22 days. Plain rate: how often any 22 days gained.

### Options

Cboe publishes these as indexes built from real option prices; the funds are real funds.

| | Claim | Published | After publication | Before, Cboe's own backtest | Yearly cost charged |
|---|---|---|---|---|---|
| C14 | Sell a one-week put every week (WPUT) | 2015-08 | 2015-09 on | 2006-02 to 2015-08 | 1.56% (0.03% a sale) |
| C15 | Market-neutral option selling (SVRPO) | 2018-05 | 2018-06 on | 2006-01 to 2018-05 | none: it already trades at bid and ask |
| C16 | Shares with VIX calls as insurance (VXTH) | 2011-07 | 2011-08 on | 2006-04 to 2011-07 | none: calls are bought at the ask |
| C17 | Covered calls, more of them when VIX is 20 or higher (BXMC) | 2015-08 | 2015-09 on | 1990-02 to 2015-08 | 0.36%, half in months when half as many calls are sold |
| C18 | Covered calls at 30 delta (BXMD) | 2015-08 | 2015-09 on | 1990-02 to 2015-08 | 0.36% |
| C19 | Sell a put and a higher call (CMBO) | 2015-08 | 2015-09 on | 1990-02 to 2015-08 | 0.72% |
| C20 | Dividend growers plus covered calls (KNG) | 2018-03 | 2018-04 on | none | in the fund |
| C21 | Chosen dividend growers plus some calls (DIVO) | 2016-12 | 2017-01 on | none | in the fund |

- Markets: SPY from 1993, French's US market before. Days Cboe's files lack are handled as in round 15.
- **Extra comparisons, reported only:** C14 against the monthly PUT index; C17 against BXMH, which always sells half; C20 against NOBL, the same companies without the calls; C16 against PPUT.
- **C15** rose by about a third on one day in March 2020, which a market-neutral, T-bill-backed index shouldn't. If Cboe's published method doesn't explain it, C15 is stopped at the data check.
  Its method caps what a month can earn at about 3% plus T-bills (premiums of at most 1% of the index, backed by a third of it), so the file can be tested against that.
- KNG's and DIVO's calls are partly the manager's choice, so those two are scored as funds, not copied.

## Data check, before scoring

First and last days, gaps, and one-day moves of each fund and index against SPY; each fund's first month against the table; Vanguard funds' distributions present; VIX's highs and lows sane; unemployment without gaps; SPY and QQQ minute bars complete.
No returns of any rule are shown.

## What we expect

Most will trail a strong market after publication, as published edges usually do. C3 should lead until 2022 and then give up most of it. C4 should make more than SPY with deeper falls. C6 may do better than the plain trend exit.
C16 should fall less. C11 is the one we most expect to show up on its own years and shrink with our costs. Nothing is expected to clear the bar: eight years or fewer rarely can.

## Limits known in advance

Short windows can show a claim failing more easily than one working. Where a source left something out, our choice is marked above, and the claimant may have meant something else. Several sources were read second-hand.
The claims were picked for being popular and testable, so they aren't a fair sample of everything people sell.

## Changed before anything was scored (2026-12-13)

An automated outside reader checked each rule against its source before any result was computed (first version: commit fcf980f). Adopted: question 1 judged the claimant's way; hit-rate claims measured from the plain rate; McMillan's actual window, entry day and
treatment of repeat signals; Kelly's skipped sales, his dividends and data from 2000; Connors' published 80.4%; Hirsch's 67.1% for February to December instead of 84%; unemployment as first published; world shares as Antonacci's yardstick; longer histories for C8; QQQ as
C12's main test; costs for C17 by the calls sold. Not adopted: a hand rebuild of C15's March 2020, because the cap on what a month can earn tests every month instead of one.

**Faulty fund data found and repaired.** Yahoo's payouts for three Vanguard funds are wrong: VEIEX shows 82 monthly payouts from 2003 to 2009 that never happened, VGTSX three, VINEX two, and VINEX lacks its 1997 and 1998 capital gains (26.0% in 1998 according to its prospectus; 17.0% in
Yahoo's data). False payouts are taken out and each affected year is made to match the fund's own prospectus. These funds are used only in the claimant's years of C1, C2 and C8.

## Data check (2026-12-13, before scoring, no returns shown)

- Every fund has a price on each of SPY's days. Daily moves over 12% are real crash days. TMF's $10.49 payout in November 2009 is real: the price fell by the same amount.
- Cboe's files lack two or three days (2018-12-03, 2019-07-05, 2020-10-16); a missing day joins the next. SVRPO has one stray price, 2006-09-14, undone the next day. PUT jumps 18% to 72% on five days before 2008, where days are missing; only its values from 2015-09 on are used.
- The unemployment snapshots always end the month before, as they should: 82 months, none missing.
- SPY and QQQ minutes: no missing day. Days under 380 bars are early closes or the four halts of March 2020.
- Every rule gives a return for each month of its window, and the market is there for every one.
- Corrected, because a rule that trades a day after its first signal misses the start of that month: C1's and C8's claimed years start in 1997-06, not 1997-05, and C7's in 1926-09, not 1926-08.
- Corrected in the code: the January rule read years before the S&P file starts; the 3% rule's first step couldn't start from T-bills (a test now covers it).

---

Results go below this line after the run.

## Results (run once, 2026-12-13; checked by a second program the same day, one correction: C13's win count)

Full output: `docs/stock-round21.json`. Growth is yearly, the rule / the market. "Their years" are the claimant's, run their way. C11 and C12 have no known years after publication, so their figures are for 2016 to 2022 and carry no verdict.

| | Claim | Their years | Shows up? | Tested from | Growth since | Average yearly gap, points | Worst fall | Sharpe | Beats the market? | Complements it? |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | Dual Momentum | 12.2% / 6.6% | can't say | 2014-12 | 3.1% / 9.9% | -6.8 (-13.2 to -1.5) | 21.5% / 23.9% | 0.23 / 0.62 | fail | doesn't |
| C2 | Accelerating Dual Momentum | 20.4% / 7.0% | shows up | 2018-06 | 9.9% / 9.8% | -0.4 (-11.5 to +12.0) | 28.9% / 23.9% | 0.58 / 0.52 | inconclusive | doesn't |
| C3 | 3x shares and 3x Treasuries | 28.3% / 14.4% | can't say | 2019-03 | 10.9% / 10.5% | +7.0 (-23.3 to +34.9) | 65.4% / 23.9% | 0.43 / 0.56 | inconclusive | doesn't |
| C4 | 2x shares above the 200-day average | 20.1% / 9.3% | shows up | 2016-04 | 15.2% / 11.6% | +4.6 (-6.9 to +15.3) | 33.2% / 23.9% | 0.67 / 0.69 | inconclusive | doesn't |
| C5 | January Barometer | 13.2% / 12.8% | no lead even as claimed | 1973-01 | 10.1% / 10.3% | -0.8 (-4.0 to +2.4) | 29.8% / 50.2% | 0.53 / 0.43 | inconclusive | does its job |
| C6 | Growth-Trend Timing | 12.4% / 11.2% | shows up | 2016-03 | 10.5% / 12.7% | -1.9 (-5.1 to -0.0) | 24.9% / 24.9% | 0.62 / 0.73 | fail | doesn't |
| C7 | Utilities as a warning | 12.2% / 9.7% | shows up | 2014-05 | 4.0% / 10.6% | -6.0 (-13.4 to +1.3) | 32.0% / 23.9% | 0.27 / 0.68 | inconclusive | doesn't |
| C8 | Vigilant Asset Allocation | 17.7% / 7.0% | shows up | 2017-08 | 3.9% / 10.4% | -7.3 (-17.7 to +4.1) | 18.5% / 23.9% | 0.34 / 0.57 | inconclusive | doesn't |
| C9 | The 3% Signal | 9.0% / 3.6% | can't say | 2015-02 | 8.1% / 10.6% | -1.9 (-7.7 to +4.4) | 29.2% / 23.9% | 0.47 / 0.66 | inconclusive | doesn't |
| C10 | Double 7 | 10.8% / 10.4% | shows up | 2009-01 | 5.4% / 13.0% | -7.9 (-14.0 to -1.7) | 12.3% / 23.9% | 0.62 / 0.84 | fail | unclear |
| C11 | Beat the Market, inside the day | - | can't say | 2016-02 | 3.0% / 12.4% | -9.0 (-25.1 to +8.9) | 42.0% / 23.9% | 0.20 / 0.74 | - | - |
| C12 | MACD with a 200 average | - | doesn't | 2016-02 | 1.5% / 12.4% | -11.2 (-21.5 to -0.3) | 16.2% / 23.9% | 0.10 / 0.74 | - | - |
| C13 | VIX spike-peak buy signal | 5.5% / 9.6% | doesn't (first recorded as "shows up") | 2013-06 | 7.0% / 11.2% | -3.9 (-9.3 to +1.6) | 25.6% / 24.9% | 0.47 / 0.72 | inconclusive | doesn't |
| C14 | Sell a one-week put every week | 4.0% / 6.8% | can't say | 2015-09 | -0.5% / 11.5% | -12.2 (-17.9 to -6.9) | 22.4% / 23.9% | -0.09 / 0.69 | fail | doesn't |
| C15 | Market-neutral option selling | 12.5% / 8.6% | can't say | 2018-06 | 11.4% / 9.8% | -0.2 (-14.6 to +15.1) | 5.3% / 23.9% | 1.94 / 0.52 | inconclusive | does its job |
| C16 | Shares with VIX calls as insurance | 6.1% / 2.0% | can't say | 2011-08 | 11.2% / 12.1% | -0.2 (-8.6 to +14.3) | 28.2% / 23.9% | 0.59 / 0.81 | inconclusive | doesn't |
| C17 | More covered calls when VIX is high | 9.4% / 9.8% | can't say | 2015-09 | 6.4% / 11.5% | -5.2 (-9.7 to -1.0) | 21.9% / 23.9% | 0.50 / 0.69 | fail | doesn't |
| C18 | Covered calls at 30 delta | 9.8% / 9.8% | can't say | 2015-09 | 6.8% / 11.5% | -4.7 (-8.1 to -1.6) | 21.8% / 23.9% | 0.49 / 0.69 | fail | doesn't |
| C19 | Sell a put and a higher call | 8.4% / 9.8% | can't say | 2015-09 | 5.3% / 11.5% | -6.3 (-10.6 to -2.3) | 22.0% / 23.9% | 0.40 / 0.69 | fail | doesn't |
| C20 | Dividend growers plus covered calls | - | can't say | 2018-04 | 9.6% / 10.1% | -0.6 (-5.8 to +4.9) | 23.5% / 23.9% | 0.54 / 0.54 | inconclusive | doesn't |
| C21 | Chosen dividend growers plus some calls | - | can't say | 2017-01 | 12.2% / 11.3% | +0.4 (-4.1 to +5.1) | 18.5% / 23.9% | 0.80 / 0.64 | inconclusive | doesn't |

**Did the claims show up on their own years?** Of the nine that could be checked, six did (C2, C4, C6, C7, C8, C10) and three didn't (C5, C12, C13). So most of these people reported real numbers.

**Did they work afterwards?** Of the 19 with years after publication, none beats the market, 12 are inconclusive and 7 reliably trail it (C1, C6, C10, C14, C17, C18, C19). With trading free, C6 becomes inconclusive and the other six still trail.
C2 and C8 led the market by 13 and 11 points a year on their own years. Since publication C2 has kept level and C8 has trailed by 6.5. That is what a rule fitted to its past looks like, or an edge that faded; this can't tell them apart.

**Win rates.** C10's 80% claim is real: 80% of 140 trades won, and 76% of 143 since. But any stretch that long in SPY (seven or eight days) gained 58% and 61% of the time, and being out of the market most days cost more than the wins earned: 5.4% a year against 13.0%.
C13 won six of nine trades in McMillan's window, where he reported six of seven and any 22 days won 76% of the time. Over 1990 to 2013 it won 52% of 153, less often than any 22 days (63%). C12's "86%" was 43% on QQQ and 46% on SPY, against 40% for a coin flip with its targets.
C5: February to December went the way January pointed in 67% of 73 years, as Hirsch says. Simply always saying "up" was right in 75%.

**Costs decide one of them.** C11 grew 16.4% a year at the authors' costs and 3.0% at ours (market 12.4%). It trades nearly every day, and paying 2.5 to 5 cents a share each way, instead of half a cent, is the whole difference. It is the only rule here where the cost assumption decides the story.

**Two that "complement" the market, and why to be careful.**
- *C15, market-neutral option selling:* 11.4% a year with a worst fall of 5.3%, but only at month ends. On **daily** values it fell 40% between 2020-03-02 and 2020-03-23, more than the market, and then came back. A real account selling these options could have been closed out by its broker at the bottom. Our test uses month ends and can't see that. No fund follows the index.
- *C5, the January Barometer:* worst fall 29.8% against 50.2% with a slightly better Sharpe, but a lower growth. It is mostly "own shares, except in some years after a bad January", and 2008 was one of those.

This second question has no luck bar, and 19 rules were asked it.

**The best since publication:** C4, the double-size fund above its 200-day average, 15.2% a year against 11.6%. Its range runs from 7 points behind to 15 ahead, its worst fall was deeper than the market's, and without the borrowing the same signal trailed.

**What didn't go as expected:** C3 led until 2022 and ended level with the market after a 65% fall. C16 fell more than the market, not less.

**Second program (2026-12-13).** Written from the plan and the raw files, without seeing these results, for C1 to C19.

- **It found a fault in C13's win count.** The rule leaves early when VIX closes above its old peak, but the count held every trade for the full 22 days: 9 of 9 and 63% of 158, where the real exits give 6 of 9 and 52% of 153. That turned "shows up" into "doesn't". Its yearly returns always used the real exits, so they and the verdict after publication stand.
  The checker, which ignores a VIX spike that begins while a trade is still open, gets 5 of 7 and 51% of 140: the same answer.
- **The rest matches.** For the years after publication, growth is the same to 0.1 points for every rule but C13 (7.0% here, 6.2% there), and so are the verdicts it could judge, except that it measured C1 against world shares instead of SPY. Against those C1 kept level, 3.1% a year against 2.8%. Its range excludes SPY's lead, not the world's.
- **C11 and C12 differ more:** C11 3.0% here and 2.2% there at our costs, 16.4% and 16.0% at the authors'; C12 1.5% and 2.0% on QQQ, 7.0% and 7.7% on SPY. Part of C12's gap is how a jump past the target is filled. C11's wasn't traced.
- C4's and C8's own-terms figures differ because the checker charged interest on C4's borrowing, which the author didn't, and wasn't told C8's authors count 0.1% a trade.
- Not checked: C20, C21, the side versions, and the second range with longer blocks.

**Left out of the data check above, and found after scoring:** the C15 test had been run but not written down. Of 204 months, 195 stay within 3% plus T-bills and nine go just over (the most is 3.8%), as its method allows, since our months don't line up with its expiry dates. So it wasn't stopped. The daily fall was measured after scoring.
