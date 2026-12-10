# Visual design

The page is editorial: warm paper, Georgia headings, system-font labels, thin marks. Everything is in
`tools/build_page.py` (CSS at the top of `TEMPLATE`); `site/index.html` is generated, never edited by hand.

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

1. `python tools/build_page.py`, then `python -m pytest -q`.
2. Open `site/index.html`: at "as assumed in each test", **Buy a weak close, sell the bounce** must read
   −0.008 (range −0.029 to +0.013); drag to 0 and it must read +0.022; "Use spreads measured today" gives
   +0.011.
3. Check a phone width (375 px): group headings wrap onto two lines, nothing is cut off.
4. Check dark mode (system setting): text and dots stay readable.
5. Retake `docs/screenshot.png` (headless Edge or Chrome, 1100 × 1300, light mode).
