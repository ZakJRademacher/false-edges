# Finding the missing dead companies (written down before building)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

## The gap

Round 1's company list matched 93% of companies listed today but only 19 of 30 well-known delistings, and
among large companies only 60% of those that stopped filing in 2016-2022 (against 89% of survivors). SEC lists
no ticker for a company that no longer exists, so the first build guessed old tickers from filing document
names; before 2019 those were usually the filing agent's codes (`d123456d10k.htm`).

## The fix

SEC's quarterly Financial Statement Data Sets (2015 Q1 to 2022 Q4) list every XBRL filing with the name of its
instance file. EDGAR's rules asked filers to start that name with their ticker (`celg-20181231.xml`,
`aapl-20200328_htm.xml`). Each such prefix becomes a candidate ticker for that company, backed like a 2019-style
document name:

- it is still checked against prices: a listing whose price x shares is far from the reported public float is
  rejected (as before);
- one ticker belongs to one company at a time (as before); two backed claims on the same dates both go.

Only each zip's filing list (`sub.txt`) is kept. The new list is written to `history/stocks/universe2.json`;
the old `universe.json` stays as it is, so finished rounds remain reproducible and running ones are untouched.

## Pass check (the same bar as round 1, set before building)

- at least **95%** of companies listed today matched; and
- at least **27 of the 30** hand-written known delistings found (`KNOWN_DEAD` in `scripts/stock_universe.py`),
  each with a listing ending within a month of its known last month.

Also reported: among companies with a public float of $500M or more, the share matched of those that stopped
filing before mid-2022 against those still filing (was 60% against 89%).

If it passes, earlier rounds can be rerun on the new list with their rules unchanged; each rerun is reported
next to its first result, and the verdict bar (0.025 / rules tried) does not change.

---

Results go below this line after the build.

## First build: misses the bar (2026-12-11)

- Known delistings found: **25 of 30** (was 19); missing MON, SHLD, CA, CHK, HTZ.
- Companies listed today matched: **91.4%** (3,266 of 3,572; was 93.2%). 6,117 companies have a listing
  (was 5,192); 642 listings dropped because two companies claimed the same ticker on the same dates.

**Before looking at why**, a second hand-written list of 37 delistings (`KNOWN_DEAD_2`, mostly takeovers with
well-recorded dates) was added, so that fixes are judged on companies they were not shaped around. Any fix must
be a general rule, not a per-company exception, and the rebuilt list must find at least **90%** of the second
list as well as meeting the original bar.

## Second build, and the real cause (2026-12-11)

The ranking fix (SEC's current ticker beats a name-based claim; an instance-name ticker needs the float check)
brought back Emerson, Wells Fargo, Dominion and Cheniere (listed today: 95.0%), but found fewer delistings
(24 of 30; 21 of 37): companies that died in 2016-17 reported their last float before the price data starts,
so the check could not run. An instance-name ticker is now also kept when the company reports a positive float
the prices cannot be compared with (subsidiaries report none).

Looking at the misses showed the main problem is in the prices, not the matching: **Alpaca's free daily bars
continue after a delisting as flat, zero-volume filler at the last close** (EMC flat at $29.05 from 2016-09-07
to the end of 2022; Monsanto, Sears, CA, TD Ameritrade likewise). 249 tickers end in filler. Two effects:

- a dead company's listing never ended, so its last month could not be found;
- (Corrected 2026-12-12: some were, see `plans/stocks/rounds1-4-rerun.md`; this holds only where the filler bars carry on.) **no held position was ever delisted in rounds 1-5**: a dead holding froze at its last price, like cash,
  and the delisting settings (-30% / -100% / 0%) did nothing. Takeovers end near that price, so they are
  roughly right; bankruptcies held to the end were never charged.

Filler bars (zero volume, open = high = low = close = previous close) are now dropped when prices are read;
in 8,211 tickers no zero-volume bar ever moved, so nothing real is removed. The cache is unchanged.

Some old companies have no usable price history at all in Alpaca's data (Sprint's S, SunTrust's STI, Time
Inc.'s TIME, Hertz before 2021, Chesapeake's CHK): their tickers now return another company's prices or none.
They cannot be found by any matching rule, which caps what the second list can reach.

## Third build (filler bars dropped): two of three bars met (2026-12-11)

- Companies listed today matched: **95.2%** (3,399 of 3,572). Bar 95%: **met**.
- First delistings list: **28 of 30** (missing CHK, HTZ: no usable price history). Bar 27: **met**.
- Second delistings list: **32 of 37** (86%). Bar 90%: **not met**. Missing TIME, STI, S, P (no usable price
  history in Alpaca's data: the tickers return another company's prices or none) and EVHC (a merger seam: the
  old and the merged Envision are separate filers whose windows overlap by weeks around the December 2016
  merger, so their equal claims on EVHC both went). Of the 33 that have price history, 32 were found.
- 6,210 companies have a listing (was 5,192).
- Large companies (a public float of $500M or more at some point in 2015-2022), measured the same way for both
  lists: of 790 that stopped filing before mid-2022, **78%** are on the new list (old list 52%); of 2,945 still
  filing, 93% (old 89%). Above $5B: 71% against 92% (old 49% against 88%). The gap between dead and living
  companies shrank from 37 points to 15.

The second list's bar was set before it was known that four of its companies have no price history in the
free data; no matching rule can find those. Whether to use the list is Zak's call.

**Decision (Zak, 2026-12-11): "Use the new list and run round 7."** The rebuilt list (`universe2.json`) is used
from round 7 on and for reruns of earlier rounds; each result says which list it used. Results stay somewhat
kind: about 1 in 5 large dead companies is still missing, against 1 in 14 living ones.
