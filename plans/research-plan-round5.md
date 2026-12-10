# Research round 5: SPY calendar spreads (written before testing, 2026-12-10)

## Why this round

Rounds 1–3: buying options on price signals is about break-even once options are priced properly. Round 4:
selling put spreads couldn't be tested, because free data misprices strikes far from the current price (skew).

A **calendar spread** sells a 1-month option and buys a ~3-month option at the **same strike, near the current
price**. It bets that short-dated options are more overpriced than longer-dated ones, a documented form of
the seller's edge. Both legs sit near the money, where free volatility indexes price options accurately
(round 3's check: within $2.30 a trade), and Cboe publishes free 1-, 3- and 6-month S&P 500 volatility, which
gives the price of each leg. Zak has no trading capital now: this is research for later.

## Goals, non-goals, anti-goals

- **Goal:** does a monthly at-the-money SPY put calendar make money after costs, 2009–2024?
- **Non-goals:** QQQ (no free 3-month Nasdaq volatility index); calendars away from the money; adjusting the
  position mid-trade; trading it now.
- **Anti-goals:** trying expiries, strikes or filters until one passes; loading 2025–2026 (sealed).

## Data (free, cached in `history/daily/`)

SPY prices and dividends, T-bill rate (Yahoo, as before). Cboe S&P 500 volatility: VIX (30 days), VIX3M
(93 days, from 2009-09-18), VIX6M (182 days, from 2008).

**Volatility for any expiry** is interpolated in total variance (σ²·T) between the 30-, 93- and 182-day points;
below 30 days, VIX is used as is. These indexes are built from S&P 500 index options; SPY options track them
closely, and the pricing check below measures how closely.

## The trade (fixed now)

Each month, on the first trading day after the monthly expiry (third Friday), at the close:
- **Sell** one SPY **put** expiring at the next monthly expiry (25–35 days).
- **Buy** one SPY put at the **same strike**, expiring **two monthly expiries later** (about 3 months).
- Strike: the SPY close rounded to the nearest $1. (Puts, not calls: a short call can be assigned early just
  before SPY's quarterly dividend.)
- **Exit at the short leg's expiry close:** the short put is worth its intrinsic value; the long put (about 2
  months left) is priced at that day's interpolated volatility.

| Id | Rule |
|---|---|
| C1 | Every month |
| C2 | Only when VIX is below VIX3M at entry (the normal, calm shape). Calendars are known to suffer when short-term fear spikes above long-term |

**Costs:** as round 4, half the bid-ask per leg per trade, max($5, 1.5% of the leg's price): both legs at entry,
the long leg at exit, and the short leg at exit only if it finishes in the money. Half and double reported,
deciding nothing.

**1R = the debit paid + entry costs** (the most a calendar can lose, near enough).

## Pricing check before the run (2024, real Alpaca SPY option prices)

For each 2024 entry (Feb–Dec): the real short and long puts at the trade's strike and expiries, last trade at
15:55 on the entry day, and the real long put at 15:55 on the exit day. Compare real and model **profit per
trade, before costs**.

- If the model is **more than $15 a trade kinder** than real prices on average, stop and report.
- Also reported: the average debit, model against real.

## Test period and pass bar

**One run on 2009-10-01 to 2024-12-31** (about 180 monthly trades). Calendars have never been tested on any of
these years. The earlier rounds' split into scoring and confirmation years is dropped here, because 6 years
alone (about 75 trades) is too few to detect a modest edge. The sealed 2025–2026 block stays the
confirmation, for Zak to decide on.

The pass bar (all must hold, base costs):
1. At least **60 trades**, and the 95% range of the average R is above zero at **z = 2.24** (two rules).
2. Average R above zero in **both halves**: 2009–2016 and 2017–2024.

There's no second fund this round (no free 3-month Nasdaq index), so the halves carry more weight. Also
reported: win rate, worst trade, worst drawdown, Feb–Mar 2020 and 2022, and costs at half and double.

A rule that fails is not adjusted and rerun.

## What it would take to trade it (later)

Robinhood options approval for spreads. An at-the-money SPY put calendar near $600 costs about $800–1,200,
which is also the most it can lose.

## Build

- `scripts/daily_history.py`: add VIX3M and VIX6M (Cboe).
- `scripts/research5.py`: volatility interpolation, expiries (reusing round 4's monthly expiry), trade
  pricing, costs, report; the pass bar reuses round 3's. A marker allows one run.
- `scripts/option_check.py --calendars`: the 2024 pricing check.
- Tests: interpolation (at the index points, between them, below 30 days); expiry dates; profit by hand with
  set prices; costs; the C2 filter.

## Pricing check result (2026-12-10): PASS

`scripts/option_check.py --calendars`, real SPY put prices from Alpaca (last trade at 15:55), Feb–Dec 2024:
7 of 10 calendars priced. Average profit before costs: real +$70, model +$73, so the model is **$3.6 a trade
kinder** (gate $15). The model's debit is about 35% higher than real ($700 against $518): VIX-style indexes
are variance-swap rates, which sit above at-the-money implied volatility. Profit still matches, because
both legs are overpriced alike. Overstating the debit makes 1R larger, so R values are pulled toward zero
(cautious in size, neutral in sign).

## Corrections before the run (independent review, nothing scored yet)

- Volatility curves are built only for days in the test period; any missing value stops the run (SPY data
  starts in 1999, before VIX3M existed, which would have crashed it).
- Known limitation, kept as in round 3: Cboe volatility closes are set at 4:15, 15 minutes after SPY's close.
  This touches the C2 filter and both price marks. SPY options also trade until 4:15.

## Results (one run, 2026-12-10; marker history/round5_used.txt, report history/round5_report.txt)

SPY, 2009-10-01 to 2024-12-31, base costs, 95% range at z = 2.24 (the report's failure reasons say "QQQ"
because round 3's pass-bar function names its first fund that way; here it is SPY):

| Rule | Trades | Won | Avg R (range) | 2009–16 / 2017–24 | Costs ×½ / ×2 | Worst stretch | Verdict |
|---|---|---|---|---|---|---|---|
| C1 every month | 182 | 47% | **−0.063 (−0.122 to −0.003)** | −0.059 / −0.066 | −0.024 / −0.135 | Feb–Mar 2020: −0.82, −0.92; 2022 avg −0.17 | FAIL |
| C2 only in contango | 173 | 48% | −0.049 (−0.108 to +0.009) | −0.060 / −0.040 | −0.012 / −0.120 | 2022 avg −0.17 | FAIL |

**Both fail, and C1 loses money with statistical confidence.** Even at half the costs both are negative. An
at-the-money calendar loses when SPY moves a lot before the short leg expires (2018, 2020, 2022), and the
premium collected in quiet months doesn't make up for it. The contango filter helps a little, not enough.
The model's debit runs ~35% high (pricing check), so real R values would be somewhat *more* negative.
