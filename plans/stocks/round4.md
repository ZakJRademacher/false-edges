# Stock research, round 4: strong reports held into the next earnings date (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Round 3 found that buying the strongest reports (rule C, -7.6% a year against SPY) and holding every stock into
its earnings date (rule D, -7.8%) both trailed SPY. A long-documented pattern says a company whose last report
was strong tends to get a good reaction to its next one. Zak asked (2026-12-11) to combine the two: hold into
earnings only the stocks whose latest report was strong.

## Rule E

- **Candidates:** rule D's trades, unchanged (expected release = a release a year earlier + 364 days; enter at
  the open 10 trading days before it; exit at the open two trading days after the first actual release on or
  after entry, or after 30 trading days), in stocks that pass the universe filter on the entry day.
- **Score:** rule C's report score (ten items, as fixed after round 3's lookup fix: newest tag, figures more
  than 200 days old count as missing, at least 7 items), from figures filed before the entry day, so from the
  company's latest report.
- **Buy** when the score is at or above the 90th percentile of the scores of candidates entering in the
  previous 250 trading days (strictly before this entry day; at least 100 of them).
- 20 slots of 5%; busy days highest score first, then lowest CIK; a full book skips; the same company is
  never held twice; never borrows.

Everything else as round 1 (`plans/stocks/round1.md`): data, universe filter, costs, delistings, ticker
changes, T-bill cash, validation years 2016-01-01 to 2022-12-30, coverage caveat.

## Scoring and the stricter bar

As round 3: weekly returns minus SPY's, block bootstrap (10,000 draws, seed 20261211, 13-week blocks), 95%
range, one-sided p, annualised x52; drop limit within 5 points of SPY's worst drop.

**Six rules have now been tried on these years** (A, B, B capped, C, D, E). Rule E's p-value must be at most
**0.025 / 6 = 0.0042** (the first step of Holm's method across six). **Pass** needs that, the range's lower
bound above zero and the drop limit; it would read "pass on incomplete data" and need the sealed 2023-2026 run,
once, with Zak's yes. **Fail**: upper bound below zero. **Inconclusive**: anything else.

## Exploratory (reported, never used for the verdict)

1. **The bottom tenth:** rule D's candidates whose score is at or below the 10th percentile, same book. If the
   top tenth beats the bottom tenth, report quality carries information about the earnings reaction even if
   neither beats SPY.
2. Costs doubled.
3. Without any company that stopped trading more than a month before the window's end.
4. Delisting loss at -100% and at 0%.

## What we expect

Both halves lost on their own. The combination can only win if the strong-report filter picks out the
earnings reactions that drift up. The published effect is strongest in small stocks and before 2010, so E most
likely reads inconclusive; the top-versus-bottom comparison is the more telling number.

---

Results go below this line after the run.

## Results (run once, 2026-12-11; 2016-01-04 to 2022-12-30)

Full output: `docs/stock-round4.json`.

| | Rule E: strong latest report, held into earnings |
|---|---|
| Excess over SPY per year | **-9.5%** (95% range -17.0% to -1.6%), p 0.99 |
| Worst drop vs SPY's | 33.9% vs 31.7% (limit met) |
| Per year, before / after tax | 1.9% / 1.3% vs SPY 11.5% / 11.2% |
| CAPM alpha, beta | -4.4%, 0.59 |
| **Verdict** | **fail** |

Data: 41,358 rule D candidates, 26,334 with a report score; 3,314 in the top tenth; 1,327 trades taken (1,947
skipped with a full book).

**Bottom tenth (exploratory): -1.1%** (-12.3% to +10.7%) on 3,266 candidates. The weakest reports held into
earnings did *better* than the strongest, the opposite of the idea behind rule E, though the bottom tenth's
range is wide.

Other exploratory: costs doubled -12.0%; without dead companies -8.6%; delisting -100% / 0%: -10.0% / -9.3%.

**Why so far below SPY:** the book was only about 54% invested on average (trades last about three weeks and
the slots often sat empty), so in a rising market half the money earned T-bill rates; that explains about half
the gap. The other half is the picks themselves: CAPM alpha -4.4% a year after allowing for the low exposure.

**Independent check (a separate program, its own implementation):** rule E -10.19% on 1,327 trades; bottom tenth -1.04%;
beta 0.593; 54% invested on average. Same trade count; same verdict.

**Reading.** A strong latest report did not pick out good earnings reactions; if anything the weak ones did
better. With the earlier rounds: across six rules on 2016-2022, nothing built from company reports or earnings
dates beat holding SPY.

**Rerun on better data (2026-12-12):** rules unchanged, on the rebuilt company list with data faults fixed; those figures
replace the ones above. See `plans/stocks/rounds1-4-rerun.md`.
