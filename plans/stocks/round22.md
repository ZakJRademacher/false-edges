# Stock research, round 22: claimed ways of picking companies (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a share. The seven rules come from the closed list in round 21's plan; none is added or dropped.

## What is the same for every rule

- **Companies:** the rebuilt list with dead companies in it, as rounds 16 and 17: price at least $5 and $10 million traded on a median day. Each quarter's list holds 1,345 to 1,816 companies with a known market value; each rule names its own cut.
- **Figures:** from reports filed before the buying day; figures more than 200 days old count as missing, yearly ones more than 460. *Debt* is long-term debt without the part due within a year, plus debt due within a year (one tag, or the long-term part due plus short-term loans);
  a company with no debt tag at all is missing, not zero, unless its balance sheet shows total current liabilities, when it has none. *Operating profit* is the reported line, else pre-tax income plus interest. *Cash* includes short-term investments.
- **Trading:** picks are made after a close and bought at the **next** open. Each side costs half the usual bid-ask gap for a company of that size, as in earlier rounds. Equal amounts in each holding; empty places earn T-bills.
- **Endings:** a takeover pays the last price. Any other ending loses 30%; a second run with no loss is also judged, and the harsher verdict counts.
- **Market:** SPY over exactly the same days, bought at the same open. Data ends 2022-12-30; the sealed years stay sealed.
- **Yearly rules run as four equal parts**, renewed a quarter apart, so one lucky or unlucky buying date can't decide the result. All four start with the first picks, are renewed after 3, 6, 9 and 12 months and then yearly, and are never evened up.

## The rules

| | Claim | Published | What was claimed | Tested |
|---|---|---|---|---|
| P1 | Magic Formula (Greenblatt) | 2005 | about 22.9% a year for companies over $1 billion against 12.4%, 1988 to 2004 | 2016-04 on |
| P2 | Trend Template (Minervini) | 2013 | his own trading: 334.8% in the 2021 US Investing Championship | 2017-02 on |
| P3 | Copy Berkshire's ten largest holdings (Faber) | 2009-11 | about 10 points a year over the market, 2000 to 2008 | 2016-02 on |
| P4 | CAN SLIM, as AAII screens it, without the float limit (O'Neil) | 1988; screen 1998 | 12.2% a year in price against 5.7%, 1998 to 2023 | 2017-02 on |
| P5 | Trending Value (O'Shaughnessy) | 2011 | 21.2% a year against 11.2%, 1964 to 2009 | 2016-10 on |
| P6 | Episodic pivot (Kullamagi) | 2021-01 | "tens of millions" made; winners of up to 30 to 50 times the risk | 2021-02 on |
| P7 | Dogs of the Dow (O'Higgins) | 1991 | about three times the Dow's return over two decades | 2016-01 on |

- **P1:** companies worth at least **$1 billion**, without financials and utilities (SEC industry codes 6000 to 6999 and 4900 to 4949; the codes are today's). Rank by operating profit over enterprise value, and by operating profit over (net property + net working capital). Working capital is current
  assets less cash, less current liabilities other than debt, and never below zero. Enterprise value is market value plus debt plus preferred stock less cash. Both ranks are added, ties to the larger company; the 30 best are held a year. Left out: no operating profit, a figure missing, or capital or enterprise value at or below zero.
- **P2:** the whole list. At each month end, all of: price above its 50, 150 and 200-day averages; the 50-day above the 150 and the 200; the 150 above the 200; the 200-day higher than 21 trading days before; price at least **30%** above its lowest and within 25% of its highest close in 252 days (the 2013 book's figures;
  a later book says 25%, also run); strength in the top 30% of the list. *Strength* is two fifths of the last 63-day return plus a fifth of each of the three before it (the usual stand-in for a formula that isn't public). Hold the 50 strongest that pass, a fiftieth each.
  **Our additions:** the number held, and selling when it no longer makes the list at a month end; he sells by eye and with tight stops.
- **P3:** Berkshire's original quarterly 13F filings. Rows added up by company across managers and share classes, rows with a put or call entry dropped; the ten largest by value, a tenth each, traded at the open of the first trading day at least 50 days after the quarter's end, or the first open after filing if that is later.
  A holding that has stopped trading by then is replaced by the eleventh. Reports run from 2015-12-31 to 2022-09-30; later amendments that reveal hidden holdings are not used.
- **P4:** the whole list. At each month end, all of: the latest quarter's earnings per share (continuing operations, diluted) up at least 20% on the same quarter a year before; that growth faster than the quarter before's; the year-ago quarters above zero; yearly earnings per share higher in each of the last five years than the
  year before, and growing at least 25% a year over them, the first above zero, all restated for later splits; the last twelve months' at least the latest fiscal year's; price at least 90% of its 252-day high; 252-day return in the top 30% of the list. Five institutions: taken as met. Equal amounts in all that pass, at most a tenth in any one; the rest in T-bills.
- **P5:** every company worth at least $200 million. Six measures as yields, so a loss ranks worst instead of missing, each ranked from 1 to 100: book value, earnings, sales and operating cash flow over market value; operating profit before depreciation over enterprise value (not for industry codes 6000 to 6999); and dividends over market value
  less the past year's growth in shares. A missing measure is ignored; fewer than three, left out. The cheapest tenth by the average; of those, the 25 with the best 126-day return, held a year. Financials stay in, as in the book.
- **P6:** any company on the list. Opens at least 10% above the last close (split-adjusted), after a 63-day return of at most 25% ("hasn't rallied"), and trades at least its average day's volume of the last 50 days in the first 30 minutes. Buy that day when the price passes the first **60** minutes' high (he names 1, 5 and 60), at that high plus a cent, or
  the bar's open if higher; otherwise no trade. Stop at the lowest price of the day so far. Sell at the next open after a close below the 20-day average, once that average is above the stop. Size: 1% of the previous close's account value between price and stop, at most 20% in one company and 100% in all; first come, first served, then the largest volume ratio.
  5-minute bars for the buying day, daily after. A stop fills at its price, or at the open if it opens below, and pays the half-gap too; when one bar holds both the purchase and the stop, the stop counts.
  He looks for surprising good earnings; we take any gap, since the surprise can't be checked for every company. Also run: 2016-04 to 2021-01 as the earlier years; the 50-day average.
- **P7:** at the last close of each year, the ten highest yields among the 30 Dow companies, a tenth each, for a year. Yield is the latest regular dividend times payments a year over price; zero once a payment is more than half an interval late (Boeing and Disney in 2020). Members by date from the index's published changes. The first picks, at the end of 2015, use Yahoo's 2015 prices and dividends.
  Also against DIA, the Dow itself, and the "Small Dogs", the five cheapest by share price. **Not** in four parts: the rule is tied to the year's end.

## How they are judged

With round 21's own `settle` and verdict (its question 2), with the same bar, p at most 0.00021 (117 tries). Rules traded by day (P6) use weeks, the others months. The claimants' own years come before our company data, so question 1 can't be answered here. There is no second test except for P6, so: "beats" needs its whole range above zero at both block lengths, p under
the bar at both, and a worst fall within 5 points of SPY's; "fail" needs the whole range below zero; the rest is inconclusive. With seven years or fewer, a real edge of 3 points a year would most likely read "inconclusive".

Also reported: P1, P2, P4 and P5 against their own list held in equal parts, since SPY leans on the largest companies; without its best company; with no trading costs; how often it traded.

## Data check, before scoring

Picks are made first and saved. Then, with no returns shown: names everyone would recognise; each holding's odd price jumps against its filings; each ending against later prices; Berkshire's holdings matched by hand to tickers; the Dow's members and dividends; how many companies pass each step of each rule.

## What we expect

P1 and P5 trail in 2016 to 2021 and lead in 2022. P2 and P4 swing more than the market and end near or behind it after costs. P3 depends on Apple. P7 falls less and earns less. None is expected to clear the bar.

## Changed before anything was picked (2026-12-13)

An automated outside reader checked the rules against their sources and the accounting tags against raw filings (first version: commit 7673337). Adopted: debt, operating profit, cash flow and sales from more tags, because large companies had none (Exxon and AT&T showed no debt, Intel no cash flow); missing debt no longer counts as zero; each rule's own list instead of the
1,000 largest; P5's missing measures ignored, share count growth for buybacks; P4's twelve-month test and plain 252-day strength; P2's 30%; P7's current dividend rate; P6's 60 minutes; how 13F rows are added up. Our prices begin on 2016-01-04, so P2 and P4, which need a year of them, start in 2017-02 and P5, which needs six months, in 2016-10.

## What the data check found, and what was changed (2026-12-13, before any return was computed)

The daily moves of 2,832 tickers were compared with a second source, and the whole list was scanned for false jumps and endings. All fixes are in `scripts/claim_prices.py`, each with its terms.

- **53 days with a wrong price move corrected.** Our price source books many spin-offs as odd splits or leaves them out (Armstrong, CNX and Silgan looked as if they had halved; Whiting seemed to gain 4,842% on leaving bankruptcy). Each move was worked out again from the terms and the new share's own price.
- **Seven tickers that went on as the buyer's** (CCE, GCI, TAL, TIVO, CADE, TCF, FOX): the bought company now ends on its own last day.
- **Five renames** that had been booked as endings, 20-odd known takeovers that would have been charged a 30% loss, and one company priced as another (Monitronics).
- **Commodity funds** (oil, gold, currencies) counted as companies, because they file like one. They are out of every list. P5 had "bought" the US Oil Fund as a cheap company.
- **The Dow's yields** now come from dividends as paid, except DuPont, DowDuPont and United Technologies, typed from their reports.
- **P6's stops:** all 417 sales were compared with the day's other prices. Five fell far from both closes, all on real days of wild trading.
- **Earlier rounds:** about 42 of 75,000 past holdings touch one of these faults, so no earlier verdict is in doubt, and they were not rerun. Two household names, Dow Inc. and KAR, were also missing from those rounds' lists.

What stays imperfect: a spin-off from a company that no longer trades, if the second source has dropped it and it was too small for the scan.

---

Results go below this line after the run.

## Results (scored once, 2026-12-13; docs/stock-round22.json). Checked by a second program the same day

**None of the seven beats the market, and none complements it.** All seven are inconclusive on the first question: every range holds zero. None is reliably worse either.
All of these years come after the claims were published.

| | Years | Grew a year, rule / SPY | Average gap a year (range) | Worst fall, rule / SPY | Without its best company |
|---|---|---|---|---|---|
| P1 Magic Formula | 2016-04 on | 3.9% / 11.6% | -6.7 (-13.2 to +0.3) | 30% / 24% | -7.3 (HP) |
| P2 Trend Template | 2017-02 on | 13.3% / 11.0% | +4.5 (-14.1 to +27.8) | 33% / 24% | -0.7 (GameStop) |
| P3 Berkshire's ten largest | 2016-02 on | 9.0% / 12.5% | -2.6 (-9.1 to +3.5) | 31% / 24% | -5.0 (Apple) |
| P4 CAN SLIM | 2017-02 on | 1.5% / 11.0% | -10.3 (-20.1 to +0.4) | 7% / 24% | -10.9 (LGI Homes) |
| P5 Trending Value | 2016-10 on | 8.2% / 11.5% | -1.0 (-13.6 to +11.4) | 50% / 24% | -1.6 (Morgan Stanley) |
| P6 Episodic pivot | 2021-02 on | -1.8% / 2.8% | -4.3 (-32.3 to +25.8) | 28% / 24% | -8.3 (Virgin Galactic) |
| P7 Dogs of the Dow | 2016 on | 9.4% / 11.5% | -2.0 (-10.0 to +6.3) | 26% / 24% | -3.8 (Chevron) |

- **P2 is the only one ahead,** and the lead is GameStop. Without it the rule grew 8.8% a year. Earlier rounds' best averages rested on GameStop too.
- **P1 trailed its own list too:** 5.8 points a year behind the same large companies held in equal parts (-10.9 to -0.5). Ranking them by the formula did worse than not ranking them.
- **P4 found almost nothing to buy:** 2.2 companies on average out of a possible ten, so most of the money sat in T-bills. That explains both the small fall and the small return.
- **P6** made 131 trades after publication; 34% won before trading costs, 31% after. Before publication (2016-04 to 2021-01) it grew 3.2% a year against 15.1%. Only 23 whole months follow the publication, too few for the second question.
- **Costs weren't the reason.** With free trading every gap stays inconclusive, and six of the seven stay negative. P2 gains the most, 2.3 points.
- **What this can't show.** Seven years or less. The authors' own years come before our data, so whether their claimed results show up there wasn't tested. P2, P4 and P6 are fixed rules taken from traders who also use judgement.

## Second program (2026-12-13)

Written from the plan, the saved picks and the cleaned prices, without seeing these results. Growth, gaps, worst falls and verdicts match for all seven rules: the largest difference in growth is 0.1 points.

- P5 first came out at 5.8% instead of 8.2%. My instructions to the checker had the four parts waiting in T-bills for their turn, where this plan starts all four at once. Run on the plan's schedule, the checker's program gives 8.2% and a gap of -1.0, as here.
  It also shows how much P5 depends on its buying dates: 2.4 points a year from that alone.
- Choosing P2's companies itself, it agreed on all but 35 of 3,543, always the last name on the list, and 12 of those had too little price history in what it was given.
- 29 of 30 random price files equal the raw ones; the other is a repaired spin-off.
- "Best company" depends on how profit is shared out. Counting real profit in the account, the checker names Stamps.com for P1, Hibbett for P5 and Merck for P7. The result without the best company is about the same either way.
- Not checked: which companies P1, P3, P4, P5 and P7 should have held, and P6's purchases from the 5-minute bars.
