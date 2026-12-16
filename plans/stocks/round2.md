# Stock research, round 2: a cap on any one stock (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Round 1's rule B averaged +6.8% a year over SPY, but all of it came from one stock in one month (GameStop,
January 2021); without that month B trailed SPY by 8.3 points a year. A rule worth following should not
depend on one lucky name. Zak asked (2026-12-11) for both rules to be tried again with a cap on any single
stock.

## What changes

Everything in `plans/stocks/round1.md` stays the same (data, universe, costs, signals, scoring), except:

- **Cap.** When a position is worth more than the cap at a day's close, it is sold down to the cap at the
  next open, before that day's other trades. The spread is paid on what is sold. The cash waits (earning
  the T-bill rate) for rule A's next entry or rule B's next rebalance.
- **Levels, fixed now:** twice each rule's starting weight. **Rule A 10%** (slots of 5%), **rule B 8%** (1/25
  = 4%).
- Also reported, never used for the verdict: both rules uncapped (must reproduce round 1: A -3.4%, B +6.8%),
  A at 7.5% and 15%, B at 6% and 12%.

## What this run can and can't show

2016-2022 was already seen in round 1, and the cap was chosen after seeing GameStop. So this is a
**development run**:

- If the capped rule still trails SPY or its range is wide, the idea is done: no sealed run.
- If capped rule B's 95% range sits above zero, with Holm, the drop limit and the QUAL/MTUM blend test all
  met (round 1's pass words), the only test that could confirm it is the sealed 2023-01-01 to 2026-11-30
  run, once, with Zak's yes. That also needs a sealed universe built first.
- Coverage is the same as round 1 (the check failed; 60% of dead companies matched against 89% of
  survivors), so the same caution applies.

## Expected

Capping can only shrink a big winner, and GameStop was rule B's one big winner, so capped B will most likely
read lower than +6.8% and inconclusive or fail. Rule A held 5% slots for 60 days and rarely had a single huge
winner, so its cap should change little.

---

Results go below this line after the run.

## Results (run once, 2026-12-11; development run on 2016-01-04 to 2022-12-30)

Full output: `docs/stock-round2.json`.

| | Rule A capped at 10% | Rule B capped at 8% |
|---|---|---|
| Excess over SPY per year | **-3.4%** (95% range -10.0% to +3.3%), p 0.83 | **+3.5%** (95% range -16.3% to +33.1%), p 0.43 |
| Worst drop vs SPY's | 38.4% vs 31.7% | 49.4% vs 23.9% |
| Compound per year, before / after tax | 7.4% / 4.8% vs SPY 11.5% / 11.2% | 10.2% / 7.4% vs SPY 10.9% / 10.6% |
| Verdict words | inconclusive | inconclusive |

Controls reproduce round 1 (A -3.4%, B +6.8%). Other caps: A 7.5% -3.3%, 15% -3.4% (rule A almost never had
a position grow past its cap); B 6% +1.9%, 12% +6.5%.

**The cap can't remove GameStop.** It acts at the open after a close above the cap, but GME's biggest moves
were single days (+92% and +135% in the last week of January 2021). At 8% GME still added about 44 points to
B's January 2021, which is still B's best month (+68 points over SPY). The lower the cap, the lower B reads:
its average is that one stock, capped or not.

**Compounded, capped B trailed SPY** (10.2% against 10.9% a year) even though its average monthly excess is
positive: drops twice as deep as SPY's cost more than the average gains.

**Independent check (a separate program, its own implementation from the written rules):** B 8% +3.43%, 6% +1.86%, 12%
+6.47%, uncapped +6.77%; A unchanged by any cap (-4.24% to -4.25% against its -4.25% uncapped). Matches
within 0.1 point.

**Reading, by the rule written above:** capped B's range is nowhere near above zero, so the idea is done and
there is no sealed run. Neither rule shows an edge over SPY on 2016-2022 that does not rest on one stock.

**Rerun on better data (2026-12-12):** rules unchanged, on the rebuilt company list with data faults fixed; those figures
replace the ones above. See `plans/stocks/rounds1-4-rerun.md`.
