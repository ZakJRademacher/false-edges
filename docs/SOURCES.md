# Sources

None of this data is included in the repository. `tools/download_data.py` fetches it into `data/raw/`
(git-ignored) and checks every file against `data/checksums.json`. Retrieved 2026-12-09 and 2026-12-10.

| Data | Source | Used for | Terms |
|---|---|---|---|
| QQQ and SPY daily prices and dividends, 1999–2024 | Yahoo Finance chart API (`query1.finance.yahoo.com/v8/finance/chart`) | Multi-day rules, calendars | Yahoo's terms; personal research use, not redistributed |
| VXN (Nasdaq-100 volatility index), 2001–2024 | Yahoo Finance (`^VXN`); Cboe's own file for a cross-check | Multi-day option prices | As above; Cboe below |
| 13-week T-bill rate | Yahoo Finance (`^IRX`) | Interest rate in option prices | As above |
| VIX, VIX3M, VIX6M | Cboe historical index data (`cdn.cboe.com/api/global/us_indices/daily_prices/<NAME>_History.csv`) | Calendar option prices | Cboe's terms for its published index history |
| QQQ, SPY, IWM, DIA one-minute bars, 2016–2024 | Alpaca Market Data API, free plan (`data.alpaca.markets/v2/stocks/bars`) | Same-day rules; daily rows for the weak-close rule | Alpaca's market-data terms; needs your own free key |
| SPY option one-minute bars, 2024 | Alpaca options bars (`data.alpaca.markets/v1beta1/options/bars`) | The put-spread screen | As above |
| Live option quotes, 2026-12-10 | A retail broker's app, read-only | `results/measured_spreads.json` (aggregates only) | Only medians and ranges are published |

**Canonical checksums.** Yahoo's responses include live fields (today's price, metadata) that change on
every download, so each file is fingerprinted after parsing: the daily rows (open, high, low, close to four
decimals) and dividends up to 2024-12-31. Cboe files are fingerprinted the same way; Alpaca files as sorted
JSON. A provider revising its history makes the check fail.

**What was adapted.** Prices are split-adjusted but not dividend-adjusted (option strikes are set on traded
prices). A missing volatility or rate value on a trading day takes the last known value, and the count is
reported. Flat filler bars (zero volume) are dropped from minute data.

## Stock rules

This data isn't in the repository and isn't fetched by `tools/download_data.py`; only the results are published, in
`results/stocks.json` and `results/rules.json`. Retrieved 2026-12-11 to 2026-12-13.

| Data | Source | Used for | Terms |
|---|---|---|---|
| Company figures, filing dates, filings and insider trades | SEC EDGAR (`data.sec.gov`, `www.sec.gov`) | Every rule that picks companies | Public domain |
| Daily share prices, 2016–2022 | Alpaca Market Data API, free plan | As above | Alpaca's market-data terms |
| Fund prices from 1993 | Yahoo Finance | Trend rules, sectors, 60/30/10, second tests of the textbook rules | Yahoo's terms; not redistributed |
| Options-strategy indexes (PUT, CNDR, PPUT, BXM) | Cboe historical index data | Selling options, put cover, covered calls | Cboe's terms for its published index history |
| S&P 500 price, earnings and consumer prices from 1871 | Robert Shiller's online data (`www.econ.yale.edu/~shiller/data.htm`) | Whether the market is cheap | Free online; cite the source |
| Option quotes with bid and ask, 2019–2022 | DoltHub, `post-no-preference/options` (a free public table; where its maker got the quotes isn't stated) | The public option claims and the rules for options on single companies | CC BY-SA 4.0; only results are published, not the quotes |
| Factor, company-group, industry and country returns from 1926 | Kenneth R. French Data Library | Factor mixes, the textbook rules, the trend rule in other countries and earlier years | Free for research; cite the library |
