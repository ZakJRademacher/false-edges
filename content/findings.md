# How false edges die

I tested {{counts.rules}} trading rules to find one worth my own money. **None cleared the bar I'd set for beating an index fund.** One old, simple rule did make the falls smaller, at a price.

It began with a bot I'd built to trade options. I wanted proof before risking a dollar, and there wasn't any. So I kept going: picking companies, textbook signals, timing the market, and {{claims.claims}} edges people claim in public. Every rule was written down before it ran and charged for its trading. Rules were rerun {{counts.reruns}} times on better data.

::stats

## What happened to {{counts.rules}} rules {#h-rules}

Each dot is one rule. Yardsticks: the S&P 500 for {{against.spy}}, a whole US or foreign market for {{against.market}}, making nothing for {{against.nothing}}.

::chart-dots

"Can't be told from luck" means too close to call. The result fits a worthless rule, and a small real edge too.

**The bar has three parts.** A rule has to beat its yardstick by more than luck explains, do it without falling much further than the market, and hold up in a second test.

**Why be so strict?** In an invented market where every rule is worthless, about {{demo.false_alarms|pct}} of them still look good when each is judged alone. Try a hundred, and at least one is almost certain to shine. So the more rules I tried, the stronger a result had to be.

## Against simply holding the index {#h-index}

{{yearly.rules}} rules can be compared with an index fund, year for year. Each line is one rule. The dot is its average lead or lag after costs. The line is the range the true figure could plausibly sit in.

::chart-against

{{yearly.above|Word}} ranges sit wholly above zero. All {{yearly.above|word}} are groups of companies from US records that go back decades. None passed the final luck test. None has a range above zero since 1990, my second test. [The paper has the details](paper.html#h-old).

**One stock can make a rule look clever.** Buying the companies that shrank their share count most averaged {{rule.stocks-J.mean|points}} points a year against the index. Without GameStop it averaged {{solo.J.without|points}}. It also explains the lead of the "Trend Template", the only public claim about picking companies that came out ahead.

## The one that nearly fooled me {#h-s3}

One options rule kept looking good: buy after a weak close, sell the bounce.

::chart-story

The bounce was real. But options are expensive after a bad day, because people are afraid, and get cheaper as the price recovers. My first model of option prices didn't know that. When it did, an average gain of {{story.s2.mean|cents}} for each dollar risked became {{story.s3.mean|cents}}.

## Edges people claim in public {#h-claims}

I took {{claims.claims}} claims from books, papers, funds, blogs and videos.

- **Did it work on the author's own years?** {{claims.checked_on_their_own_years|Word}} could be checked, and {{claims.showed_up|word}} did.
- **Did it work after it was published?** {{claims.judged}} could be tested. None reliably beat the index, and {{claims.worse|word}} reliably lost or lagged.

A good record on the years a rule was built from says little about the next ones. I chose popular, testable claims, so this isn't a verdict on every claim, or on anyone's honesty.

## What did help: smaller falls {#h-help}

Hold shares while they're above their 10-month average, and Treasury bills while they aren't. That rule never reliably beat the market, but it kept missing the worst of the long crashes. A fixed mix (60% shares, 30% bonds, 10% gold) also fell less.

::chart-falls-short

The trend rule is insurance, and it costs money. Picture someone who saves every month for 20 years in a taxable account. I tried {{savers.savers}} starting months since 1926:

- the middle saver's worst fall was **{{savers.taxable.Trend.median_fall|pct}}, against {{savers.taxable.Hold.median_fall|pct}}** for holding on;
- they ended with **{{savers.taxable.Trend.median|whole}} times their monthly deposit, against {{savers.taxable.Hold.median|whole}}**;
- the rule ended ahead of holding for only {{savers.against.Trend against Hold.ahead|pct}} of savers.

From 2016 to 2022 it grew {{lately.per_year|pct1}} a year, and holding grew {{lately.spy_per_year|pct1}}.

## What this can't show {#h-limits}

- **That no edge exists.** Most company tests cover seven years, 2016 to 2022, and that's short. For a typical one, the true edge would have to be about **{{sees.short|round}} points a year** to pass the luck test eight times in ten. Smaller real edges, some worth having, would look like luck.
- **What a person could do.** I tested fixed rules on free data, not judgement, faster data or lower costs.
- **The future.** Those seven years were a strong stretch for large US companies.
- **That my data is clean.** I keep finding faults in it. The latest, in the 2016-2022 list, moved {{gaps.fixes.changed}} rules by up to {{gaps.fixes.largest_change|size}} points a year; no verdict changed. [The known faults are listed](engineering.html#h-wrong).

## The sealed years {#h-next}

I kept 2023 to 2026 back for any rule that earned a test on them.

::sealed

As for the bot, it stays unfunded. {{counts.selling|Word}} ways of selling options, at real bid and ask prices, showed no reliable lead either.

## Go deeper {#h-more}

- **[The paper](paper.html)** has the method, every result and a searchable table of all {{counts.rules}} rules.
- **[The engineering](engineering.html)** shows how the tests work, and the mistakes they caught.
- **[The code](https://github.com/ZakJRademacher/false-edges)** includes a demo on an invented market.
