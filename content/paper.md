# {{counts.rules}} trading rules, and how they were tested

## Abstract {#h-abstract}

I tested {{counts.rules}} trading rules on options and shares: could one person, with free data and an ordinary brokerage account, beat an index fund? Each was written down before it ran and charged for trading; the bar rose with every rule tried. **None cleared it.** {{counts.worse}} were reliably worse than their yardstick, {{counts.cant_tell}} couldn't be told from luck and {{counts.not_judged|word}} couldn't be judged. Of {{claims.claims}} edges people claim in public, {{claims.judged}} could be tested after publication; none reliably beat the index. The two most promising rules were run once on held-back years, 2023 to 2026, and neither held up. Holding shares only above their 10-month average made the worst falls smaller, at some cost in growth. The tests are strict and most histories short, so a modest edge could have been missed.

::contents

## The question {#h-question}

Can a rule do either of these, after costs?

1. **Beat the market:** earn more than an S&P 500 index fund with dividends reinvested.
2. **Sit beside it:** fall much less than the fund, with at least as much return for its ups and downs.

A rule is a full set of instructions: what to buy, when, how much, when to sell. Where a source left something to judgement, I wrote my choice into the plan, so each result is about the rule as written, not what a skilled person could do with the idea.

It started with a bot I'd built to trade options on QQQ, a fund of large US companies. Later rules came from research, textbooks, one trading community's handbook, and people claiming an edge in public.

## Method {#h-how}

Most of the method stops a worthless rule looking good.

| The trap | What stops it here |
|---|---|
| Trying many rules and keeping the best | A bar that rises with every rule tried |
| Adjusting a rule until it fits the past | One version, written down first, run once |
| Knowing the future | Figures used from the day they were filed; signals traded after they're seen |
| Testing only companies that survived | A company list rebuilt from old filings, with the dead ones in it |
| Free trading | Costs on every trade |
| The wrong yardstick | The same days, with dividends, for both sides |
| Bugs | A second program, written without sight of the first |

**The order of work.** Write and save the plan. An automated review, which sees no result, looks for peeking ahead and double meanings. Check the data, and read picked companies by name, without computing returns. Rehearse, discarding the output, then score once. A second program, written from the plan alone, works everything out again. [The engineering page](engineering.html) shows how each step is built, and [the plans are public](https://github.com/ZakJRademacher/false-edges/tree/main/plans).

**What this can't promise.** The share rules' plans were committed to a private repository, so their times are on trust. And writing a rule down doesn't make the years unseen: I know roughly what markets did from 2000 to 2022, as did the rules' authors.

### Timing and costs {#h-timing}

A signal seen at one day's close is traded at the next day's open for shares and the next day's close for funds. A few early options rules use a volatility figure set at 4:15 pm to trade at 4:00 pm; I left them as they ran, since correcting them after seeing results would break the method's own rule.

What was charged:

- **Shares:** half the gap between the buying and selling price, each way. That's 0.05% for the most traded companies, and 0.15% or 0.30% for the rest.
- **Funds:** 0.05% of every dollar traded.
- **Company groups from the research library:** a guess of 0.3% to 1.8% a year, by how often the group changes.
- **The bot's options:** prices from a formula, and a bid-ask cost checked against live quotes on one day.
- **Later options rules:** bought at the real asking price and sold at the real bid, from saved closing quotes.

Idle money earns the Treasury bill rate. Tax has [its own test](#h-savers). Big swings flatter an average, so the tables show both the average yearly gap and what the money grew by.

### Telling an edge from luck {#h-luck}

**The range.** The months, or weeks, are redrawn at random many times, in blocks so a bad stretch stays together, and again with blocks twice as long. The middle 95% of those averages is the range; if it includes zero, luck could explain the gap. The bot's options rules used a simpler formula that treats trades as independent, so their ranges are a little too narrow; the bar below is applied through that formula.

**The bar.** A single test is allowed a 1-in-40 chance of a false alarm, divided by the number of tries. Each round first used the count when it ran; every verdict here uses the final count. Counting {{counts.reruns}} reruns on better data, that's **{{counts.tries}} tries**, so a result has to be one that luck would produce about once in {{counts.allowed|odds}}. A rerun is a new try only if its result changed: of the {{gaps.fixes.rerun}} rules run again after the 2016-2022 fixes, the {{counts.same_again}} that came out the same were the same test twice.

**The verdicts.**

- **Cleared the bar:** the whole range above zero at both block lengths, the chance under the bar, a worst fall at most 5 points deeper than the market's, and ahead in a second test where there is one.
- **Reliably worse:** the same test the other way round: the whole range below zero at both block lengths, and the chance under the bar. Judged by the range alone, as the rounds first did, {{counts.looser.worse}} rules would count, not {{counts.worse}}.
- **Can't tell:** everything else. It doesn't mean "no edge".
- **Not judged:** too few trades, no data it could be fairly judged on, or stopped before scoring.

The bot's options rules also faced stricter bars in their plans; none got that far.

**Sitting beside an index** is a separate test: a worst fall at most two thirds of the market's, and at least as much return for its ups and downs (the Sharpe ratio). It doesn't use the luck bar, so passing it is weaker evidence.

## What a test this size can see {#h-power}

For the middle one of the {{sees.short_rules}} rules judged against the S&P 500 fund on 2016 to 2022 or part of it, the true edge would have to be about **{{sees.short|round}} points a year** to clear today's bar eight times in ten. If it had been the only rule I ever tried, it would still need about {{sees.short_one_try|round}}. For the {{sees.long_rules}} textbook rules with data from before 1950, it's about {{sees.long|round}}.

Few real edges are that big, so "can't tell" is the honest verdict for most of these rules. More rules on the same seven years won't fix that; only more years will.

## Data {#h-data}

| What | Source | Years | Known weakness |
|---|---|---|---|
| Minute prices of funds | Alpaca, free feed | 2016 to 2024 | One exchange feed's view of volume |
| Daily share prices | Alpaca | 2016 to 2022 | Keeps printing a flat price after a company is gone |
| Fund and index prices | Yahoo | 1993 to 2024 | Some old payouts are false or missing |
| Company figures | SEC filings | 2009 to 2022 | Companies change the labels they file under |
| US market and company groups | Kenneth French's library | 1926 to 2022 | Before costs |
| Volatility and options strategies | Cboe's indexes | 1990 to 2024 | Values before an index's launch are the exchange's own back-test |
| Option quotes with bid and ask | A free public table on DoltHub | 2019 to 2022 | A few expiries and strikes a day. Its source isn't named |
| Long-run prices, earnings and inflation | Robert Shiller's file | 1871 to 2022 | Monthly averages, not month-end prices |

**Which companies.** The list is rebuilt for each date from filings made by then, so it includes companies that later died: {{faults.big_dead_on_new_list|pct}} of the large ones I know disappeared. Free data can't fill the rest. A company that vanishes after filing takeover papers pays its last price. Any other loses 30%.

**Known faults.** The 2016 to 2022 company list had late-found faults: {{gaps.missing_tickers}} heavily traded tickers missing for a while, reused tickers, buyouts charged as collapses. I fixed them and reran every rule that used the list: {{gaps.fixes.changed}} moved, by at most {{gaps.fixes.largest_change|size}} points a year. No verdict changed at the final bar. By the range alone, {{gaps.fixes.looser_worse|word}} got worse and {{gaps.fixes.looser_better|word}} better. I then compared {{checks.prices.drawn}} randomly drawn companies with a second source. Daily returns agreed within 0.5% on {{checks.prices.within_half_percent|pct1}} of days and within 2% on {{checks.prices.within_two_percent|pct1}}; none of the bigger gaps was mine. {{checks.prices.payouts.ours_by_kind.payout|Word}} of {{checks.prices.payouts.compared}} payouts and {{checks.prices.listings_another_company|word}} listings were wrong. I fixed those and reran every rule. [Every fault is listed on the engineering page](engineering.html#h-wrong).

**Sealed years.** 2023 to 2026 were held back; only two rules were scored on them, once, with their own plan ([below](#h-sealed)).

::years

## Results: options for the bot {#h-all}

{{family.bot.rules}} rules traded QQQ or SPY options, with {{counts.trades}} simulated trades. Of the {{card.counts.scored}} that were scored, {{family.bot.worse|word}} did reliably worse than zero. The others couldn't be told from a coin flip.

Dot: average profit for each $1 risked, after costs. Bar: the 95% range. Drag the slider to see what cheaper or dearer trading would do.

::chart-forest

::fold Show the numbers
::options-table
::end

In-between positions on the slider are estimates. "Measured" uses live quotes from 10 December 2026 for the same-day and multi-day rules. The calendar spreads keep their assumption.

### Why options eat small edges {#h-costs}

**Time decay.** An option loses value every day as its end date nears, whether or not the price moves.

**The bid-ask spread.** You buy at the higher price and sell at the lower; no broker can waive that.

::fold The spreads I measured
::spreads-table
::end

Even with the spread set to zero, no options rule's range sits above zero: costs turned about even into a loss, not hiding an edge.

**Stopped before scoring.** Three rules selling put spreads never got a full run: for two, the pricing model overpaid the seller by about the edge being tested; the third failed a first screen on real prices.

[How the bot's options were priced](engineering.html#h-pricing), and how close that came to real trades, is on the engineering page.

**The rule that faded.** *{{rule.bot-R3.name}}* averaged {{story.s1.mean|risk}} for each dollar risked in its first test and {{story.s2.mean|risk}} in its second. Priced properly, that second figure became {{story.s3.mean|risk}}. On 2001 to 2015, where I hadn't run it, it came to {{rule.bot-R3.mean|risk}}.

::fold Every check, in the order it ran
::story-table
::end

## Results: picking shares {#h-stocks}

Next, {{family.own.rules}} rules of my own from common ideas: good reports, cheap companies, spin-offs, takeovers, insider buying, sectors and factor mixes. Dot: points a year against the index. Hollow dot: the same rule without its best stock, where I measured that.

::chart-stocks

::fold Show the numbers
::stocks-table
::end

No range sits wholly above zero.

::own-below

::growth-text

**One stock did the work.** The three best averages all rest on GameStop. *{{rule.stocks-B.name}}* averaged {{rule.stocks-B.mean|points}} points a year, and {{solo.B.without|points}} without it. Capping any one stock at 8% didn't change that. A rule needing one winning ticket hasn't shown it can pick stocks.

## Results: the textbook rules {#h-textbook}

These {{family.textbook.rules}} are the ones investing books teach. Partway through I closed the list, so I couldn't add a rule because it looked good. Many go back to 1926, so their ranges are narrower and this scale finer. Hollow dot: a second test, in other countries, later years or a real fund.

::chart-textbook

::fold Show the numbers
::textbook-table
::end

::textbook-below

### Ahead, but mostly on old data {#h-old}

::near-text

::near-table

These groups are paper portfolios, paying my guess at trading costs and no fund fees. Most were first found in this same US data, so a good early score proves little.

### Selling options, on the exchange's indexes {#h-selling}

The exchange publishes free indexes of plain monthly option selling, built from real option prices. I'd first written, wrongly, that this needed paid data.

::selling-text

### What trading costs did

::dip-text

## Results: a community's day-trading rules {#h-community}

::community-text

## Results: edges claimed in public {#h-claims}

I took {{claims.claims}} claims from books, papers, funds, an options exchange, blogs and videos, and asked two questions.

**Does it show up on the author's own years?** With the author's costs and timing, at least half the claimed lead must be there, or a claimed win rate must beat a random day's. {{claims.checked_on_their_own_years|Word}} claims could be checked, and {{claims.showed_up|word}} showed up.

**Did it work after it was published?** The stronger test: nobody could fit a rule to years that hadn't happened. {{claims.judged}} could be judged. None reliably beat the index, {{claims.worse|word}} reliably lost or lagged, and {{claims.cant_tell}} can't be told from luck.

The {{claims.both|word}} that could be checked both ways:

::claims-table

A claim that passes the first test and fails the second may have been fitted to its past, or real and faded once people knew; these tests can't tell which. I chose claims that were popular, fully described and testable for free, so the share that fail says nothing about claims in general, or about an author's honesty or skill.

### Claims about picking companies {#h-picking}

All of these years come after publication.

::one-best-table

### Claims about options {#h-claims-options}

Tested at real bid and ask prices from 2019 to 2022, four could be judged after publication; none beat the index.

The clearest lesson is what a spread does. *{{rule.round23-O2.name}}* made money at the middle of the two prices; buying at the ask and selling at the bid turned that into a heavy loss. Its size is uncertain: closing quotes may be wider than what you'd get during the day, and in 23 of its 35 months few of the most traded companies had usable quotes.

*{{rule.round23-O6.name}}* earned about nothing even at middle prices, so its spread was pure loss.

## Results: options on single companies {#h-companies}

{{family.companies.rules|Word}} more rules filled gaps the claims had left. They cover 2020 to 2022. Three years can't clear the bar, and the plan said so beforehand.

| Rule | Grew a year | The index |
|---|---|---|
| {{rule.round24-O8.name}} | {{rule.round24-O8.grew|pct1}} | {{rule.round24-O8.market_grew|pct1}} |
| {{rule.round24-O9.name}} | {{rule.round24-O9.grew|pct1}} | {{rule.round24-O9.market_grew|pct1}} |
| {{rule.round24-O10.name}} | {{rule.round24-O10.grew|pct1}} | {{rule.round24-O10.market_grew|pct1}} |
| {{rule.round24-O14.name}} | {{rule.round24-O14.grew|pct1}} | {{rule.round24-O14.market_grew|pct1}} |
| {{rule.round24-O15.name}} | {{rule.round24-O15.grew|pct1}} | {{rule.round24-O15.market_grew|pct1}} |
| {{rule.round24-O16.name}} | {{rule.round24-O16.grew|pct1}} | {{rule.round24-O16.market_grew|pct1}} |

The three ways of selling options won about three trades in four and still earned less than owning the same shares, since a sold option gives away the big rises; no gap is reliable alone. Selling straddles before earnings lost reliably, mostly to the spread.

### The two that earned a second look {#h-sealed}

::sealed-full

There were reasons for doubt beforehand: about four in ten worthless rules would meet that hurdle's main conditions, and both fell further than the index. The first rule's signal is lifted by a dividend due, taken as later paid: {{promising.O14.dividend_due.picks|pct}} of its picks had one, against {{promising.O14.dividend_due.all|pct}} of all companies, and without them it trailed its group by {{promising.O14.no_dividend_due.mean|size}} points a year.

## Results: smaller falls {#h-falls}

Some rules were meant only to fall less. One kept passing: **hold shares while they're above their 10-month average, and Treasury bills while they aren't.** I tried it on SPY, then where I hadn't run it: {{countries.tested}} other countries and the US before 1994. The countries are the better evidence, since its author published it in 2007 on old US data.

::chart-falls

::fold Show the numbers
::falls-table
::end

It helps in long, deep bear markets like the 1930s and 2008, little otherwise. Across the {{countries.tested}} countries from 1975 to 1993, when the worst fall was only {{abroad.spy_worst_drop|pct}}, it still fell {{abroad.worst_drop|pct}} and grew {{abroad.per_year|pct1}} a year against {{abroad.spy_per_year|pct1}}. Taken one at a time, {{countries.passed}} of the {{countries.tested}} countries passed. No test of it shows a reliably better return for the risk.

::not-held-text

Two of the public claims passed this test too, *{{rule.round21-C5.name}}* and *{{rule.round21-C15.name}}*. The second looked calm only on month-end values; by day, it fell 40% in March 2020.

### With tax, for someone who saves monthly {#h-savers}

I ran the trend rule for {{savers.savers}} people saving monthly for 20 years in a taxable account, starting in different months from 1926.

::savers-table

The trend rule ended ahead of simply holding for {{savers.against.Trend against Hold.ahead|pct}} of them. Most of its cost was being out of a rising market; tax was the smaller part. The savers' years overlap, so these are far fewer independent histories than they sound.

## Against the usual risk factors {#h-factors}

A rule can trail its yardstick yet earn more than its risks predict. As an exploratory check, outside the verdicts, I regressed the {{factors.rules}} rules with a return series on the market, then on Fama and French's three and five factors with momentum (Newey-West errors, the same bar). {{factors.leads|Word}} factor-adjusted leads cleared it on some model. They aren't wins: the bar is beating the yardstick after costs, and none did. Counting all {{factors.wide.regressions}} regressions as tries ({{factors.wide.tries}} in all) leaves only the first standing.

::factors-table

*{{rule.stocks-Y10.name}}* trailed the market by {{rule.stocks-Y10.mean|size}} points a year. In cash on {{factors.turn_of_month_in_market.share|cash}} of days, it earns a lot per unit of market risk; beating the index with it would need borrowing, which I didn't test. *{{rule.stocks-X7.name}}* is explained by profitability and investment. *{{rule.round21-C15.name}}*'s lead is a month-end artefact: by day, it has a market loading of {{factors.by_day.FF5+MOM.market|two}} and no reliable lead. A second program recomputed these figures from the same series and matched.

## What I couldn't test {#h-untested}

- **Changes in analyst forecasts. News, sentiment and order flow.** No free history.
- **Judgement:** reading filings, weighing up managers. A rule can't stand in for a person, and a person can't forget how those years went.
- **Chart patterns,** such as head and shoulders: no agreed definition.
- **Options that expire within days, and option prices during the day:** paid quotes only.
- **A collar.** The exchange's free file has a one-day fall of 20% a collar can't have, so I stopped it before scoring.

## What I decided {#h-decision}

The bot stays unfunded. What would change that: a written plan, one run on paid quotes for options expiring within days, then a small live trial with its loss limit set beforehand.

No rule here earned a place ahead of an index fund either.

## How this fits earlier research {#h-related}

**Published edges fade.** McLean and Pontiff found the returns of 97 published predictors about 58% lower after publication, which is why public claims here were judged only on later years. Too few years remain to measure how much each faded.

**Many tries need a higher bar.** Sullivan, Timmermann and White corrected tests of trading rules for searching many rules on the same data; Harvey, Liu and Zhu asked new factors to clear a much higher bar; Bailey and López de Prado shrink a back-test's Sharpe ratio for the number of trials. The bar here is the bluntest version, dividing by every try, so it errs toward missing real edges.

**Many factors do replicate.** Hou, Xue and Zhang found about 65% of 452 published anomalies fail a standard test; Chen and Zimmermann, and Jensen, Kelly and Pedersen, find most do reproduce, the latter in 93 countries. Nothing here contradicts them: a premium can be real over 90 years yet too small to see in seven after costs, where [about {{sees.short|round}} points a year is needed](#h-power).

**Calendar effects.** Lakonishok and Smidt found unusual returns around the turn of the month in 90 years of the Dow; McConnell and Xu returned to it in 2008. Here it shows [only after the risk factors](#h-factors).

**Trend rules.** Faber proposed the 10-month rule on US data; Moskowitz, Ooi and Pedersen found past returns persisting for up to a year in 58 futures markets. Here it shrank the worst falls without a reliably better return for the risk. Only shares were tested.

## Limits {#h-limits}

- **No test here shows that no edge exists,** only that these rules, over these years, didn't clear the bar.
- **No order was ever placed.** Every fill is simulated.
- **The company tests mostly cover 2016 to 2022,** a strong stretch for large US companies.
- **Many rules are close relatives:** {{counts.rules}} rules aren't {{counts.rules}} independent tests.
- **The second program shares the first one's inputs,** so a fault in the raw data or a misreading of the plan can pass through both.
- **Prices of companies that ended had one source:** the free second source had {{checks.prices.ended_compared|word}} of the {{checks.prices.ended_drawn}} drawn.
- **The luck test is too kind to short histories.** Of {{calib.47.histories}} invented worthless {{calib.47.months}}-month histories, {{calib.47.range_above_both|pct1}} had both ranges above zero, not 2.5%, and about {{calib.47.final.times|whole}} times too many passed the final bar ({{calib.84.final.times|whole}} times at {{calib.84.months}} months). It changes no verdict here: the {{counts.worse|word}} reliably worse rules pass a bar ten times stricter.
- **Costs are estimates,** set by how much a share trades, not measured trade by trade.
- **A professional's data, speed, costs and borrowing** weren't tested.

## Every rule {#h-rules}

Search, or click a heading to sort. Each name links to its plan. Results not measured against an index show their yardstick under the figure and sort last.

::all-rules

## Sources and references {#h-references}

- Kenneth R. French, [Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).
- Robert J. Shiller, [Online Data](http://www.econ.yale.edu/~shiller/data.htm).
- US Securities and Exchange Commission, [EDGAR](https://www.sec.gov/edgar).
- Cboe, historical index data.
- Alpaca and Yahoo Finance, prices.
- DoltHub, [post-no-preference/options](https://www.dolthub.com/repositories/post-no-preference/options), CC BY-SA 4.0.
- Bailey and López de Prado, ["The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality"](https://doi.org/10.3905/jpm.2014.40.5.094), *Journal of Portfolio Management* 40(5), 2014.
- Chen and Zimmermann, ["Open Source Cross-Sectional Asset Pricing"](https://doi.org/10.1561/104.00000112), *Critical Finance Review* 11(2), 2022.
- Faber, ["A Quantitative Approach to Tactical Asset Allocation"](https://doi.org/10.3905/jwm.2007.674809), *Journal of Wealth Management* 9(4), 2007: the 10-month trend rule.
- Harvey, Liu and Zhu, ["… and the Cross-Section of Expected Returns"](https://doi.org/10.1093/rfs/hhv059), *Review of Financial Studies* 29(1), 2016.
- Hou, Xue and Zhang, ["Replicating Anomalies"](https://doi.org/10.1093/rfs/hhy131), *Review of Financial Studies* 33(5), 2020.
- Jensen, Kelly and Pedersen, ["Is There a Replication Crisis in Finance?"](https://doi.org/10.1111/jofi.13249), *Journal of Finance* 78(5), 2023.
- Lakonishok and Smidt, ["Are Seasonal Anomalies Real? A Ninety-Year Perspective"](https://doi.org/10.1093/rfs/1.4.403), *Review of Financial Studies* 1(4), 1988.
- McConnell and Xu, ["Equity Returns at the Turn of the Month"](https://doi.org/10.2469/faj.v64.n2.11), *Financial Analysts Journal* 64(2), 2008.
- McLean and Pontiff, ["Does Academic Research Destroy Stock Return Predictability?"](https://doi.org/10.1111/jofi.12365), *Journal of Finance* 71(1), 2016.
- Moskowitz, Ooi and Pedersen, ["Time series momentum"](https://doi.org/10.1016/j.jfineco.2011.11.003), *Journal of Financial Economics* 104(2), 2012.
- Sullivan, Timmermann and White, ["Data-Snooping, Technical Trading Rule Performance, and the Bootstrap"](https://doi.org/10.1111/0022-1082.00163), *Journal of Finance* 54(5), 1999.
- Hans R. Künsch, "The Jackknife and the Bootstrap for General Stationary Observations", 1989: redrawing data in blocks.

Claimants are named in the table above. [The full list of data and terms](https://github.com/ZakJRademacher/false-edges/blob/main/docs/SOURCES.md) is in the repository.
