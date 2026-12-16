# Verification

## December 15, 2026 (later): closing the gaps

**The rounds left out above.** The minute-by-minute day trades and the single-company option rules were run again with every fix, on 2016 to 2022 only.
With every fix switched off they gave back their recorded figures exactly. Of the 16 rules, 15 moved; one verdict changed, for the better (Strong stock, 3/8 cross: its range now reaches above zero). No rule cleared the bar. Each rule that moved counts as one more try: 164 in all.

**The price data against a second source.** 300 companies drawn at random from the 2016 to 2022 list, in six groups by size and by whether the company still traded at the end of 2022, were compared with Yahoo's daily prices.
Of 4,951 company-days on 125 companies, our daily returns agree within 0.5% on 98.7% and within 2% on 99.8%; none of the 11 days over 2% is a fault of ours (9 are Yahoo's rounding, 2 not traced).
4 of 1,089 payouts were wrong in our data and 2 listings were priced as another company. All six were fixed and every rule was run again; no figure moved.

**Five more changed rules rebuilt from a written method.** Five of the rules the list fixes changed, drawn at random, were rebuilt by a separate program from a description of the method and the same inputs.
Every daily return and range matched within 1e-15. One first difference was traced to the second program buying less than our method does; run as written, it matched.

**An outside reader's points.** Every verdict is now judged at the final bar, with the same standard both ways: 0 cleared the bar, 10 reliably worse, 99 can't tell, 9 not judged.
A separate program recomputed every verdict from `results/rules.json` and found the same ten. A simulation of 20,000 worthless histories found the range passes them about 10 times more often than intended at 47 months (4 times at 84 months); this changes no verdict, since none passed and the ten reliably worse rules also pass a bar ten times stricter.

**The factor regressions.** A separate program wrote its own code from a written method and recomputed 39 of them (13 rules, drawn at random plus every one not called "can't tell"), given only the rules' return series and Ken French's files. Every figure matched within 3e-14, with the same verdicts at both bars.

**What this doesn't establish.** Prices of companies that ended couldn't be checked: Yahoo has few of them (7 of 150 drawn could be compared), so their error rate is unknown.
The rebuilt rules took each rule's picks as given. How many of the dividends one sealed rule's signal counted were unannounced on the day isn't measured.
The demo's "true edge needed" at 164 tries comes from the same code that matched the separate program at 126 tries; it wasn't recomputed again.

## December 15, 2026: the 2016 to 2022 list, fixed and run again

**What was done.** Every rule that read the 2016 to 2022 company list was run again with its faults fixed, in the private code, with each fix as a switch.
With every switch off, every round rerun gave back its recorded figures exactly, so the changes come from the fixes alone. The held-back years 2023 to 2026 weren't touched.

**The two changed verdicts** (Buy the strongest reports; Strong reports, held into earnings) were recomputed by a separate program, written from a description of
the method alone and given the same candidate trades, prices and T-bill rates. Its daily returns matched within 1e-15 on every day for both rules. With its own random draws,
the second rule's range stayed wholly below zero in all 20 seeds tried, and the first rule's harsher run (every ending charged 30%) stayed below zero too.

**An automated review of the rerun code** found four faults before any figure was used: price fixes applied twice in later rounds, one fix applied on top of another,
stress runs that quietly undid themselves, and renamed tickers that only one price reader understood. Each has a test.

**What this doesn't establish.** The other changed figures were not recomputed by a second program; they come from the same code as the first runs, with the fixes switched on.
The rules on single-company options and the minute-by-minute day trades weren't rerun. (They were later the same day: see above.)

## December 14, 2026: the three pages, the harness and the demo

**The pages.** Every result on them is filled in from `results/`, and an unknown figure stops the build. Tests compare the counts, named rules and claims in the text with the data,
check that every link and every address from the old single page still lands somewhere, and hold each page to a word limit. Checked by eye at desktop and phone widths, light and dark.

**The harness** is a tidied copy of private code. On saved private rounds, both gave the same daily returns (within 1e-15), the same ranges, growth and worst falls, the same decisions on
6,016 claims to a ticker, and the same owners for 400 tickers. Only the rounds compared are covered by that.

**The demo's figures** were worked out again by a separate program, written from a description alone.

| Figure | Demo | Separate program |
|---|---|---|
| Worthless rules that look good when judged alone | 3.0% of 5,000 | 2.8% of 32,000 |
| True edge needed, 1 try | 8.5 points a year | 8.5 |
| True edge needed, 126 tries | 13.3 points a year | 13.3 |

**An automated review of the package** found faults that the tests had missed. Each now has a test that failed first:

- more shares could be sold than were held;
- a holding with no price that day couldn't be sold, yet its replacement was still bought, with borrowed money;
- a company bought again after vanishing could be sold early, on the first purchase's date (only in the public copy, not in the private code);
- a total loss crashed the account;
- a history shorter than two blocks gave a range with no width, which looks like certainty.

After the fixes, the rounds compared above still give the same figures. Rounds outside that comparison weren't checked for the second fault.

**Rounds 19 to 24** were each recomputed by a second program when they ran. Those figures, and the small differences nobody traced, are at the end of each plan in `plans/stocks/`.

**What this doesn't establish.** The share results still can't be rerun from here. 49 heavily traded tickers were missing from the company list for part of 2016 to 2022; that
was fixed and measured on December 15 (above).

## December 12 and 13, 2026: the stock rules

**Independent recomputation.** A separate program recomputed each rule from the written plan and the exported inputs, without
seeing this project's code or results. Points a year against the index:

| Rule | Published | Recomputed |
|---|---|---|
| Buy earnings surprises | −3.07 | −3.10 |
| Buy the strongest reports | −3.25 | −3.28 |
| Hold into earnings dates | −5.11 | −5.14 |
| Strong reports, held into earnings | −7.20 | −7.24 |
| Profitable, cash-rich and rising | +6.87 | +6.93 |
| The same, no stock above 8% | +3.57 | +3.65 |
| The 25 cheapest companies | −0.96 | −1.08 |
| The 25 biggest share shrinkers | +3.77 | +3.66 |
| Cheap, healthy small companies | −0.97 | −1.10 |
| New spin-offs | +0.41 | +0.28 |
| Insiders buying together | −2.23 | −2.35 |
| Takeovers, waiting for the cash | −10.58 | −10.81 |
| Takeover tender offers | −10.70 | −10.74 |
| Small-holder buyback offers | −10.79 | −10.75 |
| The strongest three sectors | +1.39 | +1.39 |
| Value, momentum and quality | +0.89 | +0.89 |
| The same mix outside the US | −0.06 | −0.06 |
| The past year's winners | +1.01 | +1.01 |
| Breakouts to new highs | −3.47 | −3.47 |
| Buy the dip in an uptrend | −7.06 | −7.06 |
| Highly profitable companies | +0.31 | +0.31 |
| Steady dividend growers | −0.07 | −0.07 |
| Cheap, healthy and rising | −8.89 | −8.89 |
| Sell a put every month | −1.82 | −1.82 |
| Iron condor every month | −8.62 | −8.62 |
| Shares plus put insurance | −3.34 | −3.34 |
| Sell puts in uptrends only | −3.28 | −3.28 |
| Growth companies | −1.53 | −1.53 |
| Value companies | +0.92 | +0.92 |
| High dividend yield | +1.05 | +1.05 |
| Cheap against earnings | +3.46 | +3.46 |
| Slow expanders | −0.02 | −0.02 |
| Profits backed by cash | +1.85 | +1.85 |
| Shrinking share counts | +1.83 | +1.83 |
| Small companies | +2.91 | +2.91 |
| Last month's losers | +0.05 | +0.05 |
| Five-year losers | +2.65 | +2.65 |
| The calmest companies | −0.16 | −0.16 |
| Volume surges | −4.58 | −4.57 |
| Only when the market is cheap | −3.36 | −3.36 |
| Hold less when it's jumpy | −1.31 | −1.31 |
| Golden cross | −1.96 | −1.96 |
| MACD | −3.84 | −3.84 |
| Bollinger bands | −7.55 | −7.55 |
| Most industries rising | −2.37 | −2.37 |
| November to April only | −2.31 | −2.31 |
| The turn of the month | −2.95 | −2.95 |
| Leave only when dear and falling | +0.29 | +0.29 |
| Own the strong, bet against the weak | −2.96 | −2.96 |
| Covered calls | −3.96 | −3.96 |

**Growth.** The page also shows what each rule grew by a year beside its index, compounded over the months it was scored. The
separate program worked out five of the first 17, and all 33 textbook rules, the same way, without seeing these. Percent a year:

| Rule | Published | Recomputed | Index, published | Index, recomputed |
|---|---|---|---|---|
| The 25 biggest share shrinkers | 9.60 | 9.60 | 11.54 | 11.64 |
| New spin-offs | 11.67 | 11.59 | 11.50 | 11.56 |
| Insiders buying together | 6.52 | 6.48 | 11.54 | 11.64 |
| Profitable, cash-rich and rising | 12.15 | 12.18 | 11.04 | 10.98 |
| Strong reports, held into earnings | 4.22 | 4.22 | 11.46 | 11.50 |
| The past year's winners | 6.60 | 6.60 | 5.55 | 5.55 |
| Breakouts to new highs | 7.54 | 7.54 | 11.06 | 11.06 |
| Buy the dip in an uptrend | 4.36 | 4.36 | 11.69 | 11.69 |
| Highly profitable companies | 5.57 | 5.57 | 5.20 | 5.20 |
| Steady dividend growers | 9.21 | 9.21 | 8.98 | 8.98 |
| Cheap, healthy and rising | 0.61 | 0.62 | 11.10 | 11.10 |
| Sell a put every month | 7.38 | 7.38 | 8.68 | 8.68 |
| Iron condor every month | 1.39 | 1.39 | 9.52 | 9.52 |
| Shares plus put insurance | 6.38 | 6.38 | 9.52 | 9.52 |
| Sell puts in uptrends only | 6.09 | 6.09 | 8.68 | 8.68 |
| Growth companies | 3.54 | 3.54 | 5.20 | 5.20 |
| Value companies | 5.77 | 5.77 | 5.20 | 5.20 |
| High dividend yield | 10.81 | 10.81 | 9.84 | 9.84 |
| Cheap against earnings | 14.59 | 14.59 | 10.92 | 10.92 |
| Slow expanders | 5.18 | 5.18 | 5.20 | 5.20 |
| Profits backed by cash | 11.84 | 11.84 | 10.22 | 10.22 |
| Shrinking share counts | 12.37 | 12.37 | 10.22 | 10.22 |
| Small companies | 11.38 | 11.38 | 9.94 | 9.94 |
| Last month's losers | 9.21 | 9.21 | 9.94 | 9.94 |
| Five-year losers | 12.01 | 12.01 | 10.21 | 10.21 |
| The calmest companies | 10.56 | 10.56 | 10.22 | 10.22 |
| Volume surges | 6.51 | 6.51 | 11.58 | 11.58 |
| Only when the market is cheap | 7.11 | 7.10 | 9.84 | 9.84 |
| Hold less when it's jumpy | 9.04 | 9.04 | 9.53 | 9.53 |
| Golden cross | 8.58 | 8.58 | 9.74 | 9.74 |
| MACD | 6.64 | 6.64 | 9.74 | 9.74 |
| Bollinger bands | 3.00 | 3.00 | 9.74 | 9.74 |
| Most industries rising | 8.14 | 8.14 | 9.71 | 9.71 |
| November to April only | 8.40 | 8.40 | 9.84 | 9.84 |
| The turn of the month | 8.13 | 8.13 | 9.74 | 9.74 |
| Leave only when dear and falling | 10.41 | 10.41 | 9.71 | 9.71 |
| Own the strong, bet against the weak | 3.76 | 3.76 | 5.55 | 5.55 |
| Covered calls | 4.73 | 4.73 | 8.38 | 8.38 |

The spin-off rule's lead over the index is 0.17 points here and 0.03 there, so the page calls anything under 0.25 points level. The
growth of three of the other twelve was recomputed in their own rounds (waiting for the cash 1.25, tender offers 1.22, small-holder offers 1.69). The other
nine follow the same definition but weren't recomputed.

**What the checks changed.** Two came out differently at first:

- *Profitable, cash-rich and rising* read +3.76, because the check counted 2016 as cash. The rule is scored from its first trade, in
  February 2017, since its ranking needs a year of prices; the written brief for the check had left that out. Scored from that day it
  reads +6.93. The start date moves this rule by three points a year and doesn't change its verdict.
- *Strong reports, held into earnings* had been charged a 30% loss on a company marked as gone seven months before it stopped
  trading. Put right, it went from −7.16 to −7.20, and from reliably worse than the index to not distinguishable from luck, because the
  old verdict rested on a stricter scoring (every ending loses 30%) whose range stopped just 0.05 points below zero. All 35 endings in those six rules were then checked
  against the prices; the other 34 were real.

**The textbook rules.** All 57 tests of the 33 rules (33 main, 24 second), and the four options strategies' return for risk since their indexes went live, were recomputed from the plans and the inputs. The average gaps agree within 0.04 points a year
and the growth figures within 0.04; no verdict differs. For the last 23 rules the check was finished before the main run had reported, so neither could follow
the other. Daily market returns were also compounded and compared with the monthly files: within 0.40% in any month in the US and 0.14% abroad. One planned
rule, a collar, was stopped at the data check: the exchange's file shows a one-day fall of 19.8% on a day the market fell 0.7%. *Volume surges* is recorded as failing
on the stricter scoring, in which every company that stops trading loses 30%; all 17 that did were takeovers.

**What these checks do not establish.** The independent program started from the same prices and, for most rules, the same list of
candidate trades, so a fault in those inputs could pass through both. That's how several were first missed; a sample of picks was
also re-worked by hand from the SEC's raw files. The stock code and data are private, so a reader can't rerun these figures. The plans'
commit times come from a private repository.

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
