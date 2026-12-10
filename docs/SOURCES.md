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
