# Stock research, round 1: written down before running

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places, changes or cancels orders, and nothing here recommends a stock: it
reports what two fixed rules did in the past. Design: `docs/superpowers/specs/2026-12-11-stock-research-design.md`.

## Data

- Companies: every filer in SEC's quarter-end `Assets` frames from 2015 Q4 to 2022 Q3, matched to
  Alpaca daily bars through SEC tickers and filing document names, checked against reported public float
  (`scripts/stock_universe.py`). Companies that later died are included.
- Financials: SEC company facts, first-filed values only, nothing filed on or after the run's cut-off.
- Prices: Alpaca daily bars, `raw` for the universe filter and costs, `all` (splits and dividends) for returns.
- Benchmarks: SPY, and a 50/50 blend of QUAL and MTUM rebalanced monthly (`all` bars). Idle cash: 13-week
  T-bill (^IRX).
- Validation years: 2016-01-01 to 2022-12-30; every trade exits by 2022-12-30. Sealed years: 2023-01-01 to
  2026-11-30, run once, only with Zak's yes.

### Coverage (from `scripts/stock_universe.py --coverage`, before any run)

**The coverage check failed, and Zak chose on 2026-12-11 to run anyway with the missing companies left out.**

- The pass bar, set before any build: at least 95% of companies still listed today matched, and at least 27
  of a hand-written list of 30 known delistings found.
- First build: 95.7% of companies listed now matched, but only 19 of 30 delistings found. One-letter tickers
  had been guessed from filing document names (Ford's F given to 91 companies); fixed by giving each ticker
  to one company at a time.
- Second build (used here): 10,068 filers, 5,192 matched; 93.2% of companies listed now matched (3,328 of
  3,572); 19 of 30 known delistings found. Missing: LNKD, YHOO, TWX, MON, SHLD, CA, COL, CELG, CHK, HTZ, MXIM.
- Among companies with a public float of $500M or more in 2016-2022: 60% of the 623 that stopped filing
  before mid-2022 are matched, against 89% of the 2,914 still filing (above $5B: 59% against 88%).
  Dead companies are about three times as likely to be missing, so the companies left out are not a random
  sample. The direction of the bias is unknown: takeovers end with a premium, bankruptcies at zero.

Because of this, **no result from this run counts as a pass**. A rule whose 95% range sits above zero is
reported as "pass on incomplete data" and needs the data fixed (SEC filing indexes for ticker history) and a
rerun with these rules unchanged before it means anything. A fail or inconclusive verdict stands as read.

To size the gap, one extra exploratory run repeats both rules with every company that stopped trading more
than a month before the window's end removed. The distance between it and the main run is how much dead
companies move each rule; the missing 40% would move it by roughly two-thirds as much again.

## Universe on day d

Previous day's raw close above $5 and median daily dollar volume over the 60 trading days before d above
$10,000,000. Both use only data before d.

## Costs

Half-spread each way by that 60-day median dollar volume: above $100M 5 bps; $25M-$100M 15 bps; $10M-$25M
30 bps. Exits use the entry-time bucket. No commissions.

## Rule A (confirmatory): earnings surprise

- Surprise (SUE) = (this quarter's diluted EPS - the same quarter a year earlier, as restated in the same
  filing) / sample standard deviation of that change over the previous 8 quarters. Q4 = annual - three
  quarters.
- Event date = the 10-Q/10-K filing date. Enter at the next trading day's open.
- Only tradeable events (universe rule above, on the entry day) count, both for trading and for the bar.
- Buy when the surprise is at or above the 90th percentile of tradeable events filed in the previous 250
  trading days, strictly before the event's own filing date (at least 100 such events).
- 20 slots of 5%, best surprise first on a busy day; a full book skips the event; never borrows.
- Hold 60 trading days, sell at the open. Idle cash earns the T-bill rate / 252 a day.

## Rule B (confirmatory): monthly tilt

- At each month end, among companies in the universe on the next trading day, average the percentile
  ranks of: gross profit / total assets (trailing twelve months / latest); (operating cash flow - capital
  spending), trailing twelve months, / market value (raw close x latest reported shares); 12-month return
  skipping the last month. A company missing any input is dropped (the count is reported).
- Hold the top 25 at 1/25 of the portfolio each, traded at the next open; costs on traded dollars only.

## Delistings and ticker changes

A held stock whose listing ends is sold at its last close x (1 - 0.30); bounds run at -100% and 0%. When
the same company's next listing starts within 10 trading days (a ticker change), the position follows it.

## Scoring

- Rule A: weekly returns minus SPY's; rule B: monthly returns minus SPY's.
- Block bootstrap of the mean excess, 10,000 draws, seed 20261211, blocks of 13 weeks (A) / 3 months (B);
  95% range from the 2.5th and 97.5th percentiles; one-sided p = share of draw means <= 0; annualised x52 / x12.
- Holm across A and B at 2.5%. Worst drop must be no more than 5 points deeper than SPY's over the same periods.
- Rule B must also beat the QUAL/MTUM blend: bootstrap lower bound of B minus blend above zero.
- Verdict words: **pass** (lower bound above zero, Holm met, drop limit met; for B also the blend test);
  **fail** (upper bound below zero); **inconclusive** (anything else).
- Also reported: CAPM alpha (annualised) and beta against SPY; a 20% sleeve beside 80% SPY (Sharpe against
  SPY's, and the bootstrap range of sleeve minus SPY); tax view (strategy gains taxed 24% a year with losses
  carried forward; SPY taxed 15% on a 1.5% dividend yield; IRA: no tax).

## Exploratory (reported, never used for the verdict)

1. Rule A with the announcement-day filter: only events whose filing is on the day of, or the day after,
   an 8-K with item 2.02 (earnings release).
2. Rule A held 20 and 40 trading days.
3. Both rules with costs doubled.
4. Both rules with the delisting loss at -100% and at 0%.
5. Both rules without any company that stopped trading more than a month before the window's end (rule A
   keeps its bar from all events and skips those companies' trades; rule B ranks only the survivors).

## What we expect (from the design reviews)

Rule B has little power on seven years of free data: a real 2-4 point edge will most likely read
inconclusive. Rule A's drift has faded in liquid stocks since the 2000s, and the filing date comes days
after the press release, so A most likely reads inconclusive or fail.

---

Results go below this line after the run.

## Validation results (run once, 2026-12-11; 2016-01-04 to 2022-12-30)

Run on incomplete data (see Coverage): no result here can count as a pass. Full output: `docs/stock-round1.json`.

| | Rule A, earnings surprise | Rule B, monthly tilt |
|---|---|---|
| Excess over SPY per year | **-3.4%** (95% range -10.0% to +3.3%), p 0.83 | **+6.8%** (95% range -16.4% to +43.7%), p 0.37 |
| Worst drop vs SPY's | 38.4% vs 31.7% (limit not met) | 49.4% vs 23.9% (limit not met) |
| Per year, before / after tax | 7.4% / 4.8% vs SPY 11.5% / 11.2% | 12.2% / 9.0% vs SPY 10.9% / 10.6% |
| CAPM alpha, beta | -2.8%, 0.95 | +6.4%, 1.03 |
| 20% sleeve beside 80% SPY | Sharpe 0.71 vs 0.75 | Sharpe 0.70 vs 0.70 |
| **Verdict** | **inconclusive** (leans negative) | **inconclusive** |

Rule A: 32,080 tradeable earnings events, 3,139 above the bar, 520 bought (2,603 skipped with a full book).
Rule B: first trade February 2017 (the 12-month return needs a year of Alpaca history, which starts January
2016); 46,462 company-months with every input, 80,121 missing one.

**Rule B is one stock.** GameStop, picked at the January 2021 rebalance at $4.75 (split-adjusted) and $81 a
month later, made B's January 2021 +88 points above SPY. Without that month B averages **-8.3%** a year
against SPY (checked after the run, not planned; reported because the headline depends on it).

**Dead companies.** 889 companies stopped trading more than a month before the end: 214 of A's candidate
entries and 92 of B's 1,775 monthly picks. Without them A reads -1.7% (+1.7 points) and B +7.0% (+0.2).
The companies still missing (about 40% of dead ones) would move A by roughly another point. Small next to
either range: the missing data does not change either verdict.

Exploratory: A held 20 / 40 days -4.7% / -5.2%; costs doubled A -4.4%, B +5.4%; delisting at -100% A -3.9%,
B +4.4%; at 0% A -3.2%, B +7.8%; announcement-day filter A -5.3% (1,402 entries).

**Independent check (a separate program, from the written rules and an export of the run's inputs, without the code):**
B +6.77% (-8.27% without January 2021), largest month January 2021 +88.3 points with GME 65 of them;
A -4.25% on 520 entries (-5.3% with a full 250-day lookback, -5.1% when every slot must be fully funded).
B matches. A differs by 0.85 points through ambiguities in the written rules (the same company held twice,
partly funded slots); same sign, same verdict.

**Data faults found after the run:** Alpaca's adjusted prices for IP are negative for the whole period (a
spin-off adjustment error), so a fall reads as a gain. Rule A had at most two chances to trade it (2018-02,
2021-05), at 5% each: under 0.7 points a year even in the worst case. Gulfport (GPOR) jumps 527-fold across
its 2021 bankruptcy (old shares cancelled): never picked by B, and its rule A events were below the bar.
Nine company-dates carry two event rows.

**Reading.** Neither rule shows an edge on 2016-2022. Rule A trailed SPY in every variant. Rule B's average
is one lottery-ticket month; without it B trailed SPY by about 8 points a year, with drops twice as deep.

**Rerun on better data (2026-12-12):** rules unchanged, on the rebuilt company list with data faults fixed; those figures
replace the ones above. See `plans/stocks/rounds1-4-rerun.md`.
