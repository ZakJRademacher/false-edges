# Stock research, round 3: reading the reports, and holding into earnings (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock: it reports what two fixed rules did.

## Why

Zak's idea is to analyse companies' financial reports and trade around earnings. Round 1 tested only its
simplest form (one number, earnings per share against a year earlier, traded days after the press release):
it trailed SPY. Round 3 tests two fuller forms, chosen by Zak on 2026-12-11:

- **Rule C** reads ten items of each quarterly report and trades the strongest reports at the moment the
  market sees them.
- **Rule D** ignores what the report says and holds stocks into their earnings date, where prices have
  historically drifted up.

## Unchanged from round 1 (`plans/stocks/round1.md`)

Companies, prices, the universe filter on the entry day ($5 close, $10M median dollar volume), costs by
dollar volume, delistings at -30% (bounds -100% and 0%), ticker changes followed, T-bill on idle cash, the
validation years 2016-01-01 to 2022-12-30 with every trade closed by then, and the coverage caveat (the
coverage check failed: no result can count as a pass until the data is fixed and the rules rerun unchanged).

Financial figures: SEC company facts as first filed, only figures filed before the trading day.

## Rule C: report score on release day

For each 10-Q or 10-K, on day `t` = the next trading day after its filing date, using only figures filed
before `t` ("now") and the same figures as known 365 days earlier ("a year ago"), with TTM = trailing
twelve months:

1. Revenue TTM grew on a year ago.
2. Revenue growth is speeding up: this growth is above the same growth as known 91 days earlier.
3. Gross margin TTM (gross profit / revenue) is above a year ago's.
4. Operating cash flow TTM is above zero.
5. Operating cash flow TTM is above net income TTM (profit backed by cash).
6. Receivables grew no faster than revenue (latest balance against a year ago).
7. Inventory grew no faster than revenue.
8. Shares outstanding grew no more than 2% on a year ago.
9. Long-term debt / total assets is no higher than a year ago.
10. Net income TTM is above zero.

An item whose figures are missing is left out. **Score** = share of the available items met; a report
needs at least 7 available items.

- **Release day only:** the filing must be on the day of, or the day after, an 8-K with item 2.02
  (earnings release), so the report's numbers are out when the market reacts.
- **Buy** at `t`'s open when the score is at or above the 90th percentile of release-day scores of tradeable
  reports filed in the previous 250 trading days (strictly before this filing; at least 100 of them).
- 20 slots of 5%; on a busy day highest score first, then lowest CIK; a full book skips the report; the same
  company is never held twice; never borrows. Hold 60 trading days, sell at the open.

## Rule D: hold into the earnings date

- **Expected date** = a company's earnings release (8-K item 2.02) from a year earlier + 364 days (same
  weekday). Releases within 20 days after another of the same company are not used (corrections,
  preliminary results). Known in advance: it uses only last year's date.
- **Buy** at the open 10 trading days before the expected date, if the stock is tradeable that day.
- **Sell** at the open two trading days after the first actual release dated on or after the entry day
  (holding through the reaction whether the release came before the open or after the close). If no
  release comes within 30 trading days of entry, sell at the 30th day's open.
- 20 slots of 5%; on a busy day the most traded stock (median dollar volume) first: cheapest to trade.

## Scoring (as round 1's rule A)

Weekly returns minus SPY's; block bootstrap of the mean excess (10,000 draws, seed 20261211, 13-week
blocks), 95% range, one-sided p, annualised x52. Holm across C and D at 2.5%. Worst drop no more than 5
points deeper than SPY's. Verdict words: **pass** (lower bound above zero, Holm met, drop limit met; here read
"pass on incomplete data"), **fail** (upper bound below zero), **inconclusive** (anything else). Also: CAPM
alpha and beta, per-year and after-tax returns, a 20% sleeve beside 80% SPY.

## Exploratory (reported, never used for the verdict)

1. Rule C on every report, not only release-day ones.
2. Rule C held 20 trading days.
3. Rule D entering 5 trading days before the expected date.
4. Both rules with costs doubled.
5. Both rules without any company that stopped trading more than a month before the window's end.
6. Both rules with the delisting loss at -100% and at 0%.

## What we expect

Published versions of the report score (Piotroski's F-score and its relatives) worked mostly in small,
cheap stocks before 2010; our universe is liquid stocks after 2016, so C most likely reads inconclusive. The
earnings-date drift is small (well under 1% per event) and rule D trades about every three weeks per slot,
so its costs matter: most likely inconclusive too. Free data has no analyst forecasts, so neither rule sees
the surprise the market prices.

## Data checks before the run

- The fuller company facts come from SEC again (same source, kept in `history/stocks/sec3`).
- Earnings release dates come from every company's SEC filing list (8-K item 2.02).
- Report how many reports have a score, how many are on release day, and how many expected dates matched an
  actual release within 30 trading days.

---

Results go below this line after the run.

## First run (2026-12-11; 2016-01-04 to 2022-12-30): superseded by a rerun, kept as it came out

Full output: `docs/stock-round3.json`.

| | Rule C, report score on release day | Rule D, holding into the earnings date |
|---|---|---|
| Excess over SPY per year | -5.3% (95% range -11.2% to +0.5%), p 0.96 | -7.8% (95% range -19.0% to +3.8%), p 0.91 |
| Worst drop vs SPY's | 35.4% vs 31.7% (limit met) | 49.5% vs 31.7% (limit not met) |
| Per year, before / after tax | 5.5% / 3.3% vs SPY 11.5% / 11.2% | 1.5% / -0.3% vs SPY 11.5% / 11.2% |
| Verdict words | inconclusive | inconclusive |

Data: 123,646 reports; 28,934 scored in tradeable stocks; 16,183 on release day; 511 rule C trades. Rule D:
96,967 expected dates, 88,866 (92%) met by a release within 30 trading days; 2,311 trades.

**An independent recompute** (from the written rules and an export of the inputs, without the code):
C -6.02% on 511 trades, D -8.46% on 2,311 trades. Same trade counts; returns 0.7 points lower, as in round 1.

**A data-handling fault found by that check.** It re-scored 25 reports from the raw SEC files: 16 matched.
The cause: when a company had used more than one SEC tag for an item (many moved revenue to a new tag with
the 2018 revenue standard), the lookup took the first tag in its list that had *any* figures, even if that
tag stopped years earlier. In 600 sampled release-day reports, 365 (61%) scored at least one item from
figures older than the report's own quarter (revenue 165, debt 136, operating cash flow 53). Rule C was
therefore not tested as written. The rules stay unchanged; the lookup is fixed and round 3 rerun once,
labelled as a rerun. Rule D does not use report figures, so its trades and result must come out the same; it is
rerun alongside as a check on that.

## Rerun after the lookup fix (2026-12-11, rules unchanged): the result that stands

Fix: twelve-month figures come from the SEC tag giving the newest ones (or the tags pooled, when a company's
annual and year-to-date figures sit under different tags); balance-sheet values from the tag with the newest
date; rule C treats a figure more than 200 days older than the day it is read on as missing. Full output:
`docs/stock-round3-rerun.json`.

| | Rule C, report score on release day | Rule D, holding into the earnings date |
|---|---|---|
| Excess over SPY per year | **-7.6%** (95% range -12.9% to -2.2%), p 0.997 | **-7.8%** (95% range -19.0% to +3.8%), p 0.91 |
| Worst drop vs SPY's | 35.8% vs 31.7% (limit met) | 49.5% vs 31.7% (limit not met) |
| Per year, before / after tax | 3.2% / 1.3% vs SPY 11.5% / 11.2% | 1.5% / -0.3% vs SPY 11.5% / 11.2% |
| CAPM alpha, beta | -6.0%, 0.87 | -10.3%, 1.20 |
| **Verdict** | **fail** | **inconclusive** (leans negative) |

Data: 25,965 reports scored in tradeable stocks, 14,886 on release day; 519 rule C trades. Rule D's trades
and result are identical to the first run, as they should be.

Exploratory: C on every report -6.3%; C held 20 days -11.9%; C costs doubled -8.6%; C without dead companies
-7.1%; C delisting -100% / 0%: -10.0% / -6.5%. D entering 5 days before -10.2%; D costs doubled -10.8%; D
without dead companies -4.6%; D delisting -100% / 0%: -9.6% / -6.9%.

**Independent check (a separate program, its own implementation):** rule C -7.59% on 518 trades (-7.08% without TGNA,
whose adjusted prices have a 78% break). Re-scored 25 new sample reports from the raw SEC files: 23 match; the
two others differ only where the written handling leaves a choice (EQIX: revenue minus cost used when gross
profit cannot make twelve months; NWSA: a weighted-average share count used when no cover-page count).

**Reading.** Strong reports did not lead to beating SPY: the stocks rule C bought trailed it by 7.6 points a
year, and the whole range is below zero, with or without dead companies, at any cost level and either hold
length. Holding into earnings trailed SPY too (-7.8%), with drops half again as deep. Neither the content of
the reports nor their timing gave an edge in liquid US stocks on 2016-2022. By the plan, there is no sealed
run.

**Rerun on better data (2026-12-12):** rules unchanged, on the rebuilt company list with data faults fixed; those figures
replace the ones above. See `plans/stocks/rounds1-4-rerun.md`.
