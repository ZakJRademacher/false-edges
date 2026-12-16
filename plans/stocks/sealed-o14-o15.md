# Stock research: O14 and O15 once on the sealed years (written down before any price or quote of those years was used)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a trade or a share.
Round 24 (plans/stocks/round24.md) tried nine option rules on 2020 to 2022. Two grew more than SPY, without proof: O14 (+5.2 points a year, -5.1 to +15.0) and O15 (+8.3, -4.2 to +20.4). Both met a hurdle set beforehand, which earned one question to Zak: run them once, unchanged, on the sealed years? He said yes on 2026-12-14.

This is the only run those two rules get on these years. No other rule is run on them, and no version of the two that isn't named here.

## What was looked at before writing this

Counts only: for one company (Apple), on 39 days from 2022-12-28 to 2026-11-03, how many option rows and expiries the source has. It has them in all four years: Monday, Wednesday and Friday at first, every weekday from about November 2024, with gaps (none in the first days of August 2024). No price, quote or return was read.

These years aren't unseen by everyone. SPY, QQQ, DIA and IWM prices up to 2026 were used by this project's earlier day-trading tests, and everybody knows roughly how the market did. What was never loaded here is single companies' prices and their options from 2023 on. The two rules were fixed before this.

## The rules, word for word from round 24

Each cycle day's closing quotes give the signal, on the five hundred most traded companies on our list that have quotes. The tenth with the best signal is bought at the next day's open in equal parts and held until the day after the next cycle day. The expiry is the one nearest 30 days away (10 to 60). Volatilities are worked out from middle prices, with ordinary dividends that go ex before the expiry taken out of the share price.

- **O14:** highest call volatility less put volatility at the strike nearest the share price (within 5%).
- **O15:** highest change since the last cycle day in that same difference. A company needs both days.

Cycle days, ties, rounding, costs (our usual half-spread each way), T-bill interest and dividends are as in round 24. The code that works out signals, picks and accounts is the same code, not a copy. Only dates, the company list and the data fixes are new.

## The years

- **First cycle day:** the first quote day after round 24's last expiry that passes the same test (100 of the 200 most traded share an expiry 21 to 35 days away). O14 is scored from its first purchase. O15 is scored from its first purchase too, one cycle later, because it needs two days of 2023's chain.
- **Last day:** 2026-11-30. What is held then is valued at that day's close. A cycle that has started by then is used, however short.
- **Company list:** rebuilt with the same steps for these years: every company in SEC's quarterly figures from the end of 2021 on, its filings, its tickers, the price and volume limits ($5, $10 million a day), one list each quarter, the last one before the cycle day in force. Dead companies are on it. It starts with the quarter that ended 2022-12-30.
- **Old tickers:** each company is asked for under today's ticker and any earlier one its own filings show. The one whose quotes fit our share price that day is used.

## Data checks before any result (no rule's return is shown)

1. **The list:** at least 95% of companies listed today matched, as before. And 30 companies that left the market, written from memory before looking: at least 27 found with an ending within a month of the one given. ATVI 2023-10, VMW 2023-11, SGEN 2023-12, HZNP 2023-10, PXD 2024-05, SPLK 2024-03, SIVB 2023-03, BBBY 2023-05, LSI 2023-07, COUP 2023-02, STOR 2023-02, IAA 2023-03, NATI 2023-10, NEWR 2023-11, CTLT 2024-12, MRO 2024-11, HES 2025-07, DFS 2025-05, ANSS 2025-07, JNPR 2025-07, X 2025-06, SWN 2024-10, CERE 2024-08, SQSP 2024-10, KRTX 2024-03, ALTR 2025-03, SMAR 2025-01, PARA 2025-08, WBA 2025-08, SKX 2025-09. If the bar is missed, the missing ones are looked into and repaired for all companies alike; if it can't be met, nothing is scored.
2. **Quotes, by year,** round 24's gate: 95% usable; calls and puts agree on 95% of pairs; the right day on 90%; 98% in order; at least 250 of the five hundred with a signal in at least 90% of cycles.
3. **Options against our share prices,** every company and cycle day: off by more than 3% is looked at by hand (wrong company, split, one-off payout).
4. **Prices and dividends:** every company ever among the five hundred against Yahoo's daily moves and dividends. Differences are traced and corrected with the reason written down. Companies Yahoo no longer has are checked for odd jumps and for paying too often.
5. **The picks by name,** O14's and O15's, and their worst tenths: names, who was picked unusually often, odd jumps, and how each ending while held is settled (bought out: last price; collapse: 30% off).

If check 1 or 2 fails, the rules aren't scored and that is the result. Corrections are made only for faults shown by another source or the companies' own papers, and for picked and unpicked companies alike. After that: one rehearsal with nothing shown, then one scoring run. A marker file refuses a second.

## How they are judged (set now)

The main test is the one from round 24: monthly returns less SPY's over the same days, with the 95% range by blocks of 3 months and again of 6. Two questions are asked of these years, so each needs p at most 0.025 / 2 = 0.0125. That holds the chance of any false "held up" at 2.5%, whatever the second question below says.

- **Held up:** average above SPY with p at most 0.0125 at both block lengths, *and* above its own five hundred on average, *and* still above SPY without its best company.
- **Didn't hold up:** the average gap to SPY is zero or below. That is a decision to drop the rule, not proof that it harms. Called a **fail** only when the whole 95% range is below zero at both block lengths.
- **Still unproven:** anything between. Ahead on average, but it could be luck.

**A second question, kept apart:** does the signal pick better than its own five hundred, bought the same way? That is the fairer test of the signal, and steadier: about 4.5 points a year would do for O14 and 8 for O15. It reads "the signal adds something" when p is at most 0.025 / 4 at both block lengths. It has its own error budget (1.25% for the pair), and it can't turn the main answer into "held up".

Beside these, without a verdict: no costs; without the best company; the best tenth against the worst; only companies with no dividend due; each year; worst falls by month-end and by day; the usual second question (does it fall less?); and both stretches together, 2020 to 2026, marked as containing the years that chose the rules.

**What a result can't show.** From the ranges of 2020 to 2022, a lead has to be about 10 points a year for O14, and 12 to 13 for O15, to reach the bar in 47 months. If the true leads were as big as the first ones (5 and 8 points), the chance of "held up" would be about 15% and 20%; at half that size, about 5%. So "still unproven" is the likeliest answer even for a rule that works, and it must not be read as "doesn't work". "Didn't hold up" says more: with leads as big as the first ones it would come up about one time in ten; with no lead at all, one time in two.
Where a rule is still unproven, that's where it stays: no variants and no second try on these years.

**What follows.** *Held up:* tell Zak what it would take to follow it on paper from here on, with new months as the next test; no money on the strength of this. *Didn't hold up:* the rule is dropped. *Still unproven:* reported as such; not a reason to invest.

## Weak spots known beforehand, kept because the rules are unchanged

- **Dividends in the signal are the ones really paid,** up to about a month later. Nearly all are announced by then, but not every one. Whether a payout is one-off is read from the last cycle day's quotes before it, which can be one cycle after the signal. The version with only companies that have no dividend due uses none of this beyond knowing that none is due.
- **The company list leans on today's records** (tickers, filings up to now), as in every round. Dead companies are looked for by their own filings; the check above measures how well that works.
- **Six-month blocks:** 47 months hold only eight of them, so the ranges are approximate.
- **Leaving out the best company:** the company is chosen by its moves from the buying day's open to the close of the day before the next purchase. It decides only whom to leave out, not a return.

## Changed before any price or quote of these years was used (2026-12-14)

An automated outside reader checked the first version (commit 8bac0cb). Adopted: the 30 departed companies named here in advance, with "within a month" said plainly; error budgets for both questions; the hurdles for the second question, corrected; "didn't hold up" kept apart from "fail"; the weak spots above; separate saved files for these years, so nothing is mixed with round 24's; O16 and the other rules not run at all.

## Changed while preparing the data, before any result

- **The company list's size check (2026-12-14).** Built with the old code, the list passed check 1 (96.9% of today's companies, 28 of 30 departed ones), but 139 listed companies were missing, large ones among them (Domino's, HubSpot, M&T Bank, Waters, Southern Copper). The check compares a company's reported public float with its price times its shares. Many filings give the float in thousands or write it a thousand times too large, and companies with a majority owner have a small float. Over seven years the odd values were outvoted; over four they decide. For this run only, where SEC or the company's own filing names the ticker, a float in the wrong unit is put right and a ratio from 0.05 to 10 is accepted. A guessed ticker must still fit as before. The same rule holds for every company, and no price move, signal or return was looked at.

- **Reused tickers and new parents (2026-12-14).** Asked for a ticker, the price source gives the history of whoever holds it today: "PARA" came back as Parabolic Technologies, not Paramount. Every filer's ticker was asked for as it stood in each quarter; 14 differed, and the seven that matter from 2023 on are now asked for as of their own dates. Companies that moved under a new parent lost their earlier years (ExxonMobil before 2025-06, BlackRock before 2023-10); 24 are joined by name in `scripts/sealed_fixes.py`. The older list has the second fault too (Disney before 2018-04, Cigna before 2018-01, Apache before 2020-04), which is recorded for the earlier rounds and not changed here.

- **Other companies' quotes (2026-12-14).** Filing agents' file names had put tickers such as "D" among companies' earlier ones, so where Palantir had no quotes, Dominion's were taken. A ticker another listed company held that day is no longer used, and DOC is Healthpeak's only from 2024-03-04. One day's download had also stopped partway (2026-09-14) and is now complete.

## Check 2 failed as written (2026-12-14)

| | 2023 | 2024 | 2025 | 2026 | needed |
|---|---|---|---|---|---|
| **Usable quotes** | **94.6%** | **86.7%** | **87.0%** | **91.8%** | 95% |
| Calls and puts agree | 99.2% | 97.7% | 97.8% | 95.4% | 95% |
| Right day | 99.7% | 99.3% | 99.4% | 93.2% | 90% |
| In order | 100% | 100% | 100% | 100% | 98% |

At least 379 of the five hundred have a signal in every cycle (250 needed).

This plan says the rules then aren't scored. Nothing has been scored or rehearsed, and the picks haven't been looked at by name.

Why it failed, looked into afterwards: from September 2023 on the source also lists options nobody bids for, nearly all far from the share price. Up to 2023-08-07 at least 99.1% were usable on every cycle day. The two rules read only the strike nearest the share price, where both the call and the put are usable for 99.75% to 99.90% of companies each year.

On one day, 2026-06-22, the quotes fit neither that day's close nor any other (typically 1% off, against 0.03% to 0.18% on the other 48 days). They look like a snapshot from during the day, so that day's signal partly measures the share's move up to the close.

An automated outside reader, asked before any result, says to keep to the plan's word and not score: a narrower check whose passing values are already known isn't a check. The case for going on is that no result had been seen and the failing quotes are ones neither rule reads.

## Amended before any result (2026-12-14)

Zak chose to amend check 2 and score the two rules once. Still no return, pick or result of these years had been seen.

- **What changes:** the first figure of check 2 counts only the quotes the rules read: the call and the put at the strike nearest the share price, at the expiry nearest 30 days (10 to 60), for each of the five hundred on each cycle day. A side that isn't quoted counts as unusable. The bar stays at 95% in every year. The other figures and bars are unchanged.
- **What this costs:** the figures above already showed that the narrower count would pass, so it no longer tests the data the way the plan meant. The failure as written stays on record and is shown beside every result of this run, here and on any public page.
- **2026-06-22:** that day's quotes are used as they are; nothing is moved or estimated. Beside the results, without a verdict, the same figures with that day's three holdings (O14's from that day; O15's from that day and from the next cycle day, whose signal is measured from it) put into the rule's own five hundred, bought the same way.
- **Kept to:** the scoring command now refuses unless the last check passed, and a marker still refuses a second scoring run. Faults found in the prices and dividends are corrected as check 4 says, for picked and unpicked companies alike, before the picks are read by name.


## What we expect

That the leads shrink, as most do on new years. Giant companies carried SPY for much of this time, which hurts any rule holding fifty companies in equal parts; so a gap to SPY below zero is more likely than not, even where the signal adds something against its own group.

## Checks 2 to 4 after the amendment, before any result (2026-12-14)

**Check 2 as amended passes.** Usable among the quotes the rules read: 99.3%, 99.3%, 99.5%, 99.7% (2023 to 2026; 95% needed). As written, all quotes: 94.6%, 86.7%, 87.0%, 91.8%, a fail. Calls and puts agree 99.3%, 97.7%, 97.8%, 95.4%; right day 99.8%, 99.4%, 99.5%, 93.2%; in order 100%. Every cycle has at least 448 companies with an O14 signal and 379 with an O15 one (250 needed).

The source has no quotes at all for some companies that trade a lot: Snowflake, MercadoLibre, MongoDB, Atlassian and Cheniere in nearly every cycle, and many newer fast growers (Palantir, Coinbase, AppLovin, Reddit and others) in part of them. The rules take the five hundred most traded *that have quotes*, as in round 24, so these are left out. The rules' companies lean older than the market.

**Check 3.** A second share class is no longer taken for an earlier ticker: NWSA had been given NWS's quotes on four cycle days, and GOOGL GOOG's on one. NWSA, GOOGL, FOXA, UAA, ZG and BRK.B now use only their own.

**Check 4, against Yahoo, corrected for every company alike** (`scripts/sealed_fixes.py`, each with its reason):
- Eleven Irish and Swiss companies (MDT, ACN, JCI, CRH, ALLE, ETN, STX, TEL, TT, WTW, WFRD) were booked net of a 25% tax held back; Yahoo's gross amounts are used.
- Another holder's payouts on today's ticker: BNY (a fund's monthly ones, 2023 to 2025), DOC (Physicians Realty's, 2023), SAVE (Spirit paid none), TE.
- Doubled: BG, XEL, LIN. Short or left out: IP (all), CHRD, DVN, EXE, PR, FCX (the same $0.15 every quarter, split unevenly in ours). TDG's $90 special had been booked as a split.
- Spin-off days recomputed from the terms in the filings and the new company's own close: MMM (Solventum), WDC (Sandisk), FTV (Ralliant), APTV (Versigent), FLEX (Nextracker), JEF (Vitesse, missed by our source), LAC (Lithium Americas (Argentina)). Our source had valued most of them from a different price, up to 12 points off on the day.
- Traced and left as they are: LEN 2025-01-21 (Millrose, record date that day), J 2025-05-16 (a dividend paid in Amentum shares), payouts below 0.12% of the price (read as rounding by design), Yahoo's own missing payouts from late 2025, and Yahoo's reuse of PARA, SW and SKYD.
- Not traced: J 2024-09-30 (Amentum, booked as a split; within half a point of the terms), SKYD 2026-10-14 (warrants began trading apart; SKYD is among the five hundred only from 2026-11).

**Check 5, the picks by name (2026-12-14).** O14 picked 660 different companies over 49 cycles and O15 606 over 48; none more than 14 times. All are known, listed companies. Four endings were booked as collapses though the companies were bought: Ansys (Synopsys), Hess (Chevron), Kellanova (Mars) and U.S. Steel (Nippon Steel). None was a pick; all were among the five hundred. They are now settled at the last price. SVB stays a collapse. Every jump over 20% while held is a split, or a move Yahoo shows the same way.

## Result (scored once, 2026-12-14)

**Both rules didn't hold up.** Data check 2 failed as first written and passed as amended before any result (above); that stands beside every figure here.

| | O14 | O15 |
|---|---|---|
| Scored from | 2023-01-05 | 2023-02-07 |
| Grew a year (SPY) | 13.7% (19.7%) | 12.0% (18.1%) |
| **Gap to SPY a year** | **−4.8 points** (−12.7 to +2.8; 6-month blocks −12.1 to +2.2) | **−4.9 points** (−13.1 to +2.8; −12.1 to +1.6) |
| p (3- and 6-month blocks) | 0.89, 0.89 | 0.89, 0.89 |
| Against its own five hundred | +0.04 points (−5.1 to +5.0), p 0.49 | −0.3 points (−4.2 to +3.6), p 0.57 |
| Worst fall, month-end (SPY) | 13.5% (8.3%) | 13.7% (8.3%) |
| Worst fall, by day (SPY) | 17.3% (18.8%) | 17.9% (18.8%) |
| By year | 2023 −17.4, 2024 −5.1, 2025 −2.5, 2026 +1.3 | −16.9, −7.6, −5.8, +7.5 |

- **Verdict:** didn't hold up, not a fail (the ranges reach above zero). The rule is dropped.
- **Second question:** the signal adds nothing. Each rule did the same as buying all the companies it chose from; those grew 13.8% and 12.5% a year, so most of the gap to SPY is holding five hundred companies in equal parts while the largest companies carried SPY.
- **Beside, no verdict:** no costs −3.5 and −3.6 points; without the best company (Micron, Super Micro) −5.2 and −5.9; best tenth against worst tenth −0.3 and +0.1; only companies with no dividend due, against all of those −0.4 and −0.8; without 2026-06-22's quotes −5.5 and −5.9. Falls less: no.
- **Independent check:** a second program, written blind from this plan by an outside reader, made the same picks in all 97 cycles and the same 46,233 signals, and figures within 0.13 points a year (O14 −4.82 against −4.76, O15 −4.98 against −4.91; against its own five hundred −0.02 against +0.04, and −0.40 against −0.33). The small gaps are not traced; none is near a verdict line.

The earlier leads on 2020 to 2022 (+5.2 and +8.3 points) didn't carry over. As said beforehand, "didn't hold up" is a decision to drop the rules, not proof that they harm.
