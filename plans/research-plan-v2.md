# Rule candidates for v2: decided before testing (written 2026-12-09)

The v1 rules have no edge over 2016–2026 (docs/backtest-2016-2026.md). This file fixes, **before any of
these candidates is run**, what will be tried and what counts as a pass, so the result can't be shaped by
trying variants until one looks good. Its commit time is the proof of order.

## Data split

- **Training years:** 2016-01-01 to 2022-12-31. Every candidate is scored here.
- **Held-out years:** 2023-01-01 to 2026-11-30 (full-feed months only). Touched **once**, by one candidate
  at most. No other candidate's held-out numbers are computed.

## Candidates (four, each from published research, none tuned on our data)

Each uses the v1 machinery unchanged: completed 1-minute bars, the v1 stop rules and minimum stop
(0.15% of price), play-out to stop, target or time, and the same $50-risk option estimate.

| Id | Idea | Entry and direction | Stop | Target | Exit by |
|---|---|---|---|---|---|
| M1 | First five minutes set the day's direction (Zarattini & Aziz 2023, 5-minute opening range on QQQ) | At 9:35: call if the 9:34 bar's close is above the 9:30 bar's open, put if below; none if equal | Far side of the 9:30–9:34 range | None | Close − 5 min |
| M2 | v1 breakout, but let winners run | v1 morning signal unchanged | v1 | None | Close − 5 min |
| L1 | Whole-day move predicts the last half hour (Baltussen, Da, Lammers & Martens 2021) | At close − 30 min: direction of the move from the previous close to now, if at least 0.25% | v1 late (0.25%) | None | Close − 5 min |
| L2 | First and second-to-last half hours agree (Gao, Han, Li & Zhou 2018) | At close − 30 min: v1 late signal (previous close to 10:00, at least 0.25%), only if the close − 60 → close − 30 move has the same sign | v1 late (0.25%) | None | Close − 5 min |

## Pass test

1. **Training:** a candidate qualifies if, over the training years, the option estimate's 95% range is
   entirely above zero (lower bound > 0).
2. **Selection:** of those that qualify, only the one with the highest training average goes on. If none
   qualify, the held-out years stay untouched and the answer is "no v2 from these ideas".
3. **Held-out:** the selected candidate passes if its option estimate's 95% range over the held-out years is
   entirely above zero.
4. **Before any money:** a pass still needs a time-decay check. The option estimate ignores decay, which
   matters for the all-day holds in M1 and M2 on contracts 1–7 days from expiry. Then a stretch of paper
   trading.
