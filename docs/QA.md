# Verification

## December 10, 2026

**Scorecard against the published rounds.** `research/scorecard.py` reproduced every result whose method
did not change: R1–R4 (round 3) +0.001, −0.001, −0.008, +0.019; C1 and C2 (round 5) −0.063 and −0.049;
L1, I2 and I3 (round 2) −0.088, −0.080, −0.066; the weak-close rule's first two steps +0.076 and +0.096.
Counts: 14 rules scored, 11,182 trades, 3 rules stopped or screened.

**Independent recomputation.** A separate program, written only from a written description of the rules,
pricing and data conventions (not from this code), recomputed from the raw files:

| Figure | Scorecard | Recomputed |
|---|---|---|
| R3 at assumed cost | −0.008 (−0.029 to +0.013), 475 trades, 55% won | −0.008 (−0.029 to +0.013), 475, 55% |
| R3, bid-ask zero | +0.022 (−0.000 to +0.044) | +0.022 (−0.000 to +0.044) |
| R4 at assumed cost | +0.019 (−0.059 to +0.097), 118 trades | +0.019 (−0.059 to +0.097), 118 |
| C1 at assumed cost | −0.063 (−0.115 to −0.011), 182 trades, 47% won | −0.063 (−0.115 to −0.011), 182, 47% |
| C1, bid-ask zero | +0.017 (−0.037 to +0.071) | +0.017 (−0.037 to +0.071) |
| R3 / R4 at a 1.1% spread | +0.011 / +0.038 (page, measured mode) | +0.011 / +0.038 |

**Reproduction.** In this repository, on data copied from the original cache, a fresh scorecard run equals
the committed `results/scorecard.json` exactly (only a label changed). `tests/test_reproduce.py` repeats
that check whenever the data is present. All 880 data files match `data/checksums.json`.

**Clean clone.** A fresh clone, with every file downloaded again from Yahoo, Cboe and Alpaca (about 11
minutes), matched all 880 checksums; `research/scorecard.py` then rewrote `results/scorecard.json` with no
difference, and all 130 tests passed.

**Page.** Built from the scorecard and git history; the slider at 0×, 1× and 2× matches the stored values;
checked on desktop and phone widths, light and dark. Colours pass a colour-blind separation check (the
first draft's green and red did not).

**What these checks do not establish.** The same-day rows and the weak-close rule's repriced step were not
independently recomputed (their cost formula has hand-worked tests, and the signals reuse tested replay
code). Option prices before 2024 are modelled. A fresh download from the providers may differ from the
pinned data; the checksum check reports that rather than hiding it.
