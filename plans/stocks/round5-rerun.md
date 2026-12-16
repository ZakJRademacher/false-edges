# Stock research, round 5 rerun: deep value on the rebuilt company list (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Round 5 (`plans/stocks/round5.md`) was run on a company list missing about 40% of dead companies, and said in
advance that the rule must be **rerun unchanged** once the list was fixed. Its result was -2.5% a year against SPY
(-16.8% to +10.6%), inconclusive, with a worst drop of 57.0% against 23.9%. This is that rerun. Zak asked for it on
2026-12-12.

## The rule does not change

Rule F: after each quarter end, at the next open, hold the 25 cheapest companies on enterprise value / trailing
operating profit, equally weighted, from companies above $5 with a median of at least $10M traded a day. Same
years (2016-01-01 to 2022-12-30), same costs, same -30% when a listing ends, same scoring.

## What does change: the data, all decided before running

1. **Company list:** `universe2.json` (6,210 companies, 1,624 of them gone by the end) in place of `universe.json` (5,192, 889
   gone). Large dead companies are now 78% covered, not 52%. Still missing for lack of any price history:
   Chesapeake and the old Hertz among others, both the kind of company this rule buys, so the result is still
   somewhat kind.
2. **Filler bars dropped** (already in the shared price reader since round 7's rebuild): dead holdings now really end.
3. **Ticker changes keep their value**, not their share count (the DDR to SITC fault the independent check found in round 5).
4. **SPY starts on the rule's first day** (the shared scorer's fix from round 10).
5. **Share counts are carried through splits.** Round 12 showed that a count dated before a split, multiplied by a price
   after it, makes a company look far too cheap, which is exactly what this rule looks for. The count is
   multiplied by any split between its date and the trading day, read from Alpaca's split-adjusted prices.
6. **Share counts must be believable:** a cover-page count outside 0.5 to 2 times the diluted average count (after the split
   step) is treated as missing, round 12's check.
7. **False price jumps are corrected by hand before any return is computed.** For every stock picked, each overnight move
   where the adjusted price moved more than 30%, or the adjustment changed by more than 12%, is listed and checked. A
   proven fault is corrected in a table in the code with its reason. Real moves are left alone.

Faults 5 to 7 can only be looked for with the picks in hand, so the picks are made and audited first. Returns are
computed afterwards, once.

## Scoring and bar

As round 5: monthly returns minus SPY's, block bootstrap (10,000 draws, seed 20261211, 3-month blocks), 95% range,
one-sided p; worst drop within 5 points of SPY's. Seventeen rules have now been tried, and this is a second look at
one of them on the same years, so it is counted as another try: **p at most 0.025 / 18 = 0.0014**.

Also reported, as in every round since round 6: the complement test (worst drop at most two thirds of SPY's and a
Sharpe ratio at least SPY's). And the monthly difference against VTV, as in round 5.

## How much each change matters (never used for the verdict)

- the new list with round 5's other handling (changes 3, 5, 6 and 7 off);
- the old list with every fix.

## Exploratory (never used for the verdict)

Round 5's own list, unchanged: cheapest on book value; quality-checked value; held a year; costs doubled; endings at
-100% and 0%; without dead companies. One addition: real endings, where a listing that ends within a year after a deal
filing (round 12's lookup) pays its last price and any other ending loses 30%.

## What we expect

About the same or a little worse than -2.5%: more dead companies can be bought, but most large companies that
disappear are taken over, not bankrupt. A pass would be surprising.

## What the pick audit found (2026-12-12, before any return was computed)

Every overnight move over 30% or adjustment change over 12% in a stock any version would hold (48 of them), every
ticker change while held, every pick whose share count the fixes touched, and every picked company's name against
its ticker were checked. Settled before scoring:

- **Phantom splits.** Alpaca records some spin-offs as splits (EBS 2016-08-01 in round 12). A split now only counts when the
  traded price moved more like a split than like no split.
- **Four false price jumps corrected** (the code gives the sums): CYH 2016-05-02 (showed -79%, really about +2% with the Quorum shares
  it handed out), DDR 2018-07-02 (showed -92%, really about +1% with the Retail Value shares), MAC 2020-04-21 (showed +29%,
  really about 0% with its $0.50 dividend), ETP 2017-05-01 (showed -33%, really about +1%: holders got 1.5 new units).
  The other 44 are real moves, proper reverse splits or properly adjusted spin-offs and dividends.
- **Nine companies matched to another company's shares, left out:** Fidelity & Guaranty Life (priced as HRG), Broadview (BVN), BBVA USA
  Bancshares (BBVA), Wisconsin Public Service (WPS), Cenveo (CEN), Capital Properties (B), Enbridge Energy Management (EEM), Black Hills
  Power (BHP), Star Operating (STAR). The company list itself is not changed. The independent check of round 12 named
  four of these. Only names that were picked, or stood out on trading volume, were looked at; others may remain.
- **Impossible share counts:** DXC (2017-06), Fox (2019-03), Iovance and Land Newco (2021-09) had a count near zero, from
  before they were real companies or by mistake. A count that makes the company worth less than two days' trading is now treated
  as missing.
- **Left as they are, because the rule as written does it:** Brookfield Property REIT (2019-03) and Plains GP (2020-03) look too
  cheap because their listed shares are only part of the ownership. One pick each.

---

Results go below this line after the run.


## Results (scored once, 2026-12-12; 2016-04-01 to 2022-12-30)

Full output: `docs/stock-round5-rerun.json`. Checked independently; see below.

| | First run (incomplete list) | Rerun |
|---|---|---|
| Minus SPY per year | -2.5% (-16.8% to +10.6%), p 0.63 | **-1.0%** (-14.8% to +11.7%), p 0.55 (bar 0.0014) |
| Minus VTV (large-value fund) | -2.0% | -0.5% (-14.0% to +12.6%) |
| Per year, before / after tax | 4.3% / 2.3% | 5.9% / 3.6% vs SPY 11.1% / 10.9% |
| Worst drop | 57.0% | **54.7%** vs SPY 23.9% (limit not met) |
| CAPM alpha, beta | -11.3%, 1.72 | -9.9%, 1.72 |
| Sharpe | not reported | 0.31 vs SPY 0.69 (gap -0.37, -0.83 to -0.01) |
| **Beats SPY?** | inconclusive | **inconclusive** |
| **Complements SPY?** | not asked | **doesn't** |

675 picks, 65 of them companies gone by the end. None ended while held: near its end a takeover target is no
longer cheap, and a failing company no longer has an operating profit, so both leave the list first. The -100% and 0%
settings therefore change nothing.

**How much each change matters:**

| | Minus SPY per year | Worst drop |
|---|---|---|
| Old list, round 5's handling (repeats the first run exactly) | -2.5% | 57.0% |
| New list, round 5's handling | -2.9% | 56.9% |
| Old list, every fix | -1.3% | 55.0% |
| New list, every fix (the rerun) | -1.0% | 54.7% |

The old list's "every fix" version still has companies priced as another that only that list would pick (TEP, for one).

**Exploratory:** cheapest on book value +5.4% (-16.2% to +27.1%), worst drop 69.9%; quality-checked value -0.9%; held a year -5.2%; costs
doubled -1.7%; without dead companies -1.6%; real endings -1.0%.

**Reading.** The answer did not change. The missing dead companies, the reason for this rerun, made almost no difference;
the data faults did, about one to two points a year. On the new list, measured one at a time afterwards: correcting prices takes
-2.9% to -1.8% (DDR, whose spin-off and ticker change both showed as crashes; CYH was never held by rule F then), and
leaving out the 24 wrong picks takes it to -1.0%. Deep value still
trailed SPY and roughly matched a large-value index fund, with a fall more than twice SPY's. The expectation written
beforehand (the same or a little worse) was wrong on direction: the faults had been hurting the rule, not flattering it.

**Independent check (a separate program, its own implementation, 2026-12-12):** the same 675 picks: -1.08% a year (-14.9% to +11.6%), p 0.55; -0.61% against
VTV; worst drop 54.6%; beta 1.72; Sharpe 0.31 against 0.69; no ending while held. Book value +5.3%, held a year -5.1%. Same verdicts. It worked
out the four price corrections itself; only DDR touched the main rule (0.6 points a year). Of 20 picks re-worked from SEC's raw files, all
20 matched within 5%; across all 675 one did not (Citi Trends, June 2022, where this code read January's cash), and it stays among the
25 cheapest either way. Replacing the two companies that look cheap only because part of their ownership is listed (Brookfield Property REIT, Plains GP)
would add 0.65 points.
