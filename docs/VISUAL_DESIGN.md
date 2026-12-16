# Visual design

The site is editorial: warm paper, Georgia headings, system-font labels, thin marks. Three pages share one look:
Findings (`index.html`), Paper and Engineering. `site/` is generated, never edited by hand.

| To change | Edit |
|---|---|
| Words | `content/*.md`. Figures are written `{{path|format}}` and filled from `results/`; an unknown one stops the build |
| Colours and layout | `tools/webpages/style.css` |
| Charts and the rules table | `tools/webpages/charts.js` |
| What a page holds, and where old links go | `tools/webpages/pages.py` |

Word limits, kept by a test: Findings 1,000, Engineering 1,500, Paper 4,500.

## Palette roles

| Role | Light | Dark | Used for |
|---|---|---|---|
| `--paper` | `#fbfaf7` | `#1b1a17` | Background, the ring around dots |
| `--ink` | `#1d1d1f` | `#f2efe8` | Headings, rule names, the zero line |
| `--sub` | `#6b6b6b` | `#a29d92` | Descriptions, axis labels, notes |
| `--accent` | `#8a6d3b` | `#d1b27a` | Group labels, the timeline rule, links in summaries |
| `--range` | `#9a978f` | `#7d796f` | 95% range bars |
| `--gain` | `#1f6fb2` | `#5aa3e8` | Dot when the average is above zero |
| `--loss` | `#c2410c` | `#e8793a` | Dot when the average is below zero |

Blue and orange, not green and red: green and red failed the colour-blind separation check (ΔE 4.5 for
deuteranopia against a floor of 6); blue and orange pass in both modes (ΔE 22.5 light, 23.6 dark). Colour is
never the only signal: position against the zero line carries the result, and every value is in the
tooltip and the table.

## Verify after any visual change

1. `python tools/build_site.py`, then `python -m pytest -q`.
2. Findings: the dots must add up to 118, with 10 orange and 9 hollow. On the index chart, the five blue ranges sit just above zero, and the up and down arrow
   keys move through the rules once the chart has focus.
3. Paper: at "as assumed in each test", **Buy a weak close, sell the bounce** must read −0.008 (range −0.029 to +0.013); drag to 0 and it must read +0.022;
   "Use spreads measured 10 Dec 2026" gives +0.011. **Takeovers, waiting for the cash** must read −10.4 (−20.0 to −0.4), and **Trend rule on SPY** 20% against the
   market's 51%. **Cheap against earnings** must read +3.5 (+1.7 to +5.3), with the hollow dot at +1.7.
4. The rules table: searching "faber" must leave one rule, and each heading must sort.
5. A phone width (375 px): nothing is cut off, wide tables scroll inside their box, and the steps on the Engineering page stack.
6. Dark mode: text and dots stay readable.
7. Retake `docs/screenshot.png` (1100 × 1300, light mode).
