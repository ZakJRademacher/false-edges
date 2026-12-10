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

All plans were committed before their runs. **2025–2026 QQQ data is still sealed** (never loaded).

## Why it keeps failing

A contract has fixed costs: the bid-ask spread on entry and exit, plus time decay (about $47 a day for a 7-day
near-the-money contract at QQQ $600, and about $125 for the 1-day contracts the bot buys now). An intraday QQQ
edge of 0.1R on a $50-risk trade is about $5, smaller than those costs. Multi-day trades on 30-day contracts
make costs a smaller share, which is why S3 got closest.

## Running today (read-only)

`scripts/log_spreads.py` records real Robinhood bid-ask spreads at 9:35, 10:00, 15:30 and 15:55 New York time,
into `history/spreads.csv`. This settles the one big unknown: my $4-per-contract guess, or The reviewer's ~$30.

## Decisions for Zak (my recommendation first)

1. **Keep the sealed 2025–2026 data for now.** S3's evidence is too weak to be worth spending the only clean
   test on it.
2. **Read the spread numbers this afternoon.**
   - If real spreads on the bot's contracts are about $4 or less, the cost model was fair and the conclusion
     stands.
   - If they're much higher, options at this account size are a dead end for short-term rules.
3. **A different kind of idea, if you want to keep going:** selling options (defined-risk put spreads) to
   collect the volatility premium, the best-documented edge in options. It can't be tested honestly with
   what we have: it needs real implied-volatility history (a paid data set), and Robinhood options approval
   for spreads. Or **pause the bot**, which is also a reasonable outcome.

## Housekeeping

Your push-guard hook misreads `git push ... 2>&1` (it takes `2>` as the remote name). It then sees an old
version line in `pyproject.toml` and asks about a "release", even in Bypass mode. I now push without the
redirect. The hook itself is unchanged; fixing it is up to you.
