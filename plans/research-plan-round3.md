# Research round 3: multi-day rules on unseen years (written before testing, 2026-12-10)

## Why this round

Rounds 1–2 showed that intraday edges in QQQ are real but too small to beat an option's spread and time decay.
The only results still positive after option costs were the multi-day rules (S1 +0.10R, S2 +0.03R, S3 +0.08R
on 2016–2022), and S3, the only one with enough trades, failed its validation run. Zak's direction: look at
longer horizons, **avoid overfitting**, and **don't wait months for live data**.

The answer to both is history nobody has looked at. Multi-day rules need only one price a day, and daily
prices go back to 1999. **2001–2015 has never been loaded or scored in this project.** It is used once, here.

## Goals, non-goals, anti-goals

- **Goal:** find out whether any published multi-day rule makes money with real-world option costs, on 15
  unseen years, on QQQ and SPY.
- **Non-goals:** tuning settings; short or put trades; changing the live bot (that comes only after a pass
  and Zak's review); account sizing (results are in R, which doesn't depend on size).
- **Anti-goals:** trying variants until something passes; loading the sealed 2025–2026 block; reporting a
  pass that rests on one lucky stretch.

## Approaches considered

- **A. Published rules with the authors' settings, no tuning, one run (chosen by Zak).** Nothing is fitted,
  so there is almost nothing to overfit.
- **B. Walk-forward tuning.** More flexible, but every tuned setting is another chance to fit luck.
- **C. A, plus a second fund.** Chosen together with A: a rule must also make money on SPY over the same
  years, so a QQQ-only fluke can't pass.

## Data (free, cached in `history/daily/`, git-ignored)

| What | Source | From |
|---|---|---|
| QQQ, SPY daily open/high/low/close, dividends, splits | Yahoo chart API | 1999 |
| VXN (Nasdaq-100 implied volatility) | Yahoo `^VXN` (Cboe's own file only starts 2009-09) | 2001-01-23 |
| VIX (S&P 500 implied volatility) | Cboe `VIX_History.csv` | 1990 |
| 3-month T-bill rate | Yahoo `^IRX` | 1999 |

Data checks before any rule is scored:
- Yahoo VXN matches Cboe VXN on the 2009-09 to 2015 overlap (median gap under 0.1 points).
- No missing days in QQQ or SPY; prices are split-adjusted (QQQ split 2:1 in March 2000). Prices are not
  dividend-adjusted (option strikes are set on the traded price).
- A gap-filled day (a missing VXN/VIX/T-bill value) uses the last known value, and the count is reported.

## Test period

**2001-02-01 to 2015-12-31**, for both funds (VXN starts in late January 2001; the 200-day averages need the
1999–2000 data, which is used for warm-up only). Reported in two halves too: 2001–2008 and 2009–2015.

2016–2024 is **not** used: S1–S3 were already seen there. The 2025–2026 block stays **sealed**.

## Rules (fixed now; authors' settings; long calls only; signals on the close, trades at the close)

| Id | Rule | Exit |
|---|---|---|
| R1 | RSI(2) < 10 and close above its 200-day average (Connors & Alvarez 2008) | Close above the 5-day average, or after 10 trading days |
| R2 | Turn of the month (Lakonishok & Smidt 1988): buy at the close of the day before the month's last trading day | Close of the 3rd trading day of the new month |
| R3 | Internal bar strength (close − low)/(high − low) < 0.2 (Pagonidis 2013) | First close with IBS > 0.8, or after 5 trading days |
| R4 | Trend (Faber 2007): at the last close of a month, close above the 10-month average of month-end closes | Last close of the next month (re-entered if the signal still holds) |

R1–R3 are round 2's S1–S3, unchanged. Only one trade per rule is open at a time; a signal while a trade is
open is ignored.

## Option pricing

- Black-Scholes with interest (the T-bill rate) and dividends (trailing 12-month dividends ÷ price).
- **Volatility = that day's VXN (QQQ) or VIX (SPY)**, read again at exit, so the option gets cheaper or
  dearer as fear rises and falls. Round 2 fixed volatility at entry, which is why its model was ~$30 a trade
  too kind to S3.
- VXN and VIX measure 30-day, at-the-money options. Using them for 45- and 90-day, slightly in-the-money
  contracts is an approximation; the pricing check below shows how much it matters.
- **Contract:** a call with strike set for a **0.60 delta** (slightly in the money, so less of the price is
  time value).
  - R1–R3: **45 calendar days** to expiry (at least 3× the longest hold, so decay per day stays low).
  - R4: **90 calendar days** to expiry (holds about a month).
- **Spread:** **3% of the premium** for the round trip. That's 2–3 times what Robinhood showed today ($20 on
  a $1,800 30-day contract is 1.1%), since spreads were wider before penny pricing (2007–2010).
  Sensitivity at 1% and 6% is reported but decides nothing.
- **1R = premium + spread** (the most a trade can lose).

**Pricing check before the run:** round 2's real-option check (S3's 2024 trades against real Alpaca option
prices) is rerun with this pricing. If the model is still more than $15 a trade too kind on average, stop
and report; the round doesn't run.

## Corrections before the run (after an independent code review, nothing scored yet)

- R2's wording was ambiguous ("two trading days before month end"). The plan also says R1–R3 are round 2's
  rules unchanged, and round 2 buys at the close of the day before the month's last trading day. That
  governs; the table now says so.
- The dividend yield is recomputed at exit (as in the pricing gate), not frozen at entry.
- Known limitation, kept: VIX and VXN closing values are set at 4:15 New York time, 15 minutes after QQQ and
  SPY close. Entry prices therefore use 15 minutes of later volatility. The signals use only fund prices, and
  QQQ and SPY options also traded until 4:15, so the effect is small and has no consistent direction.

## Pass bar (all must hold, using the 3% spread)

1. QQQ 2001–2015: at least **60 trades**, and the 95% range of the average R is above zero, using
   **z = 2.50** instead of 1.96 (four rules are tested, so each needs stronger evidence).
2. SPY 2001–2015: average R above zero.
3. QQQ average R above zero in **both halves** (2001–2008 and 2009–2015).

A rule that passes becomes a candidate for one run on the sealed 2025–2026 block, **only after Zak reviews it**.
A rule that fails is not adjusted and rerun.

## What gets reported

For each rule and fund: trades, win rate, average R with its range, each half, dollars per $1,000 risked,
worst losing streak, worst drawdown, and the 1%/6% spread sensitivity.

## Build

- `scripts/daily_history.py`: fetch and cache the four data sets, plus the data checks.
- `scripts/research3.py`: rules, pricing, report. It reuses Black-Scholes, RSI and IBS from
  `scripts/research2.py`, adding interest and dividends.
- Tests: Black-Scholes with interest and dividends against textbook values (Hull) and put-call parity; each
  rule on a small hand-made price series; the pass bar.
- A marker file (`history/round3_used.txt`) stops a second scoring run.

Note: this is research code, separate from the bot. It doesn't count toward the bot's line budget, but the
repo's Python under `optbot/` and `scripts/` is already about 3,300 lines including research scripts.

## Pricing gate result (2026-12-10)

`scripts/option_check.py --vol vxn` on S3's 19 priced 2024 trades: real −$1,013, model −$969 before spread.
The model is **$2.3 a trade kinder** than real prices (round 2's stand-in: $31.6). Gate ($15) passed.

## Results (one run, 2026-12-10; marker history/round3_used.txt, report history/round3_report.txt)

Average R at a 3% spread, 95% range at z = 2.50, 2001-02-01 to 2015-12-31:

| Rule | QQQ trades | QQQ avg R (range) | 2001–08 / 2009–15 | SPY trades | SPY avg R | 1% / 6% spread (QQQ) | Verdict |
|---|---|---|---|---|---|---|---|
| R1 pullback in uptrend | 117 | +0.001 (−0.052 to +0.054) | −0.014 / +0.012 | 99 | −0.005 | +0.021 / −0.027 | FAIL |
| R2 turn of month | 178 | −0.001 (−0.060 to +0.058) | −0.020 / +0.021 | 178 | −0.004 | +0.019 / −0.029 | FAIL |
| R3 IBS rebound | 475 | −0.008 (−0.035 to +0.019) | −0.019 / +0.006 | 481 | −0.010 | +0.012 / −0.036 | FAIL |
| R4 monthly trend | 118 | +0.019 (−0.081 to +0.118) | −0.070 / +0.081 | 121 | +0.022 | +0.039 / −0.010 | FAIL |

**No rule passes.** Every average is within 0.02R of zero on both funds; even at a 1% spread (today's
Robinhood level) the best is +0.04R, inside the noise. Per the plan, no rule is adjusted and rerun, and the
sealed 2025–2026 block stays sealed.

What it means: once options are priced with real implied volatility (VXN/VIX, confirmed against real 2024
prices), buying calls on these signals is a fair bet before costs and a small loser after them. The price
of an option already includes what these well-known patterns are worth.
