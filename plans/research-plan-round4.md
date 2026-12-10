# Research round 4: selling put spreads (written before testing, 2026-12-10)

## Why this round

Rounds 1–3 showed that **buying** options on well-known signals is about a fair bet before costs and a small
loser after them. The other side of that trade is the seller. The best-documented edge in options is that
implied volatility usually runs above the volatility that follows (the "volatility risk premium"), so sellers
are paid a little more than the risk they take, most of the time, and lose heavily in crashes. Cboe's own
put-writing index (PUT, since 1986) is the standard published example.

Same method as round 3: decided now, no tuning, scored once on years never used for selling rules.

## Goals, non-goals, anti-goals

- **Goal:** find out whether selling defined-risk put spreads on QQQ and SPY makes money after costs, across
  2001–2015 (dot-com bust and 2008 included), and if so confirm it on 2016–2024.
- **Non-goals:** call spreads or iron condors (index call options are cheap relative to puts, so the premium
  sits on the put side); naked or cash-secured puts (a $640 QQQ put ties up $64,000); early profit-taking
  (needs exit prices the model can't check); changing the live bot.
- **Anti-goals:** trying strike widths or timing filters until one passes; loading 2025–2026 (sealed).

## Data and pricing

Round 3's daily data (`scripts/daily_history.py`): QQQ, SPY, VXN, VIX, T-bill rate, dividends. Black-Scholes
with the day's VXN (QQQ) or VIX (SPY), interest and dividend yield, as in round 3.

Trades are **held to expiry**, so only the entry price is modelled. The exit is the spread's value at the
expiry-day close (`max(K_short − S, 0) − max(K_long − S, 0)`), which needs no model.

## Rules (fixed now)

Each month, on the first trading day after the monthly expiry (the third Friday), sell one put spread on the
next monthly expiry (26–40 days away), at that day's close:

| Id | Sell | Buy |
|---|---|---|
| P1 | put at **0.30 delta** | put at **0.15 delta** |
| P2 | put at **0.20 delta** | put at **0.10 delta** |

P1 is closer to the money (more credit, more often hit); P2 is further out. Strikes come from the model at
the day's VXN/VIX, rounded to the nearest $1. If the expiry Friday is a market holiday, the expiry is the
trading day before it.

- **Credit** = short put price − long put price (model, ×100).
- **Costs:** half the bid-ask spread on each leg, each time it's traded: **max($5, 1.5% of that leg's price)**
  per leg at entry, and the same again at expiry only if the spread finishes in the money (worthless
  options expire at no cost). 1.5% of the price is half the 3% round trip used in round 3; $5 is half a
  10-cent quote, the usual minimum before penny pricing. Sensitivity at half and double is reported but
  decides nothing.
- **1R = the most the trade can lose** = (strike gap × 100) − credit + entry costs.
- R = (credit − value at expiry × 100 − all costs) ÷ 1R.

## Pricing check before the run (2024, real Alpaca option prices)

The model prices both legs at one volatility (VXN is for options near the money), but real out-of-the-money
puts carry higher implied volatility ("skew"). For each P1 and P2 entry from Feb to Dec 2024, take the real
puts nearest the model's strikes, on the model's expiry, last trade at 15:55, and compare real credit with
model credit.

- If the model's average credit is **more than 10% above** the real credit, stop and report: the model would
  flatter the seller.
- If it's below the real credit, the model is cautious (it gives the seller less than the market paid). The
  run goes ahead on the model's prices, and the gap is reported.

## Test periods

- **Scoring:** 2001-02-01 to 2015-12-31, QQQ and SPY. Halves: 2001–2008 and 2009–2015.
- **Confirmation, only for a rule that passes:** 2016-01-01 to 2024-12-31, one run, same pass bar. Selling
  rules have never been tested on those years.
- **2025–2026 stays sealed.** Zak decides on it after reviewing.

## Pass bar (all must hold, base costs)

1. QQQ: at least **60 trades**, and the 95% range of average R is above zero at **z = 2.24** (two rules
   tested).
2. SPY: average R above zero.
3. QQQ average R above zero in **both halves**.

Also reported: win rate, worst month, worst losing streak, worst drawdown in R, the 2008 crash months, and
costs at half and double.

A rule that fails is not adjusted and rerun.

## What it would take to trade it (for later, not tested here)

- Robinhood options approval for spreads (level 3).
- P1 on QQQ near $640 has strikes about 3% apart: about $2,000 between strikes, so roughly $1,600–1,800 at
  risk per spread. That's the account size per open trade.

## Build

- `scripts/research4.py`: expiry calendar, strikes, credit, costs, settlement, report, pass bar. It reuses
  round 3's data and Black-Scholes. A marker file allows one scoring run and one confirmation run.
- `scripts/option_check.py --puts`: the 2024 pricing check above.
- Tests: third-Friday and holiday expiry dates; credit and 1R by hand; settlement at expiry (above, between
  and below the strikes); costs at expiry only when in the money; the pass bar.

## Pricing check result (2026-12-10): FAIL, round stopped

`scripts/option_check.py --puts`, real QQQ put prices from Alpaca, Feb–Dec 2024. Few strikes trade at 15:55,
so only 5 of 20 spreads could be priced; a daily-close cross-check (information only) found 4.

| Check | Spreads priced | Model credit vs real |
|---|---|---|
| P1, last trade at 15:55 | 4 | real $226, model $291: **+29%** |
| P2, last trade at 15:55 | 1 | real $104, model $141: **+36%** |
| Daily close, P1 + P2 | 4 | +13% to +41%, median about +22% |

On all 9 priced spreads the model gave the seller more than the market did. That's skew: out-of-the-money
puts carry higher implied volatility than VXN (an at-the-money index), so the put you buy for protection
costs more and the spread pays less. The gate (10%) fails, so **scoring was not run**; the marker was never
written and 2001–2024 is still unused for selling rules.

A ~25% credit overstatement is about the size of the edge being tested, so a flat-volatility model can't
answer this question either way. Testing it fairly needs real option prices (full chains with bid and ask)
for the test years, or a skew model checked against them.
