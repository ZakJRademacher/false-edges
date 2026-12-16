# Stock research, round 24: options on single companies, and option prices as a signal (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a trade, a share or an option. Zak asked for more options tests after round 23.
These nine rules fill the gaps left there: selling options on single companies, selling before earnings, calls after good earnings, and choosing shares by what their options cost.
First version: commit 4a2c77b. This one follows an outside critique made before any quote was used for a rule; see the end.
The list is closed. A rule can only be stopped at its data check, with the reason given.

## What was looked at before writing this

Only which contracts are quoted, never a profit: expiries by weekday, and whether a strike near 0.30 delta exists for the most traded companies on seven Mondays. What that showed:

- From a Monday every company with quotes has an expiry about 25 days away. A Wednesday's expiries are still there on Friday, and a Friday's on Monday.
- **A gap in round 23's O2.** It asked for the next *monthly* expiry. Companies with weekly options often don't have that one among the three the source keeps, so in many months O2 had none of the 50 most traded companies. Recorded in round 23's page. This round picks the expiry by days, not by month.
- The source files a company under the ticker it had that day (FB, not META). Round 23 asked for today's ticker and missed those. This round asks for the old one.
- It has no quotes at all for some companies (Uber, Roku, Snowflake, Zoom). Nothing can be done about that.

## The data

As round 23: DoltHub's free `post-no-preference/options` table (CC BY-SA 4.0, kept private), weekday quotes from 2020-01-06 to 2022-12-30, taken at the close. Report days from the same author's `earnings` table. Share prices are ours. Nothing from 2023 on is asked for.

**Cycle days.** The first is the first quote day of 2020 on which at least 100 of our 200 most traded companies share an expiry 21 to 35 days away. The expiry is the one most of those 200 have (on a tie the nearer to 28 days, then the earlier). The next cycle starts on the first quote day after that expiry that passes the same test. That makes a cycle of about four weeks, with the options held to expiry, so no exit quote is ever needed. Days and expiries are fixed by the calendar before anything else is done.

**The companies.** On each cycle day: companies on our list, ranked by dollars traded a day over the 30 trading days before it (that day left out), that have quotes that day. The 50 highest are "the fifty"; the 500 highest are "the five hundred".
The list is the last quarter's, so companies that died later are on it.

**Chosen and traded at the same close.** The strike is picked from the quotes it is then traded at, as someone would who looks just before the close. That slightly favours O12, whose filter likes quotes that are a little too high. O14 to O16 trade the next morning, so one bad quote can't both pick and fill.

**Gate, by year, no profits shown.** On the five hundred's quotes: at least 95% usable (bid above zero, ask above bid); calls and puts agree within both spreads for at least 95% of pairs near the money, allowing for dividends; the implied share price fits the day it's dated better than its neighbours on at least 90% of days with a 1% move; prices in order across strikes for at least 98%. For O8 to O10: at least 35 of the fifty have the contract, in at least 90% of cycles. For O14 to O16: at least 250 of the five hundred have a signal, in at least 90% of cycles. A rule whose data fails isn't scored.

## The same for every rule

- Buy at the ask, sell at the bid, $0.0065 a share commission each way. Parts of a contract allowed. Expiry: settled at that day's closing share price, at no cost.
- Shares: our usual half-spread, each way (0.05% for the most traded).
- Nothing is borrowed. Cash earns T-bills. Sold puts are covered by cash, sold calls by shares.
- **Ties** go to the lower strike, then to the ticker first in the alphabet. A tenth is rounded down.
- Splits, spin-offs and takeovers as in round 23. A company that stops trading is settled at its last price.
- **Early exercise:** a sold call in the money the day before its company goes ex-dividend, with time value below the dividend, is taken at that day's close. Time value comes from a formula with the option's entry volatility.
- **Daily values** between entry and expiry use the same formula. They affect month-end values and worst falls, not what a trade finally earns. Options still open on 2022-12-30 keep their formula value and don't count in the share won.
- Every rule is also shown at middle prices with no commission, to show what the spread takes.

## The rules

| | Rule | Where it comes from |
|---|---|---|
| O8 | Sell puts on the fifty, covered by cash | Popular income strategy |
| O9 | Own the fifty and sell calls on them | Popular income strategy |
| O10 | The wheel on the fifty | Popular; round 23 only had SPY |
| O11 | Sell a straddle just before earnings | Popular ("sell the volatility crush") |
| O12 | The same, only when the options price a bigger move than the company's last four | Popular filter |
| O13 | Buy a call after a strong report | Calls instead of shares, on the drift after earnings (Bernard and Thomas 1989; Chan, Jegadeesh and Lakonishok 1996) |
| O14 | Buy shares whose calls are dear against their puts | Cremers and Weinbaum 2010 |
| O15 | Buy shares whose calls got dearer against their puts | An, Ang, Bali and Cakici 2014 |
| O16 | Buy shares whose far puts are cheap | Xing, Zhang and Zhao 2010 |

- **O8:** each cycle day, the money is split equally over those of the fifty with a usable put within 0.07 of 0.30 delta at the cycle's expiry. Sell the nearest to 0.30, one for each share the part could buy at the strike. At expiry pay any shortfall in cash, plus our usual cost of selling a share on those assigned.
- **O9:** each cycle day, hold equal parts of the fifty with a usable call within 0.07 of 0.30 delta, bought at that close; sell that call on every share. Shares called away at expiry turn into cash until the next cycle day; the rest are kept and evened up to the new fifty.
- **O10:** fifty equal places. An empty place sells O8's put on the most traded of the fifty that isn't already in another place. If the share ends below the strike, it takes the shares at the strike, then sells O9's call each cycle, even if its strike is below what was paid, until they are called away. With no usable call it just holds the shares. A place holding shares keeps them when the company leaves the fifty.
  Each new put gets a fiftieth of the account, or the free cash divided by the empty places if that is less.
- **O11:** companies trading at least 1.5 million shares a day over 30 days, report days as planned on the entry day (from 2021-04-22). On the last quote day before the news, Wednesday for Friday or Friday for Monday as O5 did: sell the call and put at the strike nearest the share price (within 5%) in the first expiry at least 10 days away. Buy both back on the first quote day after the news.
  A leg not quoted that day is estimated between the strikes around it, as O5; outside them it costs its exercise value plus the entry's spread. Result: profit as a share of the share price, because a premium can be tiny. Also run: as a share of what was received; held to expiry; only trades closed at real quotes.
  The entry and exit days are set by the planned report day, even if the report then moved. A short straddle has no limit to its loss, and a broker would ask for margin; neither is in the result. Most people use the expiry right after the report. Ours is about 16 days away, the nearest the source keeps, so less of its price is about the news.
  **Estimated exits are checked first:** real exit quotes are hidden and predicted from the others, split by how far the share moved. The typical error and lean are written below before the run.
- **O12:** O11's trades where the straddle's middle price over the share price is larger than the average size, up or down, of the company's last four report moves. It is also shown beside the trades it turned down. A report move is the share's change from the last close before the news to the first close after it. Reports with no known hour don't count. Fewer than four known: no trade.
- **O13:** a strong report is one whose move, less SPY's, is in the top tenth of all reports by companies on our list in the 91 days before it. On the first quote day after that first close, within three trading days: buy the call nearest the share price (within 5%) in the expiry nearest 49 days away (35 to 65). Hold to expiry. Result: return on the price paid. Shown beside the same exposure in shares (the call's delta times the share's move, over the same price paid), and the same call bought after *every* report with a known hour.
  Past report days are history, so this one starts in 2020, with whatever the table has of the 91 days before. Its first report is from late January 2020, and no report counts as strong until 30 are known.
- **O14 to O16** use the five hundred. Each cycle day's closing quotes give the signal; the tenth with the best signal is bought at the **next day's open** in equal parts and held until the day after the next cycle day. The expiry is the one nearest 30 days away (10 to 60). Volatilities are worked out by us from middle prices with the dividends that go ex before the expiry taken out of the share price, because the source doesn't say whether its own do. (Nearly all such dividends are announced by then; we can't check each.)
  - **O14:** highest call volatility less put volatility at the strike nearest the share price (within 5%).
  - **O15:** highest change since the last cycle day in that same difference. A company needs both days.
  - **O16:** lowest smirk: volatility of the put whose strike is nearest 95% of the share price (80% to 95%), less that of the call nearest the share price (within 5%).
  - Each is also shown against the five hundred with a signal, bought the same way in equal parts. That is the fairer test of the signal; SPY is the test of whether it's worth doing.

## How they are judged

- **Tries:** 117 so far, 126 with these. The bar moves to p at most 0.0002 at two block lengths.
- **Three years can't prove anything at that bar,** so no rule here can pass. Accounts (O8 to O10, O14 to O16) are judged by months against SPY, O11 to O13 trade by trade in weekly blocks. *Fail:* the whole 95% range below zero at both block lengths; for O11 and O12 also when only trades closed at real quotes are counted. Otherwise *inconclusive*. Each rule has one main test; the other versions carry no verdict.
- **O8 to O10 also against the same shares held the same way without options.** That separates what the options did from which companies they were.
- **Falls less?** The usual second question is answered for the accounts: worst fall by month-end at most two thirds of SPY's and a Sharpe ratio at least as high, with the worst daily fall shown beside it.
- **Worth a second look** (set now, because something will look good by luck): at real prices the average is above zero (for accounts, above SPY), it stays so without its best company, and it is above zero in at least two of the three years. For O14 to O16 it must also lead its own five hundred. That isn't evidence of an edge. It only earns a question to Zak: run it once, unchanged, on the sealed years from 2023 on?
  It's a low hurdle: if the three years were coin flips, about 42% of worthless rules would clear the first and third conditions. O11 and O12 have two years, and both must be above zero.

Reported for each: trades, share won, average, middle spread, the same at middle prices, and by year.

## What we expect

O8 to O10 make most of what the shares make, less in good years, and don't beat SPY. O11 earns a little at middle prices and loses it to the spread; O12 no different. O13's calls lose more than the shares gain. O14 to O16 show little: the studies' years end in 2005 to 2011, and others have found their results shrinking since.

## Changed before anything was run (2026-12-13)

An automated outside reader checked the first version. Adopted: O11 and O12 measured against the share price, with a "fail" needing real exit quotes too; a test of the estimated exits; O13 compared with the same exposure in shares; exact rules for ties, expiries and the gate; the volume window ending the day before;
O16 at 10 to 60 days; the true chance of a worthless rule reaching a second look.

Changed while the code was written, before any profit: cycle days are counted on our 200 most traded companies instead of the whole list, because the whole-list question took the source minutes each time. Accounts that sell options start at a day's close, while SPY is counted from that day's open, as in round 23: one day's move, 1.0% on 2020-01-06, or 0.3 points a year against the rules.

Changed after the quotes were in and checked, still before any profit:

- **Tickers of the day.** Each company is asked for under the ticker it had then (`option_cycles.RENAMED`). Every one was checked by price. After a rename the source often has nothing for some weeks, which leaves small gaps.
- **Every company's options against our share price,** all 37 cycle days: 22,435 comparisons, 45 off by more than 3%. One was the wrong company. "HR" was Healthcare Realty until July 2022, but our prices under HR are those of Healthcare Trust of America, which bought it and took the ticker. HR is left out until 2022-07-21. Most of the others were one-off payouts, which led to the next point.
- **One-off payouts.** When a company pays a special dividend or spins a part off, the strikes of its options are lowered, so nobody with an option gains or loses by it. The first version treated these as ordinary dividends, which charged put sellers for falls that never hurt them. Now a payout of at least 0.5% of the price and 1.7 times the smallest of the last four (or the first) is looked up in the last cycle day's quotes before it: when less than half of it is priced in, options are protected from it. That gave a clean split: Costco's extra dividend -0.03, IBM's spin-off 0.00, CME's yearly one 0.85 to 0.99.
  Where a payout is part ordinary and part one-off, all of it counts as one-off.
- **Wrong dividends.** 14,946 payouts of 787 companies since 2016 were compared with Yahoo's. Our source books some twice (Annaly, SL Green, Federal Realty), leaves some out (all of International Paper's) and has some that never happened. It also adds the dividends of a ticker's last owner to the company that has it now: BNY (Bank of New York, with a bond fund's), DOC (Healthpeak, with Physicians Realty's) and COR (AmerisourceBergen, with CoreSite's). An audit of O14's picks by name showed those, BNY being picked 30 times out of 37. `scripts/payouts.py` corrects the ones from 2020 to 2022. 142 companies have no history at Yahoo; they were only checked for paying too often.
  Earlier share rounds used the uncorrected ones. Doubled and missing dividends nearly cancel (71 points too much, 65 too little, over some 5,500 company-years). The mixed histories don't: BNY, DOC, COR and HR were each shown 2 to 7 points a year too high. On average that is about 0.02 points a year for a share rule, and about 0.1 for a rule holding one of them among 50, always in the rule's favour. No share rule passed, and taking a gain away can't make one pass. Whether a "can't tell" would become a fail wasn't checked.
- **The gate.** All passed. Usable quotes 97.5%, 98.9% and 99.1% by year; calls and puts agree 99.6%, 99.2% and 99.7%; right day 98.8%, 99.9% and 99.4%; in order 100%. Of the fifty, at least 43 have the put and 43 the call in every one of the 37 cycles. At least 437 of the five hundred have a signal each time (386 for O15).
- **Estimated exits (O11, O12):** 21,451 real quotes hidden and predicted: typical error 2.1% of the price, lean +0.6%, and no worse after big moves (1.8% and +0.4% when the share moved 8% or more). 954 exits are at real quotes, 236 estimated, 24 at exercise value. Of 2,002 planned trades 788 had no usable straddle, so 1,214 are left.
- **O12 hardly filters.** A straddle about 16 days long prices in more than one day's move, so it keeps 1,086 of the 1,156 trades with four known moves. The rule stays as written. Added, with no verdict: the half of the trades with the dearest options against the usual move beside the cheapest half.
- **O14 to O16 lean towards companies with a dividend coming.** The volatility formula doesn't know that a call may be used early for a dividend, which lifts the middle O14 signal of those companies by about half a point. Added, with no verdict: the same rules among companies with no dividend due only, and how many of the picks had one.
- **Which companies the source covers.** It appears to follow the members of the big US indexes: Tesla, Moderna and Enphase first appear about when they joined the S&P 500, and Uber, Roku and Snowflake never do. So some of the most traded shares of those years are missing here until late or altogether.

Not adopted, and why:

- *Choosing a contract one quote day and filling it the next.* The source picks its strikes again each time, so many would be gone, and which ones depends on how the share moved.
- *Early exercise of sold puts.* With rates near zero for most of these years it is rare, and the seller pays the same amount at that moment.
- *Weekly signals and weights by open interest for O14, two separate rankings for O15.* The source has no open interest. These are simpler versions of the studies' signals, so a failure here doesn't refute the studies.
- *Takeover terms read from filings.* The last price is used, as in round 23.

## Results (run once, 2026-12-14; docs/stock-round24.json). Checked by another program the same day, two corrections

SPY grew 7.8% a year over the accounts' days and fell 33.8% at worst by day, 23.9% by month-end. Costs and real bid and ask prices are in, taxes aren't.

**Selling options on the fifty most traded companies**

| | Rule | Grew a year / SPY | Average yearly gap (95% range) | The same shares, no options | At middle prices | Worst fall, month-end / daily | Won / chance of ending worthless | Verdict |
|---|---|---|---|---|---|---|---|---|
| O8 | Puts | 0.1% / 7.8% | -8.9 (-19.6 to +1.7) | 7.5% | 2.2% | 16.8% / 25.2% | 76% of 1,795 / 70% | inconclusive |
| O9 | Shares and sold calls | 3.6% / 7.8% | -4.5 (-9.4 to +0.3) | 5.3% | 5.5% | 25.2% / 29.5% | 75% of 1,762 / 70% | inconclusive |
| O10 | The wheel | 6.0% / 7.8% | -2.9 (-10.3 to +4.7) | 7.3% | 7.9% | 17.4% / 24.1% | 75% of 1,808 / 70% | inconclusive |

**Around earnings** (O11 and O12: profit as a share of the share price; O13: return on the price paid)

| | Rule | Trades | Average (95% range) | At middle prices | Won | By year | Verdict |
|---|---|---|---|---|---|---|---|
| O11 | Sell a straddle before the news | 1,214 | -2.0% (-2.4 to -1.5) | -0.2% (-0.5 to +0.1) | 34% | 2021 -1.4, 2022 -2.4 | **fail** |
| O12 | Only when the options look dear | 1,086 | -1.9% (-2.4 to -1.4) | -0.2% (-0.5 to +0.1) | 34% | -1.2, -2.4 | **fail** |
| O13 | Buy a call after a strong report | 949 | -21% (-46 to +7) | -13% | 28% | 2020 +21, 2021 -37, 2022 -50 | inconclusive |

**Option prices as a signal for shares** (O14 and O16 against 7.5% a year for SPY, O15 from February 2020 against 7.1%)

| | Rule | Grew a year, first run | Corrected | All companies with a signal | Average yearly gap to SPY (95% range) | Without its best company | Worst fall, month-end / daily | Gap by year | Verdict | Second look |
|---|---|---|---|---|---|---|---|---|---|---|
| O14 | Calls dear against puts | 11.6% | 12.0% | 9.1% | +5.2 (-5.1 to +15.0) | +4.4 | 30.0% / 42.1% | -2.9, +1.0, +12.3 | inconclusive | yes |
| O15 | Calls got dearer | 14.8% | 15.3% | 9.7% | +8.3 (-4.2 to +20.4) | +4.8 | 31.0% / 43.1% | -4.3, +11.4, +14.8 | inconclusive | yes |
| O16 | Far puts cheap | 7.0% | 7.4% | 9.0% | +1.0 (-8.6 to +10.5) | +0.6 | 26.2% / 39.6% | +1.0, -10.8, +6.6 | inconclusive | no |

- **None of the nine beats the market reliably, and two lose reliably.** O14 and O15 grew more than SPY, but the ranges include zero. None falls less in the sense of the second question either: the accounts' worst month-end falls are above two thirds of SPY's.
- **Selling options cost more than it brought.** Each of O8 to O10 earned less than the same shares without options: 7.5% against 0.1% a year for puts. None of those three gaps is reliable by itself (the ranges include zero).
- **They won three trades in four and still earned less.** The losses are bigger than the wins, and 2020 and 2021 were years of big rises that a sold option gives away. The 70% beside it is one less the option's delta, roughly its chance of ending worthless. A trade can also win when the share ends a little past the strike, because the premium is kept, so 75% against 70% isn't an advantage.
- **O11 and O12 lose mostly to the spread.** At middle prices, commissions still paid, they are 0.2% down, which can't be told from zero. The filter doesn't help: the trades it turned down did as badly (-2.0% on 70), and the half with the dearest options did no better (-2.2%) than the cheapest half (-1.7%). Held to expiry O11 loses less (-0.8%, -1.4 to -0.1).
- **O13 did no better or worse than the same exposure in shares:** -21.2% against -22.5%, and the range of the difference is wide (-24 to +44). The shares themselves fell 1.1% on average after the strong reports. Calls after *every* report did the same (-21% on 10,971), so a strong report added nothing.
- **O14 and O15 earn the question, not the claim.** Both clear the hurdle set beforehand: ahead of SPY, still ahead without GameStop, ahead in two of three years, ahead of their own five hundred. Their p values are 0.15 and 0.10, where the bar is 0.0002. They also fell further than SPY (30% and 31% by month-end against 24%).
  O14's lead leans on companies with a dividend due, where the signal is known to be lifted: among companies with none due it trailed its group by 1.2 points a year. O15's held there (+4.4, -4.6 to +14.3). Neither leads the opposite tenth reliably (+1.8 and +4.7).

## The second program (2026-12-14)

An outside program was written from the rules alone, with the prepared inputs but without my program or any result. It found two faults of mine:

- **Paid takeovers were charged as collapses.** O14 to O16 took the 30% loss meant for companies that stop trading for no known reason, also for buyouts. The earlier rounds' code knows the difference; this round's runner left that step out. Nineteen companies stopped trading while one of the groups held them: 17 were bought out or merged, two changed ticker. Four were among the picks (IHS Markit, Maxim, Twitter, Xilinx). Worth 0.4 to 0.5 points a year.
- **Some straddles were closed at exercise value although real quotes existed.** Two equal prices were compared after scaling and differed in the last decimal. Twelve exits changed, and O11's average went from -1.98% to -2.01%.

The figures first scored are kept in the results file ("first_run"). Nothing else was changed, and no verdict or second look moved. The exits are now 962 at real quotes, 240 estimated, 12 at exercise value.

| Grew a year, counted by months | O8 | O9 | O10 | O14 | O15 | O16 |
|---|---|---|---|---|---|---|
| Mine, corrected | 0.14% | 3.56% | 5.96% | 11.98% | 15.28% | 7.42% |
| The second program | 0.14% | 3.56% | 5.96% | 12.04% | 15.19% | 7.41% |

| Average trade | O11 | O12 | O13 |
|---|---|---|---|
| Mine, corrected | -2.0% of 1,214 | -1.9% of 1,086 | -21.2% of 949 |
| The second program | -2.0% of 1,214 | -1.9% of 1,087 | -21.2% of 950 |

O11's trades are the same 1,214 in both. The difference of one trade in O12 is APA on 2022-08-03; why it, O13's one trade and O15's 0.1 points differ was not traced. The second program worked from inputs this project had already cleaned, so it can't find a fault in those.
