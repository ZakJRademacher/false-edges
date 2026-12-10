# Decision memo: don't fund the bot

**Decision.** The options bot stays unfunded. None of the 17 rules tested, including the bot's own two,
showed a result that could be told apart from luck after the cost of trading options, and none did with
the bid-ask spread set to zero.

**Why.**
- The bot's own rules lose about 0.16 to 0.23 of every dollar risked once time decay is counted (QQQ
  2016–2022). Before any option cost they behave like coin flips.
- Same-day patterns in QQQ are real but smaller than an option's time decay over the hours held.
- Multi-day rules, priced with that day's volatility index, are a fair bet: within a few cents of zero on
  fifteen years none of them had been tuned on.
- Buying calendar spreads loses money: big moves before the short option expires outweigh the quiet months.

**What would change it.** Selling options (collecting the fear premium instead of paying it) is the one
approach with a long published record. Testing it honestly needs historical option quotes with bid and ask
(paid data), because the free model overstated the seller's credit by about as much as the edge itself.
The next step, if funded: a written plan, one run on paid quote history, then a small live trial.

**Check first.** That the paid data covers enough stressful years (2008, 2020, 2022), that the pass bar is
written before the run, and that the live trial's loss limit is set before the first trade.
