# Stock research, round 11: tender offers and liquidations (written down before running)

*Copied from the private research repository when the results were published. The scripts and result files it names stay there; the published figures are in `results/stocks.json`.*

Read-only research. Nothing here places orders or recommends a stock.

## Why

Zak queued both on 2026-12-11 as special situations. In a tender offer someone offers to buy shares at a stated price
by a stated date. There are two kinds, and a liquidation is a third way to be paid a roughly known amount:

- **Takeover tenders:** a buyer offers cash for every share. It is round 10's trade on a faster clock: weeks, not months.
- **Buyback tenders:** a company offers to buy some of its own shares, often inside a price range. Everyone else may
  have only part of their shares accepted, but many offers take **odd lots** (holders of fewer than 100 shares) in full.
  It is one of the few trades that favours a small account.
- **Liquidations:** a company sells up and pays shareholders out.

## Finding them

SEC's quarterly form indexes, 2016 Q1 to 2022 Q4, for companies on the rebuilt list (`universe2.json`). Texts are the
first 400,000 characters of each filing, as in round 10. Filing texts and counts were looked at before writing this;
no share price or return was.

- **Takeover tenders:** Schedule TO-T, the first one per target within 365 days. The target is the filing's "subject
  company". The price is the first "$X per share, net" (to the seller or holder, or in cash). Offers that also pay
  shares or a contingent right in that sentence are left out.
- **Buyback tenders:** Schedule TO-I for common shares paid in cash, saying odd lots are accepted first, with either a
  range ("not less than $X nor greater than $Y", in either order) or one price per share. Offers for options, warrants,
  notes or preferred shares, and funds' regular offers at net asset value, are left out.
- **The final buyback price** is read from the first later amendment (SC TO-I/A, within 120 days) that says shares were
  accepted or bought at a price inside the range.

**Audit, written from memory** (ticker, price, year; the year may be one out):

- *Takeovers (39):* MDVN 81.50, ANAC 99.25, CPXX 30.25, RLYP 32.00, LDRH 37.00, SGNT 21.75, DRII 30.25, OUTR 52.00, EVDY
  10.50 (2016); CYNO 66.00, ARIA 24.00, KITE 180.00, KATE 18.50, NUTR 41.80, JIVE 5.25 (2017); RXDX 27.00, BIVV 105.00,
  AVXS 218.00, JUNO 87.00, FMI 137.00, TSRO 75.00 (2018); LOXO 235.00, ONCE 114.50, ARRY 48.00, CARB 23.00, BKS 6.50, MDCO
  85.00, CIR 45.00 (2019); DERM 18.75, PRNB 100.00, MNTA 52.50, AIMT 34.50 (2020); FPRX 38.00, VIE 53.00, TBIO 38.00,
  DRNA 38.25 (2021); TPTX 76.00, SAVE 30.00, CMPI 10.50 (2022). CIR and SAVE failed. Needed: **30 of 39, and at least 1 of
  the 2 that failed**.
- *Buybacks (10, by the top of the range):* HLF 68.00 2017, HLF 108.00 2018, HLF 50.00 2020, QCOM 67.50 2018, AMGN 200.00
  2018, ABBV 114.00 2018, HTH 21.00 2020, HTH 32.00 2022, HRB 18.00 2020, AMCX 26.50 2020. Needed: **7 of 10**.

If either audit fails, nothing is scored.

## Rule S: takeover tenders

- **Buy** at the first open after the filing, when the last close before it is **0.5% to 20%** below the offer price.
  Round 10 used 1%; these usually close in about a month, so a smaller gap is still worth having.
- **Who:** raw close above $5, 60-day median dollar volume above $1 million (round 10's filter).
- **Sell:** when the listing ends, at the last close (the offer paid out, so no 30% loss). Otherwise after 126 trading
  days.
- **Size:** 20 slots of 5%, the most traded first, the rest in T-bills. Usual costs by volume.

## Rule T: buyback tenders, odd lots

- **Buy** at the first open after the filing, when the last close before it is **1% to 20%** below the middle of the
  range (or the single price). Same filter as S.
- **Paid** the final price on the day the amendment giving it is filed, with no selling cost. If no final price is found
  (the offer was dropped or misread), sell at the open after 60 trading days.
- **Size:** 20 slots of 5%, as S. **This is a made-up size:** the odd-lot promise covers at most 99 shares, so percentages
  only hold for a small account. The dollars earned per year on 99 shares of each offer are reported beside them.

## Liquidations: described, not judged

Proxies asking holders to approve winding up their own company came to 13 on the list: Luby's, Sigma Designs, Novelion,
PDL BioPharma, Condor Hospitality, Altaba, ACRE Realty, NII Holdings, Actua, Zovio, Roka (Sorrento Tech), Spirit MTA and
IDSA. (Sohu, Mylan and CB&I were reorganisations; the rest only mention the words.) **Thirteen cannot support a
verdict.** For each with prices, whatever its size, the return with distributions from the first open after the proxy to
the last close, or 252 trading days, is listed beside SPY's over the same days.

## Bars (S and T, each separately)

1. **Does it beat SPY?** Fifteenth and sixteenth rules tried, written together: p at most 0.025 / 16 = 0.0016, the 95%
   range above zero, and a worst drop within 5 points of SPY's. Monthly, as before.
2. **Does it complement SPY?** Round 6's test.

A rule with fewer than 20 purchases is "too few to judge" whatever its figures.

## Exploratory (never used for the verdicts)

- **S:** small targets only (up to $10 million a day) and larger only; gap of 0.5% to 2% only and above 2% only; costs
  doubled; delisting at -30%.
- **T:** single-price and range offers apart; sold at the open after 20 trading days instead of tendered; costs doubled.
- **All special situations together:** S, T and round 10's rule N sharing the same 20 slots.

## What we expect

S should look like round 10: a little above T-bills, small falls, failing to beat SPY, with one or two failures eating
much of the gains. T should earn a few percent per offer, on few offers a year and few dollars. Neither should clear
the strict bar.

---

Results go below this line after the run.

## Results (run once, 2026-12-12, on the rebuilt company list)

Full output: `docs/stock-round11.json`. Both audits passed: 35 of 39 known takeovers (CIR and SAVE, the two that failed,
among them) and 8 of 10 known buybacks. 221 takeover offers and 117 odd-lot buybacks were found.

| | S: takeover tenders | T: odd-lot buybacks |
|---|---|---|
| Met the conditions, all bought | 40 | 12 |
| Months | 2016-08 to 2022-12 | 2016-10 to 2022-12 |
| Excess over SPY a year | -10.7% (-21.3% to +0.6%), p 0.97 | -10.8% (-21.4% to +0.4%), p 0.97 |
| **Does it beat SPY?** | **inconclusive** | **too few to judge** |
| Per year (SPY) | 1.2% (11.1%) | 1.7% (11.6%) |
| Worst drop (SPY) | 2.2% (23.9%) | 0.4% (23.9%) |
| Sharpe (SPY) | 0.10 (0.65) | 0.93 (0.67) |
| **Does it complement SPY?** | **unclear** | **too few to judge** |

**S is cash with extra steps.** "Inconclusive" is the plan's wording (the range just touches zero); the rule trailed SPY
by almost 11 points a year and earned about what T-bills did. Of the 221 offers, 119 already traded at or within 0.5% of
the price on filing day, so little was left to earn. The 40 bought made 0.6% each on average, and without Southwest
Gas (+31%, where the bid was raised) **-0.2%**. None lost more than 20%. Small targets did no better.

**T looks good on paper, but the true figure is about half.** As scored, 10 of 12 offers won, 5.4% each on average, worth
$331 a year on 99 shares of every offer. The independent check read the filings and found three faults, confirmed
here:

- **Blue Bird (2018) removed its odd-lot promise during the offer** and accepted 8% of the shares. The scored +$223 was
  really a loss of about $466 (8 shares paid $28, 91 sold at the open on 2018-10-19).
- **AbbVie's** first announced price, $105, was corrected to $103 the same day.
- **Greenhill** raised its offer to $17.25, which the reader missed; the scored +$332 (sold after 60 days) becomes +$50.

Corrected by hand: 9 of 12 won, 1.6% each on average, about $1,140 in seven years, or **$160 a year** before costs. It
took up to $15,400 for one offer. In the other 11, holders who bought after the announcement would have been accepted
in full.

**Misread takeovers, found the same way:** HP (Xerox's offer also paid in shares) and Coty (an offer for part of the
company) should have been left out. Without them the average deal made 1.2%, or 0.4% without Southwest Gas as well. No
verdict changes. Cost-doubled, gap, size and combined versions all land within about a point of T-bills; S, T and round
10's mergers together made 1.7% a year.

**Liquidations (described, not judged).** Nine of 13 had prices after the proxy; SPY over the same days in brackets:
Luby's +76% (+34%), Spirit MTA +33% (+8%), Sigma Designs +23% (+5%), Condor +14% (+9%), NII +10% (+12%), IDSA -1% (+9%), PDL
-29% (+31%), Roka -38% (+11%), Zovio -50% (-3%). Four beat SPY and five didn't. PDL's figure is too low, because the
price data leaves out its payouts of Evofem and LENSAR shares. None includes money paid after the last trade.

**Independent check (a separate program, its own implementation):** the same 40 and 12 purchases; S 1.22% a year, worst drop 2.18%,
excess -10.74% (-21.0% to +0.1%), mean deal 0.61%; T 1.69%, 0.36%, -10.75%, $2,312 in all. Its Sharpes are 0.05 lower
because it takes cash from the daily T-bill series and this script from the month-end one. Of 12 takeover prices
sampled, 11 matched; CDK's was an earlier indication ($56, signed at $54.87). In the JSON, "n" under "exploratory" is
months, not trades.
