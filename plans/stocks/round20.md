# Stock research, round 20: what is left of the trend exit after taxes and monthly investing? (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders, recommends a fund or is tax advice.

## Why

The 10-month trend exit is the only timing rule that held up here as a way to cut the worst falls (rounds 6, 13 and 14), but
every figure so far was for one lump sum with no taxes. A real saver pays in monthly, and in a normal account every
exit can trigger a tax bill. Zak asked for both to be counted on 2026-12-13, and asked the same day whether the rules
are only tested apart. So this round also joins the only two pieces that held up: the trend exit and the 60/30/10 mix.

**This is not new evidence that the exit works.** The US market's returns, with and without the exit, have been seen
here for every one of these years. What has not been seen is any figure after tax, with monthly deposits, against a
mix with less in shares, or for the two pieces joined.

## The plans compared

Each saver puts in the same amount at every month end, rising and falling with US consumer prices, so each deposit
buys about the same. Dividends and interest are reinvested. Taxes are paid out of the account.

**Part 1, the US market, 1927-04 to 2022-12** (first signal at the end of 1927-04):

- **Hold:** everything goes into the US market and stays there.
- **Trend:** at each month end, if the market's level with dividends reinvested is above the average of its last 10
  month-end levels (this one included), everything is in the market; otherwise everything, new money included, is in T-bills.
- **70/30:** 70% market, 30% T-bills. New money goes to whichever is short of its share; sold back to 70/30 once a year,
  in December. The signal has been "in" for about 70% of months, so this mix asks: *is the rule better than simply
  owning less in shares?*

**Part 2, real funds, 2004-12 to 2022-12** (GLD's first full quarter on):

- **Hold:** SPY.
- **Trend:** the same rule on SPY, else T-bills.
- **60/30/10:** SPY, IEF, GLD, as round 6: new money to whichever is short, back to the weights each quarter end.
- **Both:** 60/30/10, with the 60% in SPY only while the signal is in, else that 60% in T-bills. Back to the weights each
  quarter end and whenever the signal changes.

## The account, step by step at each month end

1. Each holding moves by that month's price change. Dividends and interest arrive as cash, less their own tax, which is
   set aside at once. The deposit arrives. Dividends, interest and the deposit together are the "new money".
2. If the plan resets this month, it sells whatever is above its share of the account's value before the year's tax. Partial
   sales sell the shares with the highest cost per share first, and the oldest first among equals.
3. In December the year's tax on gains is worked out, this month's sales included, and paid from cash and T-bills. If those are
   short, every holding is sold in proportion to cover it, and that gain counts next year.
4. The plan buys. New money (after any December tax) goes to the holdings that are short of their share, in proportion to the dollars each is
   short; what isn't needed stays in T-bills. In a reset month all the cash above the T-bill share is used.

Every dollar of shares, bonds or gold bought or sold costs 0.05%, which counts in the cost basis; T-bills are free.

A 20-year saver deposits at month ends 1 to 240 and not at 241, when everything is sold and that year's tax is paid,
whatever the month. Deposits follow that month's consumer prices, and the ending value is divided by the final month's.

**Two accounts.** *Tax-free* (as in a retirement account, with no limit on deposits) and *taxable*, with today's federal rates applied to all years:
22% on interest, on bond-fund income and on gains held 12 months or less; 15% on dividends and on gains held longer.
Gold held longer than 12 months is taxed at 22%. Short-term gains and losses are netted together, and long-term ones together (gold
included), then across; a short-term loss cancels gold gains before share gains. Losses left over keep their type and carry to later years without
limit. They never offset interest or dividends, and any left at the end are worth nothing; the small yearly allowance against wages ($3,000) isn't counted, because it depends on the account's size.

## Data

- US market and one-month T-bills: Ken French's library, monthly (saved in round 13).
- Dividends and consumer prices: Robert Shiller's file. A month's dividend is a twelfth of the yearly dividend over
  the previous month's price; the market's price change is its total return less that.
- SPY, IEF, GLD: Yahoo closes and distributions; T-bills for part 2 from the 13-week rate, as round 6.
- Everything is cut at 2022-12 before use; the sealed years stay sealed.

## How it is judged

**Windows.** Part 1 runs a fresh 20-year saver from every month end from 1927-04 to 2002-12 (909 savers, each making 240
deposits, all sold and taxed at the end). These overlap heavily: there are fewer than five separate 20-year stretches, so counts of windows
are descriptions, not odds. One saver also runs through the whole period, for the falls and the Sharpe test.

**Monthly return** = (value after trades - deposit) / last month's value after trades - 1. Value is net of the tax already owed on this year's sales, so
a December bill doesn't look like a market fall. The final sale and its tax are left out of falls and Sharpe, and count only in the ending money.
In the taxable account the Sharpe ratio is measured over T-bills after their own tax.

**Test A. Does it still do its job?** Round 6's test, unchanged, on the whole-period account: worst fall at most two
thirds of Hold's, and Sharpe at least Hold's. *Doesn't:* fall above two thirds, or the 95% range of the Sharpe gap entirely
below zero. *Unclear:* anything else. For the tax-free account this mostly repeats round 14, so it isn't a fresh test.

**Test B. Is it better than owning less in shares?** Trend against 70/30, saver by saver with the same start. Two parts: (1) the
median of Trend's ending money over 70/30's is at least 1; (2) Trend's worst fall is the smaller one for at least two thirds of savers.
*Yes:* both. *No:* neither, or a median below 0.95 whatever the falls. *Mixed:* anything else.

**Verdict for the trend exit, once for each account:** *holds up* if A is "does its job" and B is "yes"; *doesn't hold
up* if A is "doesn't" or B is "no"; *partly* otherwise.

**Two checks that can change it.** (1) A and the falls in B are repeated with every holding valued as if sold and taxed that day, since
Hold's untaxed gains flatter it. If the verdict changes, it becomes *partly*. (2) A is repeated on an account opened in 1940-01, and B on savers starting from then. If
the verdict changes, the words *depends on the 1930s* are added.

**Part 2** uses test A for Trend, 60/30/10 and Both against SPY, and Both against 60/30/10. With one 18-year stretch
it can only be a pointer.

**Also reported, with no pass mark:** what the middle, worst and best saver ended with, in deposits' worth of buying power;
how often Trend ended ahead of Hold; the same with nothing sold at
the end, since nobody has to sell everything at once; and how much is tax (the median Trend over Hold, taxable less tax-free).

## Exploratory (never used for the verdicts)

1. Tax rates: 12% and 0%; 40.8% and 23.8% (gold 31.8%); the main rates plus a 5% state tax (T-bill and Treasury interest exempt).
2. 10-year and 30-year savers; 20-year savers starting from 1940 and from 1970.
3. One lump sum instead of monthly deposits.
4. **New money only:** never sell; new money waits in T-bills while the signal is out and goes in when it returns.
5. Acting one month late.
6. Losses worth nothing. This is harsher than the wash-sale rule, which can delay a loss when the rule buys back within 30 days.
7. Part 1's three plans on SPY's own prices and dividends, 1999-10 to 2022-12.
8. 60/30/10 and Both, set back to the weights once a year.
9. Trend against 60/40 and 80/20, because 70% was set knowing how often the signal was in.
10. Trading costs of 0.50%.

## What we expect

Tax-free, Trend ends somewhat behind Hold and roughly level with or ahead of 70/30, with a smaller worst fall. Taxed, it
loses more, because its gains are taxed along the way while Hold puts most of the bill off to the end; the
middle saver probably ends 15 to 30% behind Hold. Test B is the one in doubt. Both should have the smallest
fall and the lowest return in part 2.

## Limits known in advance

Today's tax rates are put on history; real rates, and what a fund cost to own, were very different for most of these years.
Shiller's dividends are for the S&P 500's companies, used for the whole market. Trades happen at the same close that gives
the signal. Dividends are all taxed at the lower rate, though some just after a buy-back would not qualify. Nobody
can say which future resembles which past: in round 14 most of the protection came from a few deep crashes.

## Changed before anything was scored (2026-12-13)

An automated outside reader went through the first version (commit 9e04818) before any figure was computed. Adopted: test B could hardly come out "no" as first written, so
its fall half now counts savers and a median more than 5% behind is a "no"; the two checks that can change the verdict; tax owed is taken off the
value as it arises; after-tax T-bills in the Sharpe ratio; exact wording for netting losses, filling shortfalls and the timing of the last
month; explorations 9 and 10. Not adopted: solving the reset and its own tax together (the plan sells first, then pays, then
buys, as a person would). Tax on dividends and interest is now set aside as they arrive, so Hold isn't made to sell shares each December for
it. The "two thirds" and "5%" are judgement calls, fixed here before scoring.

## Data check (2026-12-13, no result shown)

1,149 month ends from 1927-04 to 2022-12, none missing. Shiller's dividend yields are within about 0.4 points of SPY's own payouts in every
year from 2000 to 2022, mostly within 0.1. Twelve early months have a slightly negative T-bill return, which lowers that month's taxed interest. With no tax and
no costs, the new account gives the same monthly returns as round 14 on the US market and round 6 on SPY, to 15 decimals.

---

Results go below this line after the run.

## Results (scored once, 2026-12-13). Checked by a second program the same day

**Trend exit: PARTLY, in both accounts.** Still cuts the worst falls by about half after tax, still costs money against simply holding.

**The 20-year monthly saver (909 of them, all sold and taxed at the end), middle saver's ending money in deposits' worth:**

| | Tax-free | Taxable | Middle worst fall, taxable | Worst fall of any saver, taxable |
|---|---|---|---|---|
| Hold | 538 | 471 | 47% | 84% |
| Trend exit | 502 | 427 | 22% | 45% |
| 70% shares, 30% T-bills | 429 | 379 | 33% | 70% |

- **Against holding:** saver by saver, the middle Trend account ended with 0.86 of Hold's money tax-free and 0.84 taxed (0.78 if nothing is sold at the end). It ended ahead for
  35% and 31% of savers, and had the smaller worst fall for 97%.
- **Against owning less in shares (test B): mixed.** The middle Trend account had 1.15 times the 70/30 mix's money tax-free and 1.10 times taxed, ahead for 80% and 77%. Its worst fall was the
  smaller one for only 66% and 64% of savers, just under the two thirds needed. In calmer 20-year stretches 70/30 fell less.
- **Test A** (one account, 1927 to 2022): worst fall 45% against 84% taxed, Sharpe 0.48 against 0.44: does its job. From 1940 it is still 27% against 51% taxed, but the Sharpe is lower, 0.52 against 0.56: unclear.
- **How the checks changed it:** tax-free, the verdict from 1940 alone would be "holds up", so the words *depends on the 1930s* apply; here the earlier years make it look worse in test B, not better. Taxed, it is "partly" every way.
- **Tax was a small part of the cost against Hold:** 2 points of the 16. Waiting on the sidelines while the market rose was the rest. (With nothing sold at the end tax matters more: 8 points.)

**Part 2, real funds, 2005 to 2022 (one stretch, so a pointer only), taxable:**

| | Growth a year | Worst fall | Sharpe |
|---|---|---|---|
| SPY | 8.4% | 51% | 0.54 |
| Trend exit | 6.7% | 22% | 0.57 |
| 60/30/10 | 7.1% | 29% | 0.68 |
| Both joined | 5.9% | 18% | 0.75 |

Joining the two gave the smallest fall and the least money: 262 deposits' worth after 216 deposits, against 407 for SPY. All three pass test A against SPY; none comes near beating it.

**Exploratory, worth knowing:** *new money only* (never sell; hold back new deposits while the signal is out) ended level with Hold (0.99) but barely softened falls (44% against 47% in the middle). Acting a month late kept most of the result.
Costs of 0.50% cut the lead over 70/30 to 1.02 taxed. At the highest tax rates Trend ended at 0.82 of Hold.

## Second program (2026-12-13)

Written from the plan and the raw files, without seeing these results. Same verdicts, and the same main figures for the savers: middle endings of 538, 502 and 429 tax-free and 471, 427 and 379 taxed; Trend's fall smaller than the mix's for 603 of 909 tax-free.
Part 2 matches tax-free, and for SPY and 60/30/10 taxed. Taxed, Trend and the joined mix differ a little (worst fall 23.0% against 22.3%, and 18.6% against 18.2%; growth within 0.1 points a year). Both switch in and out, so the tax on switches is the likely place. The cause wasn't traced. It changes no verdict. The exploratory figures and the random ranges weren't recalculated.
