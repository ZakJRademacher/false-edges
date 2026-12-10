# Research round 2: decided before testing (written 2026-12-10, overnight)

Round 1 (docs/research-plan-v2.md) found intraday edges that are real in QQQ itself (+0.08 to +0.15R) but are
eaten by option costs. Round 2 does two things: prices options more realistically, and tests multi-day holds,
where a QQQ move is large compared with the fixed cost of a contract.

## Data periods (round 1's held-out block is now split)

- **Screening:** 2016-01-01 to 2022-12-31. Every candidate is run here.
- **Validation:** 2023-01-01 to 2024-12-31. One run only, for at most 3 finalists.
- **Final:** 2025-01-01 to 2026-11-30. **Sealed.** Not loaded or scored in round 2; kept for Zak's review.

## Costs

- **Intraday candidates:** the round 1 estimate (delta 0.30–0.55 sized for $50 risk), with costs of a $4 spread
  plus time decay of **$4 per 30 minutes held × QQQ/600**. An independent Black-Scholes check gives is $3.64 for a 7-day
  near-the-money contract on a trading-hours clock (6.5-hour day). Note that the bot today buys 1-day
  contracts, which decay about 2.6 times faster.
- **Multi-day candidates:** a Black-Scholes price for the real option on the real QQQ path, which captures
  delta, gamma and decay together.
  - The contract: a call (or put for short signals) with **30 calendar days** to expiry at entry, strike set
    for a **0.50 delta**, interest rate 0.
  - Volatility: the 20-day realised volatility of daily closes, annualised, **+2 points, floor 12%**, fixed
    at entry for the whole hold.
  - Spread: **$10 per contract** in total (entry and exit).
  - **1R = premium paid + spread** (the most a trade can lose).
- **Sensitivity:** reported for spreads of $4 and $30. These numbers don't decide anything.

## Candidates (fixed now; each from published work or round 1)

| Id | Kind | Rule |
|---|---|---|
| I1 | Intraday | Round 1's L1 (whole-day move ≥ 0.25%, enter close − 30, exit close − 5) |
| I2 | Intraday | L1 with move ≥ 0.50% |
| I3 | Intraday | L1 with move ≥ 1.00% (Gao et al.: stronger on volatile days) |
| S1 | Multi-day, long | RSI(2) < 10 and price above the 200-day average (Connors & Alvarez 2008). Exit when price closes above the 5-day average, or after 10 trading days |
| S2 | Multi-day, long | Turn of the month (Lakonishok & Smidt 1988): buy the day before the month's last trading day, sell on the 3rd trading day of the new month |
| S3 | Multi-day, long | Internal bar strength (close − low)/(high − low) < 0.2 (Pagonidis 2013). Exit at the first close with IBS > 0.8, or after 5 trading days |

Multi-day trades act at **15:55** (the bot's last chance before the close). Today's indicators use the 15:55
price as today's close, with earlier days' real closes, so nothing looks ahead. One trade at a time per
candidate.

## Gates

1. **Screening:** the option result's 95% range is above zero (base costs), the average is positive in both
   2016–2019 and 2020–2022, and there are at least 60 trades.
2. **Validation:** up to 3 finalists, ranked by screening average, run once on 2023–2024. A finalist passes
   if its 95% range, widened to z = 2.39 for three tests, is above zero.
3. **Final** (Zak's call): a single run on the sealed 2025–2026 data, then paper trading. A multi-day
   strategy would also mean changing the bot from intraday to swing trading, and the risk per trade (the
   premium) would be far above $50. Both are Zak's decisions.

## Result (run 2026-12-10, overnight)

**Screening, 2016–2022 (option result, base costs):**

| Id | Trades | Won | Avg R (95% range) | 2016–19 / 2020–22 | Dollars | Notes |
|---|---|---|---|---|---|---|
| I1 | 1,295 | 38% | −0.088 (−0.138 to −0.038) | −0.18 / +0.01 | −$2,669 | decay sinks it |
| I2 | 999 | 40% | −0.080 (−0.141 to −0.019) | −0.17 / −0.00 | −$2,113 | |
| I3 | 593 | 40% | −0.066 (−0.156 to +0.024) | −0.13 / −0.03 | −$1,319 | |
| S1 | 47 | 57% | +0.098 (−0.043 to +0.239) | +0.02 / +0.20 | +$2,172 | too few trades (< 60) |
| S2 | 82 | 51% | +0.030 (−0.077 to +0.137) | +0.01 / +0.06 | +$989 | |
| **S3** | **220** | **66%** | **+0.076 (+0.026 to +0.126)** | **+0.07 / +0.08** | **+$8,060** | **the only finalist**; avg premium $625 |

**Validation, 2023–2024 (one run, S3 only, z = 1.96):** 65 trades, 65% won, **+0.096R (−0.014 to +0.206)**,
+$3,982, average premium $832. With a $4 spread: +0.105R; with $30: +0.069R. **FAIL under the gate**: the
range includes zero. The average is as high as in screening, but 65 trades is too few to rule out luck.

**Status:** S3 is the one promising lead: a consistent sign across 2016–2019, 2020–2022 and 2023–2024, but not
confirmed. The 2025–2026 block is still sealed.
