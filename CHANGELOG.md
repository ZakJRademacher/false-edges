# Changelog

## 2.0.0 - 2026-12-15

The case study now covers the stock research as well as the options bot.

- 118 rules, each written down before it ran: the bot's options rules, share rules I put together, 33 textbook rules, a trading community's day trades, 35 edges claimed in public, and options on single companies.
- Every verdict is judged at one bar that rises with every try (164 in all), with the same standard both ways. None cleared it; 10 were reliably worse, 99 can't be told from luck and 9 couldn't be judged.
- Three short pages replace the one long page: Findings, Paper and Engineering. Every figure in the text is filled in from `results/`, so a stale number stops the build.
- `harness/`: a small standard-library copy of the backtest core (costs, delistings, reused tickers, the luck bar, one-run markers), with a demo on an invented market.
- The 2016 to 2022 company list's faults fixed and every rule that read it run again, with the first figures shown beside the new ones.
- Prices compared with a second source, more rules rebuilt by a separate program from a written method, a comparison against the usual risk factors (exploratory), and a related-work section.
- The one run on the held-back 2023 to 2026 years, and its result.
- Corrected: the first version said selling options couldn't be tested without paid quotes. The plain monthly versions can, and are.

## 1.0.0 - 2026-12-11

- First public version: the research code, the written plans for rounds 1–5 and the screen, one scorecard
  for all 17 rules, checksum-pinned data download, the reproduction test and the case study page.
