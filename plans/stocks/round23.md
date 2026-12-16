# Stock research, round 23: claimed option edges at real bid and ask prices (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a trade. The seven rules come from the closed list in round 21's plan; none is added or dropped.
First version: commit b08b050. This one follows an outside critique made before any quote was used for a rule; see the end.

## The data

DoltHub's free `post-no-preference/options` table: real bid, ask, implied volatility and delta by day, company, expiry and strike, from 2019-02-09. Licence CC BY-SA 4.0; kept private, no rows republished. Read through the site's own query page, nothing after 2022-12-30.
Its source isn't named, so it has to pass a gate first. Earnings days come from the same author's `earnings` table, from 2020-01-22. Share prices are our own, as traded.

What it can't show: prices inside the day, options that expire within days, options of a year or more.

**Which day a quote belongs to.** Quotes are saved on Saturdays in 2019 and on Mondays, Wednesdays and Fridays later. A Saturday's quotes are Friday's close: they are dated to the last trading day before, for prices, days to expiry and months.

**Gate, before any rule is run (no profits shown), by year and for March 2020 alone:**

1. SPY has quotes for an entry in at least 90% of the months from 2019-03 to 2022-12.
2. Of the quotes a rule would use, at least 95% have a bid above zero and an ask above the bid, and a bid no lower than exercise value less the spread.
3. Calls and puts agree with the share price, allowing for interest, dividends and early exercise: price - dividends - strike <= call - put <= price - strike discounted to today, within both spreads, for at least 95% of pairs near the money. SPY and the companies apart.
4. **The right day:** the share price those pairs imply fits that day's close better than the trading day before's or after's, on at least 90% of days when the closes differ by 1% or more.
5. Prices fall with the strike for calls and rise for puts, for at least 98% of neighbouring strikes (middle prices, within the spread).
6. Under 5% of SPY quotes near the money are exactly the same as in the snapshot before.
7. *Changes* in SPY's implied volatility about 30 days out follow changes in VIX: correlation at least 0.8.
8. The chosen strike misses the named delta by 0.03 or less, typically.
9. Exits: at least 90% of trades can be closed from a quote as the rule says.
10. For the company rules, at least 100 companies a month with a usable pair.

A rule whose data fails is reported as "couldn't be tested", with the reason, and isn't scored.

## The same for every rule

- **Prices:** buy at the ask, sell at the bid, $0.0065 a share commission each way ($0.65 a contract). Parts of a contract are allowed, so the size of the account doesn't matter. Held to expiry: settled against the share price at that day's close, no cost.
- **A missing exit never drops a trade.** Use the next quote within five trading days. Failing that, O1 is held to expiry; elsewhere bought options get their exercise value, and sold ones pay it plus the entry's spread. Counted and shown.
- **Splits:** prices are as traded; a split between entry and expiry multiplies the number of shares and divides the strike. A company taken over in between settles at its last price.
- **Early assignment:** a sold call that is in the money the day before SPY goes ex-dividend, with time value below the dividend, is assigned at that day's close.
- **Money:** cash earns T-bills. Nothing is borrowed. A rule that sells puts keeps the strike in cash.
- **Delta:** the strike whose delta is nearest the named one, and within 0.07 of it; otherwise no trade that month.
- **Month-end values:** the middle of that day's quotes; if there are none, a formula price from the option's last implied volatility and that day's share price.

## The rules

| | Claim | Published | What was claimed | Tested |
|---|---|---|---|---|
| O1 | 45-day strangle closed early (tastytrade) | 2015-03 | 83% of 262 SPY strangles won, sold every five days; the monthly 45-day rule tested here is from their five-fund study | 2019-03 on |
| O2 | Cheap and dear straddles (Goyal, Saretto) | 2009 | cheapest tenth minus dearest: 21.9% a month at middle prices, 4.1% after the whole spread, 1996 to 2005 (2007 draft) | 2019-03 on |
| O3 | 30/10 put spread (Option Alpha) | 2021-11 | 93% of trades won over five unstated years | 2019-03 on |
| O4 | The wheel (QuantConnect) | 2024-09 | Sharpe 1.083 against 0.70 for SPY | 2019-03 on |
| O5 | Selling calendars into earnings ("Volatility Vibes") | 2025-02 | 66% won, 7.3% of the price paid on average, 7,313 trades | 2020-02 on |
| O6 | Buying straddles before earnings (Gao, Xing, Zhang) | 2018-09 | 2.60% from three days before to the report day, 3.34% in the most traded | 2020-02 on |
| O7 | Deep one-year calls instead of shares (Ayres, Nalebuff) | 2010 | two-to-one exposure for under 2 points a year above T-bills | an illustration only |

- **O1:** SPY. First quote day of each month: sell the put and the call nearest 0.16 delta in the expiry nearest 45 days (30 to 60 allowed). Size: one for each share the account could buy at the put's strike. Buy both back at the first quotes when that costs half of what was received or less, or when 21 days or fewer are left.
  The cash covers the put, not the call: the call side's worst loss is shown. Also run: held to expiry.
- **O2:** every company on our list with quotes. Sort on the first quote day after each month's third Friday; trade on the **next** quote day, within seven days. Only the next monthly expiry. The call and put at the strike nearest the share price, within 5% of it.
  Sort by the logarithm of past volatility (252 daily returns) over implied volatility (average of the two). Buy the highest tenth, sell the lowest, hold to expiry. A bought straddle returns payoff / ask - 1, a sold one 1 - payoff / bid, which can lose more than 100%. A month is the average of the bought tenth plus the average of the sold.
  Also run: bought side only, at 5% of the account a month, the rest in T-bills; and at middle prices, to show what the spread takes.
- **O3:** SPY. When nothing is open: expiry nearest 30 days (20 to 45 allowed), sell the 0.30-delta put and buy the 0.10-delta put. The most it can lose (the gap between strikes, less what was received, plus commission) is 10% of the account. Hold to expiry.
- **O4:** SPY. Sell the put with the highest strike at least 5% and at most 8% below the price, nearest expiry **more than** 30 days away, for as many shares as the cash covers. If it ends below the strike, take the shares, then sell calls with the lowest strike at least 5% above the price (at most 8%), same expiry rule, until they are called away. Repeat.
  The author's own code sells a fifth of that size; ours uses the cash in full.
- **O5:** companies trading at least 1.5 million shares a day over 30 days. On the last quote day before the report, at most 4 days ahead: implied volatility about 30 days out at least 1.25 times the last 30 days' actual volatility (Yang and Zhang's measure, from daily open, high, low and close), and falling by at least 0.00406 a day from the nearest expiry to 45 days, read off a straight line between expiries, calls and puts averaged.
  Sell the first expiry's at-the-money call after the report, buy the same strike about 30 days later. Close both on the first quote day after the report. 6% of the account a trade, at most 10 open, the most traded first. **Our nearest expiry is often two weeks away, so this may rarely trigger.** The test isn't loosened to get more trades: under 100 is "too few to judge".
- **O6:** every company on our list with quotes and a report day. Buy the at-the-money straddle, 10 to 60 days to expiry, expiring after the report, on the quote day nearest three trading days before it (two to five allowed), with the call and put weighted so that their deltas cancel. Sell on the report day's quotes, whatever the hour, as the paper does; if there are none that day, the last before. Also run: always the last quotes before the news could have come out; and at middle prices.
- **O7 isn't scored.** The claim is that financing is cheap, and a formula price assumes the answer. Shown instead: what the financing of a 15-month call at half the share price works out at with volatility at 1, 1.5 and 2 times Cboe's one-year VIX.

**Report days may be final, not planned.** Where the table's history lets us read the calendar as it stood before entry, that is used. Where it doesn't, O5 and O6 are marked "known dates", and can't pass.

## How they are judged

The bar stays at 117 tries, p at most 0.00021.

- **Question 1, does the claim show up?** *Can't say* for all of them: their years come before our quotes or aren't given. Win shares are shown beside the share the price implies.
- **Question 2, did it work after publication?** O1 from 2019-03 and O3 from 2021-12 (13 months) as accounts against SPY by months. **O4 and O5 were published after 2022**, so they have no years that count: reported, no verdict.
- **O2 and O6** are averages, not accounts. O2 is resampled by month, O6 trade by trade in weekly blocks, because reports bunch together. Under four years of months can't support a p of 0.00021, so **neither can pass: only "fail" (whole range below zero) or "inconclusive".**

Reported for each: trades, share won, average result, the middle spread as a share of the price, trades closed by a fallback, and the result at middle prices.

So this round can show that a claim loses money at real prices. It can't prove that one works.

## What we expect

Selling options earns a little in most months and gives much of it back in March 2020 and 2022. O2 works at middle prices and not at real ones. O5 and O6 can't both be right, and after four spread crossings probably neither pays.

## Changed before anything was run (2026-12-13)

An automated outside reader checked the first version against its sources. Adopted: O4's and O5's publication dates, which leave them without a verdict; O3's unstated years and a trade count its rule can't produce; O1's claim and rule coming from two studies; O6 as the paper trades it, without a volume filter; O2 sorted on one day and traded on the next, so that one bad quote can't both pick
and fill; Saturday quotes dated to Friday; fallbacks for missing exits; splits and early assignment; returns that can lose more than 100%; O2 and O6 unable to pass; a stronger gate, with a test of the quotes' date; O7 as an illustration.

## Changed after looking at which contracts are quoted, before any profit was computed (2026-12-13)

A snapshot holds three expiries (about 2 weeks, 4 weeks, and a monthly one 6 to 9 weeks out) and only some strikes, picked again each time. A contract bought on one day is often not quoted on the next. That depends on the calendar and on how strikes are picked, so it was checked by counting contracts, never results.

- **O1:** closing early needs a later price of the same strangle, and SPY's isn't there. Its buy-back price is **estimated** from that day's real quotes: implied volatility between the nearest quoted strikes and expiries, plus half the nearest quote's spread. New gate, for O1 only: hidden quotes have to be predicted from the others with a typical error of 5% or less and no lean above 2%.
  If it fails, O1 is "couldn't be tested" and only the version held to expiry is shown. That version sells each month with half the account, because two months overlap. Either way O1 **can't pass**, only fail or be inconclusive.
- **O2:** needs the next monthly expiry on two quote days in a row. That holds on the Wednesday and Friday after an expiry from 2020 on, and never in 2019's weekly snapshots, so the test starts in 2020. The sort day is the first quote day after the third Friday that has that expiry.
- **O5:** only reports where both expiries are still quoted on the exit day: in on Wednesday and out on Friday, or in on Friday and out on Monday. This is decided by the calendar alone. A strike between two quoted ones is estimated as for O1; one outside them gets its exercise value plus the entry's spread.
- **O6:** always the monthly expiry, up to 63 days away, whose strikes stay the same from day to day. The report day's quotes exist only for Monday, Wednesday and Friday reports; for the others it is the last quote before, as the rule already says. Two entry days equally near three days before: the earlier.
- Everywhere: a trade opens on the next quote day after the last one ended, never the same day.

## SPY's quotes, checked before any profit was computed (2026-12-13)

484 quote days, 2019-03 to 2022-12.

| Check | Limit | Found | |
|---|---|---|---|
| 1. Months with an entry | 90% | 100% of 46 | passes |
| 2. Usable quotes | 95% | 99.7% | passes |
| 3. Calls and puts agree with the share price | 95% within both spreads | 53.8% | **fails as written** |
| 4. The quotes belong to the day they're dated | 90% | 98.8% of 81 days | passes |
| 5. Prices in order across strikes | 98% | 100% | passes |
| 6. Quotes identical to the snapshot before | under 5% | 0% | passes |
| 7. Volatility follows VIX | 0.8 | 0.965 | passes |
| 8. Distance from the named delta | 0.03 | 0.011 to 0.025 | passes |

**Check 3 was replaced.** SPY's spreads are about 4 cents, so the limit asked for agreement to within about 0.01% of the share price. The share price the options imply sits about 0.05% above the 4:00 close. Options on SPY trade until 4:15, so the two prices aren't
from the same moment; that is the likely cause, not a proven one. The replacement, set after seeing the failure: within 0.5% of the share price for at least 95% of pairs. Found: 98.9%. **March 2020 alone has 83.8%, and fails it.** Every rule is therefore also shown without March 2020.

**Strikes near 0.16 delta** were quoted on 85% of days. When that happens on a month's first quote day, O1 has no trade that month.

**O1's estimated prices.** The first method leaned 2.6% too high and its replacement 4.1%, so eight ways of reading a price between the quotes were compared, on 2019 and 2020 only, by hiding real quotes and predicting them. The best one was then confirmed on 2021 and 2022. Profits were never looked at.
Hiding one strike: typical error 0.7%, lean +0.2%. Hiding a whole expiry, which is nearer to what O1 needs: 4.5%, lean +1.2%; by year, 2021 4.2% and 0.0%, 2022 4.6% and +2.0%, March 2020 6.0% and +6.0%. Within the limits (5% and 2%) overall, at the edge in 2022, outside them in March 2020.
The lean makes buying back look slightly dearer than it was, so it counts against O1.

**"Without March 2020"** means: that month's return left out on both sides for O1 and O4, and for O2 the months whose trades opened or ended in it. O3's scored years start in December 2021, and O5's and O6's in April 2021, so they don't touch it.

**Companies' quotes** get the same checks on O2's sort days, with check 3 both as first written and as replaced. Their results are added below before the run. If either version of check 3 holds and the others do too, the company rules are scored.

**Planned report dates.** The earnings table's own history starts on 2021-04-21. From 2021-04-22 a report day is the one known on the entry day; before that it is the final one, marked "known dates".

## The companies' quotes, checked before any profit was computed (2026-12-13)

O2's 35 sort days. None in 2019, as expected.

| Check | Limit | 2020 | 2021 | 2022 | March 2020 alone |
|---|---|---|---|---|---|
| 2. Usable quotes | 95% | 98.3% | 98.9% | 99.1% | 96.8% |
| 3. Calls and puts agree, as first written | 95% | 99.5% | 99.4% | 99.8% | 99.9% |
| 3. The same, within 0.5% of the share price | 95% | 81.5% | 88.1% | 83.5% | 43.8% |
| 4. The quotes belong to the day they're dated | 90% | 91.9% | 95.5% | 92.8% | **87.2%** |
| 5. Prices in order across strikes | 98% | 100% | 100% | 100% | 100% |
| 10. Companies a month | 100 | 612 to 947 | 667 to 1,042 | 711 to 1,036 | 614 |

Check 3 holds as first written, because companies' spreads are wide; the 0.5% version, made for SPY's narrow ones, doesn't. The rule above asks for either, so the company rules are scored. March 2020 fails check 4 on its own (April 2020 too, 87.6%), so O2 is also shown without it. The companies' quotes are weaker evidence than SPY's: wide spreads make agreement easy.

**Found while counting trades, no results seen:**

- The source writes a volatility of -1 when it couldn't work one out (453 of 148,983 rows on sort days). Those now count as unknown.
- O6: 775 of 10,559 trades had no quote for their contracts on the exit day, though in 534 of them the share price had moved less than 5% from the strike. Two faults in the code, both fixed before scoring. It took the latest expiry where this plan says the monthly one: 526 trades held another, and 427 of those had no exit quote.
  And it gave missing exits their exercise value at once, skipping the plan's first step, the next quote within five trading days. With monthly expiries only, 348 of 10,033 (3.5%) have no quote on the exit day, inside check 9's limit of 10%.
- O6, added: it is also shown for the trades closed at that day's real quotes alone, and is called a "fail" only if both versions fail, so that missing quotes can't decide it. The trades with a missing exit may differ from the rest.
- A split while a trade is open now also counts when an option is valued at exercise.
- O2: 480 of 5,456 picks can't be traded on the trade day, all but one for reasons visible that day: no quotes, no bid, or no strike within 5%. The last, INFO, stopped trading that same day and is settled at its last price.
- O2's picks were checked for false price jumps, since a rule that takes the extremes finds bad data. Of 51 moves over 45% in a pick's year of prices, two were false: the ticker had passed to another company (TCF on 2019-08-01, ARNC on 2020-04-01), behind 12 of the 5,456 picks. Past volatility now never reaches back before the day a company took over its ticker.
- O5 finds 73 trades, 31 with planned dates. Under 100 is "too few to judge", as written above.

---

Results go below this line after the run.

## Results (run once, 2026-12-13; docs/stock-round23.json). Checked by two other programs the same day, one correction

**The accounts,** against SPY over the same days. Worst falls are daily, from highest value to lowest; SPY's was 33.8% from 2019-03 and 24.5% from 2021-12.

| | Claim | From | Grew a year / SPY | Average yearly gap (95% range) | Worst fall | Trades won / what prices implied | Verdict |
|---|---|---|---|---|---|---|---|
| O1 | 45-day strangle, closed early | 2019-03 | 1.2% / 10.3% | -10.4 (-23.8 to +3.4) | 12.0% | 76% of 33 / 69% | inconclusive |
| | the same, held to expiry | 2019-03 | 3.8% / 10.3% (first run 4.0%) | -7.9 (-20.5 to +5.4) | 19.2% | 78% of 45 / 69% | not scored |
| O3 | 30/10 put spread | 2021-12 | -14.9% / -14.4% | -1.8 (-19.7 to +15.7) | 19.7% | 62% of 13 / 70% | inconclusive |
| | the same, longer | 2019-03 | 1.2% / 10.3% (first run 1.6%) | -9.7 (-19.9 to +0.0) | 25.1% | 77% of 44 / 70% | not scored |
| O4 | The wheel | 2019-03 | 8.2% / 10.3% (first run 8.5%) | -3.2 (-13.7 to +7.6) | 24.5% | 78% of 23 / 77% | no years after publication |

**The averages,** a month for O2 and a trade for the others.

| | Claim | Trades | At real prices (95% range) | At middle prices | Won | Verdict |
|---|---|---|---|---|---|---|
| O2 | Cheap and dear straddles | 35 months, 4,975 straddles | -77% (-99 to -58) | +6.6% (+1.3 to +12.3) | 31% bought, 51% sold | **fail** |
| O5 | Calendars into earnings | 31 | -97% of the price paid | +30% (-15 to +88) | 0 of 31 | too few to judge |
| O6 | Straddles before earnings | 5,993 | -22% (-24 to -20) | +0.3% (-1.1 to +1.6) | 7% | **fail** |

- **None of the seven beats the market.** The only two that could be judged on many trades both lose, with their whole range below zero.
- **The spread decides O2.** It makes money at middle prices and is ruined at real ones; half of its straddles have a spread above 25% of their price. O6 earns about nothing even at middle prices, so the spread is a pure loss.
- **O1 and O3 won often and earned little.** O1 won 76% of its trades; one loss, opened in February 2020, cost 9% of the account. O3's author reported 93% won; here it was 62% since publication and 77% since 2019.
- **O4** grew 2.1 points a year less than SPY and fell 24.5% at worst in March 2020, against 33.8% for SPY. By month-end values its fall looks half as deep (12.6%).
- **O5:** 2 of all 73 trades made money, where the claim was 66%. With 6% of the account in each, almost nothing of it would be left. Both legs cross the spread twice, and the price paid is often smaller than the spread.
- **O6, counting only exits at that day's quotes:** -21% a trade, 6% won. Always sold on the last quotes before the news: -21% a trade, 4% of 5,649 won (344 trades had no such quotes). The first run showed only the trades that happened to end early, not all of them as this plan asks; that was -22%.
- **Without March 2020:** O1's gap is -12.6, O3's since 2019 -12.1, O4's -4.1, O2's average -75%.
- **O7, not scored:** financing a 15-month call costs about 0.2 points a year above T-bills when volatility equals Cboe's one-year VIX, 1.2 at one and a half times that, 3.3 at twice. The claim of under 2 points depends on that multiple, and can't be settled without real quotes of one-year options.

**A look afterwards, which changes no verdict.** Closing quotes may be wider than what can be had during the day, so the size of O2's and O6's losses shouldn't be taken literally.

| | O2 a month, all | quotes within 25% | within 10% | within 5% | O6 a trade, all | within 10% | within 5% |
|---|---|---|---|---|---|---|---|
| Straddles | 4,975 | 2,505 | 878 | 202 (13 months) | 5,993 | 2,175 | 671 |
| Whole spread paid | -77% | -14% | -4.4% | -2.3% | -22% | -9.7% | -8.3% |
| Half of it | -17% | -7.0% | -1.1% | -0.5% | | | |
| None of it | +5.9% | 0.0% | +2.3% | +1.2% | +0.3% | -1.7% | -3.4% |

O2's middle-price profit comes mostly from options that hardly trade. Its -77% owes much to a few sold straddles with tiny bids: 3% of them lost more than five times what was received, and the middle one made 3.7%.

## Second and third programs (2026-12-13)

Two programs were written separately from the plan and the raw quotes, without sight of these results or each other. Every verdict is the same.

| | This run, corrected | Second | Third |
|---|---|---|---|
| O1, growth | 1.2% | 0.1% | 0.2% |
| O1 held to expiry | 3.8% | 3.7% | 3.8% |
| O2, a month | -77.1% | -77.0% | -76.9% |
| O3 from 2021-12 | -14.9% | -14.9% | -14.9% |
| O3 from 2019-03 | 1.2% | 1.2% | 1.2% |
| O4 | 8.2% | 8.2% | 8.2% |
| O5, with planned dates | -97.3% | -97.9% | |
| O6, a trade | -22.2% | -22.1% | -22.1% |

- **They found a fault here.** Options still open when the data ends were settled as if they expired that day, so a seller kept their remaining value for nothing. One trade each in O1 held to expiry, O3 and O4, worth 0.2 to 0.4 points of growth a year. Corrected above; the first figures stay beside the new ones. The open trade no longer counts in the win shares.
- **O1's remaining gap is one trade.** The strangle of 2020-05-01 is bought back at half price on 2020-05-22 here, where the estimated cost was $3.33 against a trigger of $3.335. The other two programs' estimates came out just above it and held the trade until 2020-06-10, at a loss. No real quote can settle it. It's worth about one point a year, which shows how little weight O1's exact figure can bear.
- **The second program's own price estimates missed by 11.8% on hidden expiries,** outside the 5% limit. The ones used here miss by 4.5%.
- **O2 and O6:** every contract the second program chose is the same as here. It has 12 fewer trades in O6, and 30 fewer straddles in O2, because the file it was given renamed tickers with a dot (BRK.B). Leaving those out also makes some tenths one company smaller, which explains 28 of the 30; two were not traced.
- O2 at middle prices is +5.8% and +5.9% there against +6.6% here: they still charged commissions.

**A gap in O2 found later (2026-12-13, while preparing round 24).** In 23 of the 35 months fewer than 10 of the 50 most traded companies had any quote for O2's expiry, and mostly none did; in the other 12 months 39 to 47 did. The source keeps about three expiries a day, and for companies with weekly options the next monthly one is often not among them. So O2's result is mostly about less traded companies, whose spreads are wider, and says little about the largest. The checking programs used the same quotes, so they couldn't see this. O2 and O6 also asked for companies under today's ticker (META) where the source had the old one (FB), and missed those. The verdicts stand for what was tested.
- The third program called 306 companies priceless by mistake; those have no quotes at all in the source.
- Not checked by either: the data checks, the accuracy of O1's estimates, O7, and the look at narrower quotes.
