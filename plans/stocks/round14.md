# Stock research, round 14: does the trend exit hold up on data not used yet? (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a fund.

## Why

Rounds 6 and 13 found that holding shares only while the market is above its 10-month average, and T-bills
otherwise, cut the worst falls by more than half. All of that came from 1994-2022 and mostly from US shares, and
round 13's version was picked after seeing related results from those years. Zak said yes on 2026-12-12 to testing
it on countries and years not used yet.

## The rule (unchanged from rounds 6 and 13)

At each month end, if the market's level with dividends reinvested is above the average of its last 10 month-end
levels (this one included), hold it for the next month; otherwise earn US one-month T-bills. 0.05% per switch.
Nothing is tuned.

## Data

Ken French's data library, monthly. Months after 2022-12 are cut before anything is saved or scored, so the sealed
years stay sealed. Only dates, column names and missing-value counts were looked at before writing this.

- **Countries:** value-weighted market returns in US dollars, dividends included, for all 21 countries in the
  library's international file, most from 1975-01. Malaysia is included for the years it has (1994-2001).
- **US:** the whole US market and one-month T-bills from 1926-07.
- **Developed ex US:** the market from 1990-07, and big-company value, momentum (from 1990-11) and quality portfolios.

## The three tests

**Q1. Foreign countries (the main test).** Each country follows the rule on its own market, in equal parts, reset
monthly. A country joins in the first month after it has 10 month ends. Compared with the same countries in the
same months, simply held. 1975-11 to 2022-12.

**Q2. US before 1994.** The rule on the whole US market, compared with the market held. 1927-05 to 1993-12.

**R. The factor mix with the trend exit, outside the US.** Round 13's big-company mix (value, momentum, quality, one
third each, 0.40% a year off), held only while the developed ex-US market is above its own 10-month average.
Compared with that market. 1991-05 to 2022-12.

## How each is judged

- **Q1, Q2 and R, does it complement the market?** Round 6's test, unchanged. *Does its job:* worst drop at most two
  thirds of the market's, and Sharpe at least the market's. *Doesn't:* worst drop above two thirds, or the 95% range of
  the Sharpe gap entirely below zero. *Unclear:* anything else. (12-month blocks, 10,000 draws, seed 20261211.)
- **A stronger claim:** "better return for the risk" is said only where the Sharpe gap's 95% range is above zero.
- **R, does it beat the market?** Fourteenth rule tried: p at most 0.025 / 14 = 0.0018, the 95% range above zero, and a
  worst drop within 5 points of the market's.

**Overall, for the trend exit:** *confirmed* if Q1 and Q2 both do their job; *partly* if only one does; *not
confirmed* if neither does. R doesn't count towards this.

## Exploratory (never used for the verdicts)

- **Q1:** how many countries pass on their own; 2007-06 on (after the rule was published); 1975-1993 and 1994 on.
- **Q2:** 1940-1993 (without the Great Depression).
- **Q1 and Q2:** acting one month late; costs of 0.50% per switch; 6, 8 and 12 month averages.
- **R:** the developed ex-US market with the exit but no factors; the mix without the exit; and the US version for
  1964-1993.

## How unseen this is

No return from these files for these countries or years has been scored here, with three exceptions: round 13
reported the US market and factor mix held from 1963 (without the exit), and round 13's rule P ran the trend rule
on one foreign fund (EFA) from 2006. The rule itself is not new to the world. Its author published it in 2007 using
US data that goes back past 1926, and trend rules are widely known to have avoided much of 1929-32. So **Q2 is the weaker
evidence**, and Q1 after 2007 is the cleanest.

## What we expect

Q2 should pass easily because of the 1930s. Q1 should cut the worst fall by a third to a half, at a similar or
slightly lower return. Countries fall together in a crash but not in step, so the equal mix may help less than one
market does. R should pass the complement test and miss the strict p bar.

## Limits known in advance

The rule trades at the same month-end close that gives the signal (the one-month-late run bounds this). Cheap funds
for these countries did not exist for most of these years, 0.05% is far below real costs before the 1990s, and
taxes, including foreign tax on dividends, are not counted.

---

Results go below this line after the run.

## Results (run once, 2026-12-12)

Full output: `docs/stock-round14.json`. Each cell shows the rule, then the same market simply held.

| | Q1: 21 foreign countries | Q2: US before 1994 | R: foreign factor mix with the exit |
|---|---|---|---|
| Months | 1975-11 to 2022-12 (566) | 1927-05 to 1993-12 (800) | 1991-05 to 2022-12 (380) |
| Per year | 11.0% (11.2%) | 9.5% (10.0%) | 6.2% (5.6%) |
| Worst drop | **21.3%** (60.3%) | **43.0%** (83.7%) | **26.0%** (55.9%) |
| Sharpe | 0.64 (0.47) | 0.48 (0.40) | 0.38 (0.27) |
| Sharpe gap, 95% range | +0.17 (-0.02 to +0.39) | +0.08 (-0.13 to +0.32) | +0.10 (-0.17 to +0.39) |
| Half rule, half market: worst drop | 40.7% | 62.4% | 39.7% |
| **Complements the market?** | **does its job** | **does its job** | **does its job** |
| **Beats the market?** | - | - | **inconclusive**: -0.1% a year (-4.3% to +4.5%), p 0.51 |

**Overall: the trend exit is confirmed** by the rule set before the run. The stronger claim, a better return for the
risk, is **not** shown: no range clears zero.

**What it does and doesn't do:**

- **It protects in long, deep bear markets, and not otherwise.** In 1975-1993, when the foreign mix never fell more than
  25%, the rule's worst fall was 21.3% and it made 1.3 points a year less. In the US from 1940 to 1993 the worst fall
  was 26.7% against 46.5%, for 1.5 points a year less and the same Sharpe (0.53 against 0.54, "unclear"). So much of the
  confirmation rests on a few events: the 1930s for Q2, and 2008 for Q1.
- **After publication** (2007-06 on) it still worked abroad: 19.5% against 60.3%, 4.0% a year against 3.1%. That period
  contains 2008, which rounds 6 and 13 also saw through US shares and EFA, so it isn't fully separate evidence.
- **It isn't reliable in every country.** 15 of 21 pass alone. Austria, Australia, Belgium, Hong Kong and Italy fail
  on the size of the fall, and the UK is unclear.
- **The lookback hardly matters:** 6, 8 and 12 months all pass in both tests.
- **Acting a month late** still passes but costs about 1 point a year (Q1 fall 29.5%, Q2 fall 50.4%). At 0.50% a switch
  Q1 makes 10.2% and Q2 8.8%.
- **The factors still don't beat the market.** Outside the US the mix adds about 0.8 points a year to the filtered
  market (6.2% against 5.4%), with slightly bigger falls (26.0% against 24.9%).

**Correction to the plan:** it said the one-month-late run "bounds" the cost of trading at the signal's own close. It
doesn't; it only shows how sensitive the rule is to delay. Q1's monthly reset to equal parts isn't charged either.
Taxes are not counted anywhere.

**Independent check (a separate program, its own implementation from the raw files):** Q1 11.03% a year, 21.32%, Sharpe 0.64; Q2
9.48%, 43.00%, 0.48; R 6.19%, 26.04%, 0.38, excess -0.06%, p 0.51; 15 of 21 countries. All match.
