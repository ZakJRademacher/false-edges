# Method

## What one record is

One **trade**: a rule's entry signal, the option bought (or spread opened) at that moment, and its exit.
Rules hold one trade at a time. Results are in **R**: the trade's profit or loss divided by the risk
planned at entry (for multi-day calls, the premium plus spread, the most they can lose; for same-day
trades, the loss at the stop, which a price gap can exceed). R makes trades of different sizes comparable; +0.05 means five cents
gained per dollar risked, on average.

## The three pricing methods (one per kind of rule)

| Kind | Rules | How the option is priced | 1R | Bid-ask cost (1×) |
|---|---|---|---|---|
| Same-day | the bot's two setups, M1, M2, L1, I2, I3, L2 | Delta estimate: delta sized so planned risk is about $50 (0.30–0.55); P&L = delta × fund move × 100, minus time decay of $4 per 30 minutes at QQQ $600 (scaled with price). Trades the bot would skip (risk above $90) are left out. | delta × stop × 100 + spread | $4 a contract, round trip |
| Multi-day | R1–R4 | Black-Scholes call, 0.60 delta, 45 days to expiry (90 for R4), at that day's VXN (Nasdaq-100 volatility index), 3-month T-bill rate and trailing dividend yield; revalued at exit with the exit day's values | premium + spread | 3% of the premium, round trip |
| Spreads | C1, C2 | Black-Scholes put calendar: sell the 1-month, buy the 3-month at the same strike; volatility for each expiry from Cboe's 30-, 93- and 182-day indexes (VIX, VIX3M, VIX6M), interpolated in total variance | debit + entry costs | max($5, 1.5% of the leg) per leg each way |

Time decay is not a trading cost: the cost slider on the page and the scorecard's multipliers scale only
the bid-ask spread.

**Model checks against real prices.** The multi-day model was compared with real 2024 QQQ option prices on
19 trades: on average it was $2.3 a trade more generous than the market (pass bar $15). That is an average,
not a bound on any single trade. An earlier model that used recent price swings instead of the volatility
index was $31.6 a trade too generous; that check came after round 2 had been scored, and the model was
replaced. The calendar model, on 7 real 2024 calendars, averaged $3.6 a trade more generous, but priced
the calendar's cost (debit) about 35% too high, so real results in R would be somewhat more negative. A flat-volatility model for selling put spreads overstated the seller's
credit by about 25% and the round was stopped (plans/research-plan-round4.md).

## The range

Each rule's 95% range is mean ± 1.96 × sample standard deviation / √n. A range that includes zero can't be
told apart from a rule with no edge. The range treats trades as independent; results cluster in time
(2008, 2020, 2022), so the true uncertainty is somewhat wider. With 14 rules, one range above zero by luck
would not have been surprising; none was. The pass bars written in each plan were stricter: a wider range for
testing several rules at once (z = 2.50 for four rules, 2.24 for two), at least 60 trades, both halves of
the period positive and, for multi-day rules, agreement on SPY.

## Periods

| Rules | Years | Why |
|---|---|---|
| Same-day | QQQ 2016–2022 | The training years of rounds 1–2; 2023–2026 was held back and never spent on a failed rule |
| Multi-day | QQQ 2001–2015 | Fifteen years not looked at before round 3; 1999–2000 only warms up the averages |
| Spreads | SPY 2009-10 to 2024 | VIX3M, needed for the curve, starts in September 2009 |

2025–2026 is sealed for every rule from rounds 1–5. The first backtest of the bot's own two rules ran
through December 2026, before the seal, so that block is not unseen for those rules or close variants.

## The scorecard

`research/scorecard.py` re-derives every published result on its own round's years, with one pricing
method per kind and the range above, and stores each rule at 0, 0.25, 0.5, 0.75, 1, 1.5 and 2× its assumed
bid-ask. It tests nothing new. Two consolidations follow: I1 (round 2) is L1 (round 1) once both include
time decay, so it appears once; and the bot's own two rules include time decay here, so they come out
lower (−0.226 and −0.155) than in the first backtest, which ignored decay (−0.13 and −0.11, 2016–2026).

"Measured today" on the page applies 0.75× to same-day rules ($3 median spread against the $4 assumed) and
0.37× to multi-day rules (1.1% of the premium against the 3% assumed), from live quotes on 2026-12-10
(results/measured_spreads.json). Spreads for the calendar legs were not measured; those rules stay at 1×.

## Known timing shortcuts

Left as they were run, and disclosed here because they would matter for a rule that passed:

- Daily rules decide and trade at the fund's 4:00 pm close using that day's volatility index close, which
  is set at 4:15 pm; exits are priced the same way.
- The calendar rule C2 decides on that day's VIX and VIX3M closes, also set after the fund's close.
- The put-spread screen picks strikes from the 9:45 am price but can take its entry price from bars
  between 9:30 and 9:45.

## What the data can't show

- Real fills. Every result uses modelled option prices or a delta estimate; only the 2024 checks and the
  put-spread screen use real option trades, and those are last-trade prices, not bid and ask.
- Other years for the spreads, other funds for the same-day rules, or any rule after 2024.
- That no edge exists. These rules, with these settings, on these years, show none after costs.
