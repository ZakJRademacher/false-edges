# Overnight research summary (2026-12-10)

**Bottom line: no strategy has passed a test set in advance. Don't fund the account for any of these rules.**
One weak lead (S3 on QQQ) and a clear diagnosis: an edge in QQQ is easy to find, but costs eat it once it's
traded as options.

## What was tested

| Step | What | Result |
|---|---|---|
| v1 backtest | Both live rules, 2016–2026, 4,639 trades | +0.01R before costs, −0.12R after. No edge. (backtest-2016-2026.md) |
| Round 1 | 4 intraday ideas from published research, 2016–2022 | 3 real in QQQ (+0.08 to +0.15R), all negative after a $4 spread. (research-plan-v2.md) |
| Round 2 | 3 intraday with time decay added, 3 multi-day (Black-Scholes) | Intraday all negative. Only S3 (buy a weak close, sell a strong close) passed screening. (research-plan-round2.md) |
| Validation | S3 once on 2023–2024 | +0.096R, 65% won, but range −0.014 to +0.206: **fails** (too few trades) |
| Real-option check | S3's 2024 trades priced with real Alpaca option prices | Model tracks real prices but is ~$30 a trade too kind |
| Round 2b | S3 unchanged on SPY, IWM, DIA | +0.03 / +0.01 / +0.00R: inconclusive, weakens S3 |

All plans were committed before their runs. **2025–2026 QQQ data is sealed for every rule from rounds 1–5.** Correction (independent review): the first v1 backtest (docs/backtest-2016-2026.md) ran through 2026-12-08, before the seal, so that block is *not* unseen for the v1 rules or close variants of them (M2, L1, L2, I1–I3).

## Why it keeps failing

A contract has fixed costs: the bid-ask spread on entry and exit, plus time decay (about $47 a day for a 7-day
near-the-money contract at QQQ $600, and about $125 for the 1-day contracts the bot buys now). An intraday QQQ
edge of 0.1R on a $50-risk trade is about $5, smaller than those costs. Multi-day trades on 30-day contracts
make costs a smaller share, which is why S3 got closest.

## Round 3 (afternoon): multi-day rules on 15 unseen years

`docs/research-plan-round3.md`. Four published multi-day rules (round 2's S1-S3 plus a monthly trend rule),
authors' settings, no tuning, scored once on 2001-2015 QQQ and SPY. Options priced with that day's VXN/VIX,
which tracks real 2024 option prices within $2.3 a trade. **All four fail**: every average is within 0.02R of
zero on both funds. Buying calls on well-known signals is about a fair bet once options are priced properly.

## Round 4 (evening): selling put spreads, stopped at the pricing check

`docs/research-plan-round4.md`. Monthly put spreads held to expiry. Before scoring, model credits were checked
against real 2024 put prices: the model gave the seller about 25% more than the market did on all 9 priced
spreads (skew: protective puts cost more than an at-the-money volatility index implies). That's about the
size of the edge being tested, so free data can't answer it; the round stopped and no data was spent.
Real option history with bid/ask would settle it: ORATS (2007 on, $199/month, smoothed quotes) or
HistoricalOptionData.com (2002 on, $1,150 one-off).

## Round 5 (night): SPY calendar spreads

`docs/research-plan-round5.md`. Monthly at-the-money SPY put calendars, priced with Cboe's free 1-, 3- and
6-month volatility (pricing check: within $3.6 a trade of real 2024 calendars). One run on 2009-10 to 2024-12:
**both rules lose** (every month −0.063R, range entirely below zero; contango-only −0.049R). Big moves before
the short leg expires (2018, 2020, 2022) outweigh the quiet months.

## Independent review and its idea (night)

An independent reviewer went over rounds 1–5: agrees no edge; flagged that 2025–2026 was already scored by the v1
backtest (corrected above) and a harmless RSI-0 bug (fixed). Its idea, selling a $1-wide 7-day SPY put spread
the morning after a weak close and closing it the next afternoon, was screened on real 2024 option prices
(`docs/research-screen-ibs-putspread.md`): +$2.8 a trade before costs (control +$1.4), −$17 after realistic
costs. **Fails**: four trips across the bid-ask cost far more than a $1 spread earns.

## Real spreads, measured today (read-only)

`scripts/log_spreads.py` records real Robinhood bid-ask spreads into `history/spreads.csv`. The 9:35 run was
lost to a network drop (the logger now opens a fresh session per snapshot and retries). Snapshots at 11:39,
13:00, 15:30 and 15:55 New York time.

Round-trip spread (ask − bid, $ a contract) for 0.30–0.55-delta QQQ calls and puts at 11:39, QQQ $641:

| Contracts | Expiry | Quotes | Median | Range | Median premium |
|---|---|---|---|---|---|
| Bot's (next day) | 2026-12-11 | 21 | $3 | $2–5 | $489 |
| 7-day | 2026-12-17 | 40 | $14 | $12–17 | $957 |
| 30-day (S3's) | 2027-01-08 | 53 | $20 | $15–26 | $1,802 |

What it settles:
- **Intraday:** my $4 guess was fair, even slightly cautious. The reviewer's ~$30 is far too high for the bot's
  contracts. So the intraday ideas failed on time decay, not on spreads. The conclusion stands.
- **S3:** the real spread is about $20, not the $10 the model used. That costs about 0.01R more a trade, and
  S3 already failed its validation test. This doesn't rescue it.
- **The two problems add up.** The real-option check's ~$30 gap was measured before any spread. It comes from
  implied volatility rising on the down days S3 buys and easing on the rebound. The extra $10 of spread is on
  top of that. Real-world S3 is about +$40 a trade on an ~$830 premium (about +0.05R), well inside the noise.

Afternoon snapshots (15:30, 15:55): _pending_.

## Decisions for Zak (my recommendation first)

1. **Keep the sealed 2025–2026 data for now.** S3's evidence is too weak to be worth spending the only clean
   test on it.
2. **Spreads are settled (above):** the bot's contracts cost about $3 to cross, so the cost model was fair and
   the conclusion stands. Short-term option buying loses to time decay, not to spreads.
3. **A different kind of idea, if you want to keep going:** selling options (defined-risk put spreads) to
   collect the volatility premium, the best-documented edge in options. It can't be tested honestly with
   what we have: it needs real implied-volatility history (a paid data set), and Robinhood options approval
   for spreads. Or **pause the bot**, which is also a reasonable outcome.

## Housekeeping

Your push-guard hook misreads `git push ... 2>&1` (it takes `2>` as the remote name). It then sees an old
version line in `pyproject.toml` and asks about a "release", even in Bypass mode. I now push without the
redirect. The hook itself is unchanged; fixing it is up to you.
