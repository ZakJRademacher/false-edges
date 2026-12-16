# A test harness built not to fool its author

Writing code that trades on old prices is easy. Writing code whose answer you can believe is the hard part, because most bugs make a rule look better than it is. This page is about the parts that stop that, and the times they failed.

I wrote it for {{counts.rules}} rules. [What they showed is on the first page](index.html).

## From a filing to a verdict {#h-flow}

::flow

Every step leaves a file behind, so each can be checked without rerunning the ones before it. Step 4 matters most. I read the names a rule picked **before** any profit exists, because a mistake in the data looks exactly like a bargain.

## Six problems, and what I chose {#h-choices}

### Dead companies keep trading

**Problem.** Free price feeds go on printing the last price after a company is gone. A collapse then looks like a calm share. Tickers also get reused, so one history can hold two companies.

**Choice.** Cut the flat tail wherever prices never move and nothing trades. Split a ticker wherever trading stops for a long time.

**Trade-off.** A handover with no gap slips through. I check for those by hand, and I haven't checked every ticker.

### Who could you have bought that day?

**Problem.** A list of today's companies leaves out the failures. A list from the filings has them, but a filing doesn't always say which ticker was whose.

**Choice.** Rebuild the list for each date from filings made by then. When two companies claim a ticker, compare the price with each one's reported size. If that doesn't settle it, use neither.

**Trade-off.** Dropping unclear cases loses real companies. My first list held {{faults.big_dead_on_old_list|pct}} of the large companies that later disappeared. The rebuilt one holds {{faults.big_dead_on_new_list|pct}}.

### What is a holding worth when it vanishes?

**Problem.** A takeover pays you. A collapse doesn't. Free prices don't say which it was.

**Choice.** If takeover papers were filed in the year before, the last price is paid in cash. Otherwise the holding loses 30%.

**Trade-off.** The 30% is a guess. So where it could matter, a second run uses the assumption that goes against the result, and the harsher verdict stands.

### Looking at the answer twice

**Problem.** Nobody means to cheat. You see a result, find a reasonable fix, and run it again. After ten reasonable fixes, the rule fits the past.

**Choice.** The program refuses. It writes a marker file *before* it scores, so even a crash uses up the turn, and a second run stops at the marker. The package here goes further: it won't score at all unless the plan is committed and unchanged. In my own rounds, committing the plan first was a habit, not a lock.

**Trade-off.** A fault found later needs a new run under a new name, with both results shown. There have been {{counts.reruns}} reruns so far, and each one counts as another try.

### Luck

**Problem.** Trading returns come in streaks. The usual formula for uncertainty assumes they don't, and gives ranges that are too narrow.

**Choice.** Redraw the months at random in blocks, so a bad stretch stays together. Do it twice, with short and long blocks, and need both to agree. Then divide the allowed chance of a false alarm by the number of rules tried, now {{counts.tries}}. Every verdict uses that final count, both ways: reliably worse needs the same bar as a pass.

**Trade-off.** It's strict. A real edge of a few points a year will usually miss. The page says "can't tell" for those, and not "no edge".

### A bug in the only program that knows the answer

**Problem.** Tests catch the mistakes I thought of.

**Choice.** A second program, written from the plan alone without seeing the first one or its results, works out the results again. Differences that could change a verdict are chased to a cause. It covers most rounds, not all: the same-day options rules and two public claims haven't had it.

**Trade-off.** Both read the same raw files, so a fault in the data passes through both. That's what the hand checks are for.

## One round, start to finish {#h-method}

::round

Each plan's commit lands before its results. For the options rounds, both are in this repository:

::fold The options rounds, commit by commit
::timeline
::end

::fold The share rounds: when each plan and result was recorded
::rounds-table

Mountain Time, December 2026. These commits are in a private repository, so you can read the plans here but can't check the times.
::end

### How the bot's options were priced {#h-pricing}

Each trade's result is divided by the money put at risk when it opened, so trades of different sizes can be compared.

| Kind | How the option is priced | Bid-ask cost assumed |
|---|---|---|
| Same-day | An estimate: the option moves with the fund by a set share, less time decay of $4 for each half hour at a QQQ price of $600 | $4 a contract, round trip |
| Multi-day | The Black-Scholes formula, with that day's volatility index, Treasury bill rate and dividends, again at the exit | 3% of the option's price, round trip |
| Calendar spreads | The same formula, with a separate volatility for each end date from Cboe's indexes | The larger of $5 or 1.5% of each option, each way |

Checked on real 2024 trades, the multi-day model was $2.3 a trade too generous on average (19 trades) and the calendar model $3.6 (7 trades), pricing calendars about 35% too high, so real results would be somewhat worse.

## What went wrong {#h-wrong}

These are the faults that changed a result, or would have.

| What was wrong | How it was found | What it changed |
|---|---|---|
| My first option prices came from recent price swings | Compared with real 2024 prices | About $30 a trade too kind to the rule. Replaced, and the best rule's lead shrank |
| One volatility for every strike | Compared with real 2024 prices | Paid option sellers about 25% too much. Round stopped before scoring |
| Company figures that were years old, because companies change their labels | The second program | {{stale|pct}} of {{faults.reports_sampled}} sampled reports had a stale item. Round run again |
| Half the dead companies were missing | Compared with a separate list | Seven rules run again, unchanged |
| A company marked as gone while still trading | The second program | *{{rule.stocks-E.name}}* went from "reliably worse" to "can't tell", where it stays at the final bar |
| A list of the 500 largest without Alphabet, Meta or Visa | Reading the picks by name | Fixed before any result |
| Share counts from before a split, and other companies' prices | Reading the picks by name | Deep value moved from {{deep.better_list_only|points}} to {{deep.every_fix|points}} points a year |
| Oil and gold funds counted as companies | Reading the picks by name | A "cheapest companies" rule had bought an oil fund |
| Seven years of payouts that never happened in an old fund | Checking the data | Fixed before the rule was scored |
| Nine wins in nine trades that ignored the rule's own early exit | The second program | Six in nine. The claim no longer held up |
| Bought-out companies charged the loss meant for a collapse | The second program | Up to 0.5 points a year. No verdict changed |
| Dividends belonging to a ticker's previous owner | Compared with a second source | Four companies looked up to 7 points a year too good. It can't have made a rule pass, since none did |

::fold What the better data changed in the seven rules run again
::reruns-table
::end

**The 2016 to 2022 company list, fixed late.** After the rounds that used it, I found {{gaps.missing_tickers}} tickers trading over ${{gaps.traded_over_millions_a_day}} million a day missing from it for part of those years. I also found listings priced as the company that holds the ticker today, buyouts charged as collapses, and fixes from later rounds never carried back to earlier ones. I fixed them, then ran every rule that used the list again on the same years, {{gaps.fixes.rerun}} rules in all. The single-company option rules and the minute-by-minute day trades came last, with new quotes and minute prices saved apart from the files the first runs read. {{gaps.fixes.changed}} rules moved, by at most {{gaps.fixes.largest_change|size}} points a year. By the range alone, {{gaps.fixes.looser_worse|word}} verdicts got worse, *{{rule.stocks-C.name}}* and *{{rule.stocks-E.name}}*, and {{gaps.fixes.looser_better|word}} better, *{{rule.round19-D1.name}}*. A second program recomputed the first two from the same inputs and agreed day by day. At the final bar, which every verdict here uses, none changed. Each rerun that moved counts as another try. A second program also rebuilt {{checks.second_program.matched|word}} more of the changed rules, drawn at random, from a written method alone, and matched every day. Last, {{checks.prices.drawn}} companies drawn at random were compared with a second source. The {{checks.prices.payouts.ours_by_kind.payout|word}} wrong payouts and {{checks.prices.listings_another_company|word}} wrong listings it found were fixed, and every rule was run again.

::fold Every rule the fixes moved
::fixes-table
::end

## Run it yourself {#h-check}

The harness is a small package that needs Python 3.12 and nothing else. The demo builds an invented market with a collapse, a takeover and a reused ticker, so the right answers are known.

```
git clone https://github.com/ZakJRademacher/false-edges
cd false-edges
python examples/demo.py
```

It takes about a minute and shows four things:

- the fake prices come out, and the reused ticker splits into two companies;
- of {{demo.dice_rules}} rules that pick by rolling dice, {{demo.dice_cleared|word}} clear the bar, and a rule with a real head start does;
- about {{demo.false_alarms|pct}} of worthless rules look good when judged alone;
- after {{demo.tries}} tries, a rule that strays 8 points a year from its index needs a true edge of about {{demo.needed_tries|round}} points to be seen eight times in ten.

**What you can't rerun.** The options rules for the bot can be rebuilt from free data, and a test requires an exact match. The rest can't, options on single companies included: that code and company data are private. The package here holds the same logic, tidied up. On the saved private rounds I compared, both give the same figures.

::fold Rebuild the bot's options results
```
python -m venv .venv
.venv/bin/python -m pip install -e .[test]
.venv/bin/python tools/download_data.py --all   # Alpaca parts need a free key
.venv/bin/python -m pytest -q                   # reruns the scorecard and requires a match
```
::end

[The second program's figures](https://github.com/ZakJRademacher/false-edges/blob/main/docs/QA.md) sit beside mine for rounds 1 to 18. For the later rounds, they're at the end of [each plan](https://github.com/ZakJRademacher/false-edges/tree/main/plans/stocks).
