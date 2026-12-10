# How false edges die

![The case study page: every rule tested on one chart, each with its average result and 95% range. All fourteen scored rules sit at or below zero, or straddle it.](docs/screenshot.png)

**Live case study:** https://zakjrademacher.github.io/false-edges/

I built a bot to trade QQQ options, then tried to prove it worked before putting money in. This repository
is that research: **17 rules** tested over six rounds, each **written down before it ran**, scored once,
on market data from **2001 to 2024**. Of the 14 rules scored on simulated trades (**11,182 trades**), none
has a 95% range above zero, at the trading costs each test assumed or with the bid-ask spread set to zero.
The other 3 were stopped at a pricing check or failed a screen on real option prices.

The bot itself (order code, broker connection, review page) stays private. What's here is the part worth
showing: how each idea was tested, and how the one promising result shrank at every independent check.

[Open the case study](https://zakjrademacher.github.io/false-edges/) ·
[Scorecard](results/scorecard.json) · [The written plans](plans/) · [Decision memo](docs/DECISION_MEMO.md)

## What I found

| Kind of rule | Rules | Data | Best average (per $1 risked) | Any 95% range above zero? |
|---|---|---|---|---|
| The bot as built | 2 | QQQ 2016–2022, minute bars | −0.155 | No |
| Same-day ideas | 6 | QQQ 2016–2022, minute bars | −0.066 | No |
| Multi-day ideas | 4 | QQQ 2001–2015, daily | +0.019 | No |
| Option spreads | 2 | SPY 2009–2024, daily | −0.049 | No |

- **Same-day rules lose to time decay and the spread together.** With the spread removed, the best three
  average about +0.05 a dollar, still inside what luck produces.
- **Multi-day rules are a fair bet.** Priced with that day's volatility index (on 19 real 2024 trades the
  model averaged $2.3 a trade on the generous side), every average sits within a few cents of zero.
- **The one that looked promising** (buy after a weak close, sell the bounce) went from **+0.096** in its
  validation run to **+0.029** once the options were priced properly, and **−0.008** on fifteen years it had
  never seen. After a down day options are expensive; the buyer pays that fear premium and loses it on the
  rebound.
- **Commission-free isn't cost-free.** The bid-ask spread on live quotes was $3 a contract for next-day
  options and $20 for 30-day ones. Costs turned break-even into a loss; they didn't hide an edge.

**Before relying on this:** it is history, not a forecast. Option prices for 2001–2024 come from a model
(checked against real 2024 prices, not every year), the bid-ask costs are estimates checked against one
day's live quotes, and the same-day rules use a simple delta estimate of the option rather than real
quotes. Selling options, the one strategy with a long published record, needs paid historical quotes to
test honestly and was not scored.

## How the research was run

- **Written down before it ran.** From round 1 on, each round's plan (rules, years, cost model, pass bar)
  was committed before its results; the first backtest tested the bot's rules as built. One-time runs
  leave a marker that refuses a second run. 2025–2026 stays sealed for every rule from rounds 1–5. [The timeline is on the page.](https://zakjrademacher.github.io/false-edges/#h-method)
- **Models checked against real prices.** From round 3 on, each option-pricing model was compared with real
  2024 option prices before any rule was scored with it. Round 2's model was checked after its run, failed,
  and was replaced; round 4's failed and the round was stopped.
- **One method per kind of rule.** [`research/scorecard.py`](research/scorecard.py) re-derives every
  published result on its own round's years, with one pricing method per kind of rule and one 95% range.
- **Independent recomputation.** The multi-day and calendar figures were recomputed by a separate program,
  written only from a written description of the rules, and matched to three decimals.
- **Reproducible.** The data isn't redistributed, but every source is pinned by checksum, and a test reruns
  the scorecard and requires an exact match with [`results/scorecard.json`](results/scorecard.json).

## Reproduce

Python 3.12 or later. Yahoo and Cboe need no account; Alpaca's minute and option bars need a free
[Alpaca](https://alpaca.markets/) market-data key (set `ALPACA_KEY_ID` and `ALPACA_SECRET_KEY`).

```
python -m venv .venv
.venv/bin/python -m pip install -e .[test]       # Windows: .venv\Scripts\python
.venv/bin/python tools/download_data.py --all    # fetches to data/raw/, checks every checksum
.venv/bin/python -m pytest -q                    # reruns the scorecard; must match results/scorecard.json
.venv/bin/python research/scorecard.py           # optional: rewrites the results; git diff shows changes
.venv/bin/python tools/build_page.py             # rebuilds site/index.html
```

The reproduction test compares every number with a relative tolerance of 1e-9 (floating-point noise only).

Without an Alpaca key, `python tools/download_data.py` fetches and checks the daily data only; the
multi-day and calendar rounds (`research/research3.py`, `research/research5.py`) then run, but the
scorecard needs the minute bars too.

## Repository layout

```
plans/      the written plans, one per round, with results added beneath each after its run
research/   the research code: data loaders, each round's script, the scorecard
optbot/     the bot's rule definitions and market calendar (the only bot code the research needs)
results/    scorecard.json (every figure on the page) and measured_spreads.json
tools/      download_data.py (fetch + checksum check), build_page.py (the case study page)
site/       the page, built from results/ and the git history
tests/      hand-worked pricing checks, rule tests, the reproduction test
docs/       method, QA, sources, decision memo, visual design
```

## Methods and verification

- [Method](docs/METHOD.md): what a trade and "R" mean, each pricing model, costs, ranges, periods.
- [QA](docs/QA.md): what was checked, with dates, and what the checks don't establish.
- [Sources](docs/SOURCES.md): where the data comes from and its terms.
- [Decision memo](docs/DECISION_MEMO.md): what I decided and what would change it.
- [Visual design](docs/VISUAL_DESIGN.md): colours, where to edit, how to check the page after a change.

**About the history.** This repository's history was filtered out of the private bot's repository: only
the research files were kept, and private details (an account number, tool names) were removed from file
contents and commit messages. Commit dates and order are unchanged. Git dates are set by the author's
machine, so they show order and intent rather than proof.

## Licence

The code is under the [MIT licence](LICENSE). The market data belongs to its providers and is not included;
see [NOTICE.md](NOTICE.md). Nothing here is trading advice.
