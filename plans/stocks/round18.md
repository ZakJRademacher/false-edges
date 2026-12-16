# Stock research, round 18: closing the gaps (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock or a fund.

## Why

After 27 rules Zak asked on 2026-12-13 whether any fundamental or technical ideas were missing, and asked for a comprehensive study. Several were.
This plan lists them all at once and **closes the list**: these 24 rules run, each once, and no rule is added because of what they show.
An outside critique on 2026-12-13, before any code or result, changed several terms and added X9; the list closed after it.

## The rules

"Abroad" is Ken French's developed markets excluding the US. "US" is his whole US market, value-weighted. Big companies only, unless it says
otherwise; his groups are formed on figures already published. "Fund" is a real fund against SPY, dividends reinvested, 0.05% once to buy.
Every second test can turn a pass into inconclusive and nothing else.

### Fundamental

| | Rule | Main test | Second test | Yearly cost |
|---|---|---|---|---|
| X1 | Growth companies: the 30% dearest against book value | Abroad, 1990-07 on | Fund IVW, 2000-06 on | 0.30% |
| X2 | Value companies: the 30% cheapest against book value | Abroad, 1990-07 on | Fund IVE, 2000-06 on | 0.30% |
| X3 | High dividend yield: the top 30% of payers | US, 1927-07 on (all sizes) | Fund VYM, 2006-12 on | 0.30% |
| X4 | Cheap against earnings: the top 30% by earnings yield | US, 1951-07 on (all sizes) | US from 1978-01, after Basu (1977) | 0.30% |
| X5 | Slow expanders: the 30% growing their assets least | Abroad, 1990-07 on | US from 2009-01, after Cooper, Gulen and Schill (2008) | 0.30% |
| X6 | Profits backed by cash: the 20% with the lowest accruals | US, 1963-07 on (all sizes) | US from 1997-01, after Sloan (1996) | 0.30% |
| X7 | Companies shrinking their share count | US, 1963-07 on (all sizes) | Fund PKW, 2007-01 on | 0.30% |
| X8 | The whole market, only when it's cheap | US, 1926-07 on | The same from 1990-01 | 0.05% a switch |
| X9 | Small companies, without the tiniest: the second-smallest fifth | US, 1926-07 on | Fund IWM, 2000-06 on | 0.30% |

**X8:** hold the US market next month if its price against ten years of earnings is at or below the median of every earlier month since 1881, otherwise
T-bills. From Robert Shiller's monthly file, made usable at the time: the price of the month just ended, average earnings over the 120 months ending **twelve
months earlier**, and consumer prices one month old. Shiller fills in the months between reporting dates, so a shorter lag could use earnings nobody
had seen. The median uses only the months before this one. His file holds later corrections, so X8 and Z2 are **looked at backwards**, not as traded.

X7 repeats rule J's idea on 60 years instead of seven, because J rested on GameStop. X2 was tested only inside mixes before.

### Technical

| | Rule | Main test | Second test | Cost |
|---|---|---|---|---|
| Y1 | Last month's losers: the bottom 30% by one-month return | US, 1926-07 on | US from 1991-01, after Jegadeesh (1990) | 0.15% a month |
| Y2 | Five-year losers: the bottom 30% by return from 60 to 13 months ago | US, 1931-01 on | US from 1986-01, after De Bondt and Thaler (1985) | 0.30% a year |
| Y3 | The calmest fifth of companies, by daily swings | US, 1963-07 on (all sizes) | Fund USMV, 2011-11 on | 0.60% a year |
| Y4 | Hold less when the market is jumpy | US, 1928-08 on | Abroad, 1992-08 on | 0.05% of what's traded |
| Y5 | Golden cross: 50-day average above the 200-day | US, 1927-07 on | Abroad, 1991-07 on | 0.05% a switch |
| Y6 | MACD (12, 26, 9) above its signal line | US, 1927-07 on | Abroad, 1991-07 on | 0.05% a switch |
| Y7 | Bollinger dip: buy below the lower band, sell at the middle | US, 1927-07 on | Abroad, 1991-07 on | 0.05% a switch |
| Y8 | Breadth: hold shares when most groups are rising | US, 1927-06 on, 49 industries | Abroad, 1990-07 on, 21 countries | 0.05% a switch |
| Y9 | Shares from November to April, T-bills from May to October | US, 1926-11 on | Abroad, 1990-11 on | 0.05% a switch |
| Y10 | The turn of the month: its last trading day and the next three | US, 1927-07 on | Abroad, 1991-07 on | 0.05% a switch |
| Y11 | Volume surge: the 50 of the 500 largest trading most against normal | US shares, 2016-05 on, against SPY | none | As rounds 16 and 17 |

**One way of trading for every whole-market rule (X8, Y4 to Y10, Z2).** They use the market's daily returns and hold T-bills when out. A signal at one
day's close, month ends included, is traded at the **next** day's close, so it earns returns from the day after that. Y9's and Y10's days are known in
advance, so they trade at the close before: Y10 is bought at the close before a month's last trading day and sold at the close of the third. The calendar is
the days that really traded. Foreign returns are in dollars, on French's own calendar.

- **Y4:** the share held next month is the median of every earlier month's volatility (this one included) divided by this month's, never above 100%. It
  drifts with the market during the month, and the cost is on what is traded to reach the new share. The history starts in 1926-07 (1990-07 abroad). Volatility is the standard deviation
  of that month's daily returns.
- **Y6:** averages are exponential, with weight 2 / (days + 1), started at the first level.
- **Y7:** the band is the 20-day average less two population standard deviations, this day included.
- **Y8:** a group is rising when its month-end level is above the average of its last ten, this one included. More than half of the groups with ten
  months of returns must be. Abroad the groups are the 21 countries of round 14, in dollars, and what is held is the whole market outside the US.
- **Y11:** after each month end, average dollar volume over the last 5 days divided by the median of the 60 days before those. 2% each at the next open, held a month; list,
  filter, endings and order of the day as rule T1.

Moving-average crossovers, MACD and Bollinger Bands were left out of round 16 as near-repeats. That was a judgement; now they get a test.

### Both kinds, the short side, and two common options trades

| | Rule | Main test | Second test | Cost |
|---|---|---|---|---|
| Z1 | Own the strong, bet against the weak | Abroad, 1990-11 on | US, 1994-01 on | 3% a year |
| Z2 | Leave the market only when it's both dear and falling | US, 1927-06 on | The same from 1990-01 | 0.05% a switch |
| Z3 | Covered calls | Cboe's BXM, 2002-05 on, against SPY | none | 0.03% a month |
| Z4 | Collar: shares, a put bought and a call sold | Cboe's CLL, 2008-10 on, against SPY | none | 0.04% a month |

- **Z1:** for each $1, T-bills plus $1 owned and $1 bet against, split equally over four sets: cheap less dear, profitable less unprofitable, slow less fast expanders, winners less losers
  (HML, RMW, CMA, WML or Mom), evened up monthly. The 3% covers trading and borrowing and is a guess; results at 0% and 6% are shown.
- **Z2:** X8's "dear" and the 10-month average must both say so; otherwise it stays in the market. This joins a fundamental signal and a
  technical one at market level.
- **Z3 and Z4** were left out of round 15 as near-repeats of rules already there. Both start at the first full month
  after launch. The collar pays 0.03% a month for its call and 0.03% a quarter for its put.

**French's columns, fixed now:** X1 `BIG LoBM`, X2 `BIG HiBM`, X3 and X4 `Hi 30`, X5 `BIG LoINV`, X6 `Lo 20`, X7 `< 0` (a net fall in shares), X9 `Qnt 2`, Y1 and
Y2 `BIG LoPRIOR`, Y3 `Lo 20`. All value-weighted.

**Costs are set at about today's level for every year,** because the question is whether an idea would pay someone now. They were far higher before 1975,
so the **break-even cost** is reported for each rule. For Y1, so is a version charging 1.0% a month to 1975-04, 0.4% to 2001-03 and 0.1% since.

**Some second tests are stand-ins, not copies:** IVW and IVE sort on several measures, USMV balances its risk, IWM includes tiny companies, PKW needs a 5% fall
in shares, and countries aren't industries.

## What still can't be tested here, and why

- **Analyst forecasts and their changes:** no free history as it stood at the time.
- **Judgement:** reading filings, management, competition, fair-value models. A rule can't stand in for a person, and a person can't un-know
  how 2016 to 2022 turned out.
- **Chart patterns** such as head and shoulders, and candlesticks: no single agreed definition, so choosing one would be a trial of its own.
- **News, sentiment and order flow:** no free history.
- **Single-company options, weekly options and other strikes:** need paid quotes.

## How each is judged

Round 15's plan sets the order of the verdicts and the three questions; they apply unchanged.

- **Does it beat its market?** p at most **0.025 / 75 = 0.00033** (51 tries so far and these 24), the 95% range above zero, also with blocks
  twice as long, a worst drop within 5 points of the market's, and the second test's average ahead as well. Monthly, 3-month blocks,
  1,000,000 draws, seed 20261211.
- **Does it complement its market?** Worst drop at most two thirds of the market's and Sharpe at least the market's, with the second test's Sharpe
  at least its market's. Then question 3: is it better than simply owning less of the index?
- Y11 also takes the harsher of real endings and a flat 30% loss. Y11, Z3 and Z4 have no second test, so they rest on one.
- A verdict that changes when costs go to zero is marked **"depends on costs"**.

Also reported, never used for verdicts: growth beside the market's; costs at zero and doubled; X1 to X7, X9, Y1 to Y3 from 1990 on where the main test starts
earlier; and Z2 beside the plain 10-month rule over the same months.

## How unseen this is

Not very. Nearly all of these are famous, and most were found in this same US data, so a good US result before publication proves little. That
is why the second test is another group of markets, a real fund, or the years since publication. The US and foreign markets' own
returns were used in rounds 13, 14 and 16, value abroad inside round 14's mix, and the industries, yield, accrual, issuance, reversal and
variance groups not at all. Only dates and column names were looked at before writing this.

## What we expect

Value, earnings yield, dividends, accruals and shrinking share counts ahead before publication and about level since. Growth
behind abroad, ahead in the US fund. One-month losers eaten by costs. The golden cross close to the 10-month rule: smaller falls,
similar Sharpe. MACD, Bollinger and turn-of-the-month behind, being in T-bills most of the time. X8 badly behind since 1990, having been out of the market.
Z1 uncorrelated but small after 3%. Z3 and Z4 like W1. The likeliest to do a job beside an index fund are Y4, Y5, Y8 and Z2.

## Limits known in advance

- French's groups are paper portfolios. Yearly costs here are round guesses, too kind before about 1975.
- One-month losers also gain from prices bouncing between bid and ask, which no real buyer collects.
- The whole-market rules share the same few crashes, so five of them passing wouldn't be five separate findings.
- Today's files include later corrections that weren't known at the time. Taxes aren't counted; Y1, Y6, Y7, Y10 and Y11 would suffer most.

## Before the run

1. Tests first, on made-up series worked out by hand: each signal, the day it is traded, its costs, and the cut at 2022-12.
2. Data checks, recorded here before the run: no missing month inside any test, no -99.99, starts as listed, daily returns compounding to the
   monthly ones, and Y11's endings against later prices.
3. One scoring run; a marker file refuses a second.
4. An independent recomputation from the same inputs, given this plan and no results.

## What the checks found (2026-12-13, before any result)

- **Z4 is stopped.** Cboe's collar file loses 19.8% on 2009-10-16, when SPY fell 0.7%, and never gets it back, which a collar can't do. It also
  lacks 43 days, three of them month ends, and no second free copy exists. It isn't scored and isn't replaced; it still counts among the 75 tries.
- Every other series is complete and starts as listed. Daily market returns compound to the monthly files within 0.40% in any month at home and 0.14%
  abroad (middle gap 0.04%, from rounding to two decimals). The whole-market rules are judged against the daily file.
- BXM lacks 2018-12-03, 2019-07-05 and 2020-10-16; the next day's return covers each.
- **Y11** first buys on 2016-05-02: 80 month ends, 50 companies each. Its 18 odd price moves are real news, splits, or spin-offs already adjusted.
  Seventeen holdings stopped trading, every one a takeover. Time Warner Cable had been booked as a failure, because the deal's filings sit under another
  company number; it pays its last price. The flat 30% version still charges all of them.
- Left open above, fixed now: volatility in Y4 is the sample standard deviation; in Y7 the rule stays in until a close at or above the middle.

---

Results go below this line after the run.

## Results (scored once, 2026-12-13)

**None of the 23 rules beats its market. Two pass as something to hold beside it, and neither kept doing that in the US after 1990.**

| Rule | Grew: rule / market | Gap a year (95% range) | p, the worse of two | Worst drop | Sharpe | Second test's gap | Beats? | Complements? |
|---|---|---|---|---|---|---|---|---|
| X1 Growth companies | 3.5% / 5.2% | −1.5 (−3.4 to +0.3) | 0.94511 | 65% / 56% | 0.15 / 0.24 | −0.3 (−2.4 to +1.7) | inconclusive | doesn't |
| X2 Value companies | 5.8% / 5.2% | +0.9 (−1.2 to +3.0) | 0.21283 | 60% / 56% | 0.27 / 0.24 | −0.0 (−2.2 to +2.2) | inconclusive | doesn't |
| X3 High dividend yield | 10.8% / 9.8% | +1.1 (−0.9 to +3.1) | 0.15230 | 88% / 84% | 0.45 / 0.43 | −0.5 (−3.3 to +2.4) | inconclusive | doesn't |
| X4 Cheap against earnings | 14.6% / 10.9% | +3.5 (+1.7 to +5.3) | 0.00022 | 56% / 50% | 0.68 / 0.50 | +1.7 (−0.6 to +4.1) | inconclusive | doesn't |
| X5 Slow expanders | 5.2% / 5.2% | −0.0 (−1.5 to +1.4) | 0.51225 | 50% / 56% | 0.24 / 0.24 | +1.0 (−1.5 to +3.7) | inconclusive | doesn't |
| X6 Profits backed by cash | 11.8% / 10.2% | +1.9 (+0.3 to +3.4) | 0.00926 | 55% / 50% | 0.48 / 0.43 | +1.4 (−1.0 to +3.8) | inconclusive | doesn't |
| X7 Companies shrinking their share count | 12.4% / 10.2% | +1.8 (+0.6 to +3.1) | 0.00142 | 49% / 50% | 0.57 / 0.43 | +0.9 (−2.0 to +3.9) | inconclusive | doesn't |
| X8 The whole market, only when it's cheap | 7.1% / 9.8% | −3.4 (−6.0 to −0.6) | 0.99127 | 67% / 84% | 0.35 / 0.43 | −7.6 (−12.7 to −2.1) | fail | doesn't |
| X9 Small companies, without the tiniest | 11.4% / 9.9% | +2.9 (+0.3 to +5.8) | 0.01507 | 88% / 84% | 0.41 / 0.43 | +1.7 (−2.2 to +5.6) | inconclusive | doesn't |
| Y1 Last month's losers | 9.2% / 9.9% | +0.0 (−1.6 to +1.7) | 0.47809 | 85% / 84% | 0.37 / 0.43 | −1.5 (−4.3 to +1.2) | inconclusive | doesn't |
| Y2 Five-year losers | 12.0% / 10.2% | +2.6 (+0.3 to +5.3) | 0.01569 | 71% / 71% | 0.46 / 0.45 | +2.0 (−1.0 to +5.2) | inconclusive | doesn't |
| Y3 The calmest fifth of companies | 10.6% / 10.2% | −0.2 (−2.0 to +1.7) | 0.57295 | 43% / 50% | 0.53 / 0.43 | −1.2 (−4.8 to +2.4) | inconclusive | doesn't |
| Y4 Hold less when the market is jumpy | 9.0% / 9.5% | −1.3 (−3.2 to +0.4) | 0.93748 | 56% / 84% | 0.49 / 0.42 | −1.1 (−3.0 to +0.8) | inconclusive | unclear |
| Y5 Golden cross | 8.6% / 9.7% | −2.0 (−5.0 to +0.9) | 0.91196 | 62% / 84% | 0.47 / 0.43 | −1.5 (−5.9 to +2.9) | inconclusive | doesn't |
| Y6 MACD | 6.6% / 9.7% | −3.8 (−6.4 to −1.2) | 0.99748 | 41% / 84% | 0.33 / 0.43 | −3.9 (−7.8 to +0.1) | fail | unclear |
| Y7 Bollinger dip | 3.0% / 9.7% | −7.5 (−10.8 to −4.4) | 1.00000 | 68% / 84% | 0.04 / 0.43 | −4.3 (−9.3 to +0.7) | fail | doesn't |
| Y8 Breadth: most groups rising | 8.1% / 9.7% | −2.4 (−5.3 to +0.5) | 0.95072 | 47% / 84% | 0.44 / 0.43 | −1.0 (−5.2 to +3.4) | inconclusive | does its job |
| Y9 November to April only | 8.4% / 9.8% | −2.3 (−5.2 to +0.5) | 0.95458 | 57% / 84% | 0.47 / 0.43 | +0.8 (−3.4 to +5.2) | inconclusive | doesn't |
| Y10 The turn of the month | 8.1% / 9.7% | −2.9 (−6.4 to +0.5) | 0.95639 | 23% / 84% | 0.69 / 0.43 | −1.8 (−7.0 to +3.5) | inconclusive | does its job |
| Y11 Volume surge | 6.5% / 11.6% | −4.6 (−9.7 to +0.3) | 0.97912 | 26% / 24% | 0.40 / 0.69 | none | fail | doesn't |
| Z1 Own the strong, bet against the weak | 3.8% / 5.5% | −3.0 (−9.7 to +3.9) | 0.80320 | 17% / 56% | 0.35 / 0.27 | −7.6 (−14.7 to −0.3) | inconclusive | unclear |
| Z2 Leave only when dear and falling | 10.4% / 9.7% | +0.3 (−1.4 to +2.0) | 0.37780 | 75% / 84% | 0.49 / 0.43 | −0.7 (−4.2 to +3.2) | inconclusive | doesn't |
| Z3 Covered calls | 4.7% / 8.4% | −4.0 (−7.0 to −0.8) | 0.99351 | 36% / 51% | 0.36 / 0.53 | none | fail | doesn't |

**Five ranges sit above zero: X4, X6, X7, X9 and Y2. None passes.**

- **X4, cheap against earnings, came closest.** It is the only rule of the 75 whose p clears the bar (0.00022 against 0.00033). It fails on the fall: 56.1%
  against the market's 50.3%, 5.8 points deeper where the plan allows 5. Its edge has also shrunk: +1.8 points a year since 1990 (−1.1 to +4.9).
- X7, X6, X9 and Y2 miss the p bar, by 4 to 47 times. Since 1990 each is still ahead on average (+0.8 to +2.4) with a range that includes zero.
- In the second tests, no rule's range sits above zero. The edges that show up over 60 to 96 years are mostly old.
- X4 and X7 also beat the market's Sharpe ratio over the whole record, by 0.18 (+0.04 to +0.33) and 0.15 (+0.06 to +0.24). So does Y10, by 0.26 (+0.05 to +0.46).
  No second test's range does.
- X7 is marked "depends on costs": with none at all it would pass.

**Reliably worse than the market:** X8 (only when cheap), Y6 (MACD), Y7 (Bollinger) and Z3 (covered calls) on their whole range, and Y11 (volume surges) when every ending loses
30%. All 17 of Y11's endings were takeovers, so the real-endings figure, −4.6 (−9.7 to +0.3), is the fairer one; the harsher verdict stands as planned. It depends on costs.

**Beside an index fund.** Y8 (most industries rising) and Y10 (turn of the month) pass at home and abroad, and beat simply owning less of the index. Y4 passes at home and misses
abroad by a hair (Sharpe 0.32 against 0.33). Z1 passes abroad and fails in the US.

**A look that wasn't planned, after seeing this** (`--after`, `docs/stock-round18-after.json`): Y8, Y10 and the plain 10-month rule in the US from 1990 to 2022.

| Rule | Grew: rule / market | Worst drop | Sharpe | Complements? |
|---|---|---|---|---|
| Y8 most industries rising | 6.6% / 9.8% | 45% / 50% | 0.40 / 0.53 | doesn't |
| Y10 turn of the month | 4.9% / 9.8% | 18% / 50% | 0.35 / 0.53 | unclear |
| The plain 10-month rule | 9.0% / 9.8% | 19% / 50% | 0.61 / 0.53 | does its job |

So Y8 and Y10 rest on the years before 1990. Y10 also trades 23 times a year, every gain taxed as short-term outside a retirement account.
The plain 10-month rule is still the only one that has kept doing its job everywhere it was tried.

**Independent recomputation.** A separate program, given the plan, the inputs and no results, recomputed all 44 tests: average gaps within 0.03 points a year, growth within 0.04,
worst drops within 0.01 and Sharpe within 0.003. No verdict differs. It ran before the scoring finished, so neither side could have seen the other.

**Against what we expected.** Right: value, earnings yield, accruals and shrinking share counts ahead on the long record; MACD and Bollinger behind; X8 badly behind; Z3 like W1.
Wrong: costs didn't take one-month losers from a lead to a loss, they took it from +1.8 to level; the golden cross didn't pass as a complement; and Y10 passed.
