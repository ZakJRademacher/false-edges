# How false edges die

![The first page: 118 trading rules as dots. None cleared the bar, 10 were reliably worse and 99 can't be told from luck.](docs/screenshot.png)

**Live site:** https://zakjrademacher.github.io/false-edges/

I built a bot to trade options, then tried to prove it worked before putting money in. It didn't, so I kept looking: picking companies,
textbook signals, timing the market, and 35 edges that people say in public they've found.

**118 rules. None cleared the bar I'd set for beating an index fund.** 10 were reliably worse, 99 can't be told from luck and 9 couldn't be judged.
One old rule, holding shares only above their 10-month average, made the worst falls smaller, at some cost in growth.

| Page | What it's for |
|---|---|
| [Findings](https://zakjrademacher.github.io/false-edges/) | The answer in five minutes |
| [Paper](https://zakjrademacher.github.io/false-edges/paper.html) | The method, every result, the limits, and a searchable table of all 118 rules |
| [Engineering](https://zakjrademacher.github.io/false-edges/engineering.html) | How the tests avoid fooling their author, and the faults they caught |

## Try the harness

It needs Python 3.12 and nothing else. The demo builds an invented market, so the right answers are known, and takes about a minute.

```
git clone https://github.com/ZakJRademacher/false-edges
cd false-edges
python examples/demo.py
```

## Rebuild the results

The bot's 17 options rules can be rebuilt from free data. Alpaca's part needs a free key in `ALPACA_KEY_ID` and `ALPACA_SECRET_KEY`.

```
python -m venv .venv
.venv/bin/python -m pip install -e .[test]       # Windows: .venv\Scripts\python
.venv/bin/python tools/download_data.py --all    # checks every file's fingerprint
.venv/bin/python -m pytest -q                    # reruns the scorecard and requires a match
.venv/bin/python tools/build_site.py             # rebuilds the three pages
```

**The share rules and the options on single companies can't be rerun from here.** That code and company data are private. Their [plans](plans/stocks/) and [results](results/rules.json) are public, and a second
program's figures are in the [QA log](docs/QA.md).

## What's where

| Folder | Holds |
|---|---|
| `harness/` | The tested core: clean prices, dated company lists, an account with costs, the luck test, runs that count once |
| `examples/` | The demo |
| `plans/` | Every round's plan, written before its results |
| `results/` | Every figure on the site. `rules.json` has one row for each rule |
| `content/`, `tools/` | The pages' words, and the builder that fills in their numbers |
| `research/`, `optbot/` | The options rounds |
| `docs/` | [Checks](docs/QA.md), [sources](docs/SOURCES.md), [design notes](docs/VISUAL_DESIGN.md) |

## Before relying on this

It's history, not a forecast. No real order was placed. The tests are strict and most histories are short, so a modest real edge could have been missed. The company data has
[known faults](https://zakjrademacher.github.io/false-edges/engineering.html#h-wrong), and the prices of companies that ended couldn't be checked against a second source. Nothing here is trading advice.

The options history was filtered out of the private bot's repository, with private details removed. Commit times come from my own machine, so they show order, not proof.

Code: [MIT](LICENSE). The market data belongs to its providers and isn't included; see [NOTICE.md](NOTICE.md).
