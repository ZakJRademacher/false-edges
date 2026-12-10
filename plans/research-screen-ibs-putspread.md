# Screen: selling a small SPY put spread after a weak close (written before running, 2026-12-10)

Idea from an independent review of rounds 1–5. S3's rebound after a weak close (IBS < 0.2) was real in the funds
themselves, but buying calls paid the high option prices that follow a down day. Selling a put spread
collects them instead, and both the rebound and calming fear help the seller.

This is a **screen**, not a verdict. Real 2024 option prices are sparse (last trades only, no quotes) and the
year has only about 50 signals. A pass earns a forward paper test with live Robinhood quotes; a fail ends it.

## The trade (fixed now)

- **Signal:** SPY's daily IBS = (close − low) ÷ (high − low) < 0.2 (Yahoo daily bars).
- **Entry:** the next trading day, at the last option trade between 9:30 and 9:45 New York time.
- **Spread:** sell the put at the largest whole-dollar strike below SPY's 9:45 price; buy the put $1 lower.
  Expiry 7 calendar days after entry, or the next trading day if that's closed.
- **Exit:** the trading day after entry, at the last trade between 15:00 and 15:45.
- **Prices:** Alpaca 1-minute option trade bars (free, from Feb 2024). A trade with a missing price on any leg
  is skipped and counted.
- **Period:** 2024-02-15 to 2024-12-31.

## Costs

Measured on Robinhood today (13:44, read-only): SPY ~7-day puts just below the money had bid-ask gaps of
$9–15 on most strikes and up to ~$36 on the two nearest, so half the gap is **about $5–13 per leg per trade**.
Each round trip crosses four times (two legs in, two out).

- **Base cost: $5 per leg per crossing ($20 a trade)**, which assumes patient limit orders filling well inside
  the quote.
- Sensitivity: $0 (gross), $2.50 and $10 per crossing. Reported, not deciding.
- 1R = $100 − credit + entry costs (the most the spread can lose).

## Control

The same trade entered **every** trading day, signal or not, with the same rules. If the signal's trades do
no better than the control before costs, the signal adds nothing.

## Pass bar (all must hold)

1. At least 30 priced signal trades.
2. Average profit after base costs above zero.
3. Average gross profit above the every-day control's.
4. Average profit after base costs above zero in both halves (Feb–Jul and Aug–Dec 2024).

One run; settings are not changed afterwards. 2025–2026 is not touched.
