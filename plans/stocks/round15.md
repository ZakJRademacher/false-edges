# Research round 15: four standard options strategies, on Cboe's own indexes (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a trade.

## Why

Twelve of the seventeen options rules so far buy options on a price signal. Selling options, the strategy with the longest
published record, was never scored: round 4 stopped because the free pricing model paid the seller about 25% too much. Cboe
publishes free daily indexes of standard options strategies, worked out from real S&P 500 option prices. They answer most of
that question without a model. Zak asked for a broader mix on 2026-12-13.

## The four rules

All use one-month S&P 500 index options, renewed on the third Friday of each month and held to expiry. The strikes are Cboe's,
not ours, so nothing here is tuned.

| | Rule | Index | What it does |
|---|---|---|---|
| W1 | Sell puts | PUT | Sells an at-the-money put each month, with the full cash set aside in T-bills |
| W2 | Iron condor | CNDR | Sells a 0.20-delta put and call, buys a 0.05-delta put and call. Cash is ten times the most it can lose |
| W3 | Shares plus insurance | PPUT | Holds the S&P 500 and buys a put 5% below the market each month |
| W4 | Sell puts in uptrends only | PUT or T-bills | W1 while SPY is above its average, T-bills otherwise |

**W4's signal.** Cboe sells the new put before noon on the renewal day, so that day's close can't be used to decide. The signal is
taken at the close of **the trading day before** each renewal day: is SPY, with dividends reinvested, above the average of its last 10
such closes, this one included? Any switch is made at the renewal day's close: from then until the next renewal day's close W4 earns
PUT's daily returns, or the 13-week T-bill rate. Round 6's trend rule on a different calendar. Cboe's file gives one value a day, so
a switch can't be priced at the moment of renewal; W4 therefore holds or misses the new put for the few hours to that close.

**Renewal days** are the third Friday of each month, or the trading day before if the market is closed that Friday.

**Not tested, as near-repeats:** covered calls (nearly the same bet as W1) and collars (W3 plus a covered call).

## Data

- **PUT:** Yahoo's `^PUT` from 1996-08-02 to 2006-12; Cboe's file from 2007-01, where it becomes complete. Cboe's file has only
  scattered single days before that.
- **CNDR and PPUT:** Cboe's files, which have every day.
- **SPY** with dividends, from Yahoo (first day 1993-01-29). **T-bills:** 13-week rate (`^IRX`).
- Everything after **2022-12-30 is cut before it is saved or scored**, so the sealed years stay sealed.

Only dates, row counts, missing days and zero-or-less prices were looked at before writing this. No return was computed.

**Checks on the data, before any result is computed.** A failed check stops that rule until it is explained in writing:

1. Yahoo and Cboe agree on PUT's daily return in 2007-2022: middle gap under 0.01%, none over 0.10%.
2. Each scattered Cboe value from 1996-08 to 2006 is within 0.10% of Yahoo's on that day. If not, W1 and W4 start in 2007-01.
3. No trading day on SPY's calendar is missing; no daily move over 25%.

**What the checks found (2026-12-13, before any result).** All three failed as written. Explained, and the rules go ahead:

- **Check 1:** the middle gap is zero, but Yahoo has wrong closes on scattered days that correct themselves the next day (worst:
  2020-03-13, 2,050 against Cboe's 1,658). Cboe's own file is used from 2007, so this matters only for 1996-2006. Results are monthly,
  and at all 191 month-ends in 2007-2022 the two agree within 0.21% (within 0.1% at all 72 up to 2012).
- **Check 2 could not work:** Cboe's scattered early values are the very days Yahoo lacks. The four inside the period sit in line with
  Yahoo's days either side, so they fill those gaps. 1996-2006 can't be checked directly; the after-launch verdict doesn't use it.
- **Check 3:** PUT lacks 1997-01-31; CNDR and PPUT lack that day and 2018-12-03, 2019-07-05 and 2020-10-16. Such a day counts as no change
  and the next day's return covers both. 1997-01-31 is a month-end, so that day's move falls in February.

## Costs

| | What Cboe's price already includes | Charged on top, each month |
|---|---|---|
| W1, W4 | The average price of real trades | 0.03% |
| W2 | The midpoint between bid and ask, so no cost at all | 0.22% |
| W3 | The average price of real trades | 0.03% |

W4 pays the monthly charge only in months it holds the put, and 0.05% per switch. On our own quotes of 2026-12-10 half the
bid-ask gap on a one-month QQQ option was about 0.014% of the index; 0.03% is an allowance for wider gaps in earlier years, not a measurement of them. W2 trades four options, at 0.02%
each. Its cash is ten times the wider of its two strike gaps, so each option covers about 2.0 times its own value in index when
volatility is 20%, and 2.7 times at 15% (standard option formula, worked out twice separately). The charge uses the higher one:
4 x 0.02% x 2.7 = 0.22%. If Cboe counts the premium as reducing the largest loss it could reach 0.28%. Cboe's file doesn't give the
strikes, so **the cost at which each verdict would change is reported too**.

## Periods

| | Main period | After Cboe launched the index |
|---|---|---|
| W1, W4 | 1996-10 to 2022-12 (315 months) | 2007-07 to 2022-12 (186) |
| W2, W3 | 1993-02 to 2022-12 (359 months) | 2015-09 to 2022-12 (88) |

Values before a launch date are Cboe's own back-test, and an index is more likely to be launched when its back-test looks
good. So the later column counts in the verdict.

## How each is judged

Monthly, against SPY over the same months.

**1. Does it complement an index fund?** (the main question) Round 6's test, with one addition:

- *Does its job:* over the main period the worst drop is at most two thirds of SPY's and the Sharpe ratio at least SPY's, **and
  after launch the Sharpe ratio is still at least SPY's**.
- *Doesn't:* worst drop above two thirds of SPY's over the main period, or the 95% range of the Sharpe gap entirely below zero.
- *Unclear:* anything else.

"Better return for the risk" is said only if the Sharpe gap's 95% range is above zero (12-month blocks).

**2. Does it beat SPY?** p at most **0.025 / 51 = 0.00049**, the 95% range above zero, a worst drop within 5 points of SPY's, and
an average ahead of SPY's after launch as well (3-month blocks; a pass must also hold with blocks twice as long). Fifty-one counts all 34 rules tried so far on options and
shares, the 7 reruns, and the 10 rules in rounds 15 to 17, whether or not all ten are run. 1,000,000 draws, because 10,000 would leave about five draws to
measure a p that small; seed 20261211.

**Order of the verdicts, the same in rounds 15 to 17.** *Fail:* the whole 95% range is below zero in the main test. *Pass:* every condition is
met. *Inconclusive:* anything else. The after-launch results and second tests overlap the main ones, so they are not extra proof: they
can turn a pass into inconclusive, and nothing else.

**3. Is it worth holding beside an index fund?** Asked only of a rule that does its job, because holding plain cash also makes falls
smaller. Half the rule and half SPY is compared with a mix of SPY and T-bills that has the same sensitivity to SPY. *Yes* needs at least
equal growth and a worst drop no deeper. Otherwise the report says **"smaller falls, but owning less of the index does as well"**. Also
the same in rounds 15 to 17.

A verdict that changes when costs go from zero to the charge above is reported as **"depends on costs"**, whatever it says.

## Also reported, never used for the verdicts

- **Growth a year beside SPY's**, over the months really scored.
- **Is it just owning less?** Each rule against a mix of SPY and T-bills with the same sensitivity to SPY, with a 95% range. If
  selling puts or buying insurance does no better than that mix, the options added nothing.
- **How it loses:** its worst month, and its return in SPY's ten worst months. Sellers lose rarely and heavily, which a Sharpe
  ratio hides.
- **W4 against the trend rule on SPY**, with the same signals and switching days: if plain trend-following does as well, the puts added nothing.
- **How alike the four are:** the correlation of their monthly returns with SPY, with each other and with the trend rule.
- Costs at zero and doubled; W4 switching one day later; blocks half and twice as long; W1 without 2008; the daily worst drop beside the monthly one.

## How unseen this is

Not very, and that limits what it can prove. These indexes are well known, and published studies report that put selling kept up
with the S&P 500 with smaller swings until about 2010, then lagged. I know that history in outline. What is new is our own
scoring with costs, the same bar as every other rule, and the after-launch condition. No return from these files has been
computed in this project.

## What we expect

- **W1:** well behind SPY's growth, a similar Sharpe ratio, a worst drop close to the two-thirds line.
- **W2:** small returns, weak after costs. The most likely to depend on the cost assumption.
- **W3:** smaller falls, but a Sharpe ratio below SPY's, because insurance costs more than it pays back on average.
- **W4:** the smallest falls, with most of the credit due to the trend rule. None should beat SPY.

## Limits known in advance

- Fixed monthly S&P 500 rules only. This says nothing about options on single companies, weekly options or other strikes.
- An index isn't an account. Early exercise, margin calls and taxes are not counted.
- One SPY contract covers 100 shares, so W1 ties up tens of thousands of dollars at today's prices.
- The main period holds three deep falls. A seller's results rest on very few events.

## Before the run

1. Tests first, on made-up series with answers worked out by hand: the renewal calendar including holidays, W4's switch, costs,
   the cut at 2022-12-30, and the break-even cost.
2. Data checks, recorded in this file before the run.
3. One scoring run; a marker file refuses a second.
4. An independent recomputation from the same raw files, given this plan and no results.

---

# Results (one run, 2026-12-13)

*Date corrected: this heading first said 2026-12-12. The run marker reads 2026-12-13 02:58, after the plan and the checks.*

**None of the four beats SPY, and none clearly complements it.**

| | Months | Grew a year (SPY) | Average gap a year, 95% range | p | Worst drop (SPY) | Sharpe (SPY) | After launch, Sharpe (SPY) | Beats SPY? | Complements? |
|---|---|---|---|---|---|---|---|---|---|
| W1 sell a put every month | 315 | 7.4% (8.7%) | -1.8 (-4.9 to +1.2) | 0.88 | 33% (51%) | 0.53 (0.49) | 0.44 (0.53) | inconclusive | unclear |
| W2 iron condor | 359 | 1.4% (9.5%) | -8.6 (-13.7 to -3.5) | 1.00 | 41% (51%) | -0.09 (0.54) | -0.69 (0.69) | fail | doesn't |
| W3 shares plus insurance | 359 | 6.4% (9.5%) | -3.3 (-5.7 to -0.6) | 0.99 | 39% (51%) | 0.39 (0.54) | 0.66 (0.69) | fail | doesn't |
| W4 sell puts in uptrends only | 315 | 6.1% (8.7%) | -3.3 (-8.1 to +1.7) | 0.91 | 26% (51%) | 0.51 (0.49) | 0.28 (0.53) | inconclusive | unclear |

- **Selling puts (W1, W4) looked like a complement only before the index was published.** Over the full record both fell less than SPY with a
  slightly better Sharpe ratio. After launch both Sharpe ratios are below SPY's, which the plan said turns a "does its job" into "unclear".
- **W2 depends on costs**: at no cost it grows 4.1% a year with a 19% worst drop, and is still a fail against SPY.
- Combining put selling with the trend rule did not help either: W4 earned 0.9 points a year less than the plain trend rule (-3.4 to +1.6).
- Monthly correlation with SPY: W1 0.85, W2 0.30, W3 0.89, W4 0.58. W2 moves least with SPY but earns nothing above T-bills.

## Independent check

A separate program rebuilt W1 to W4 from the raw inputs and the plan, without seeing any result. Growth agrees within 0.01 points a year on
every test, average gaps within 0.01, Sharpe ratios to two decimals; the largest difference in a worst drop is under 0.01 points. No verdict changes.
