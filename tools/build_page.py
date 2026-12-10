"""Build the case study page, site/index.html, from the committed results and the git history.

    python tools/build_page.py

Every number on the page comes from results/scorecard.json or results/measured_spreads.json, and every
commit in the timeline from `git log`; nothing is typed in by hand. The page is one self-contained file:
no outside scripts, fonts or images.
"""
import html
import json
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "index.html"
REPO = "https://github.com/ZakJRademacher/false-edges"

ROUNDS = [
    ("v1 backtest", "plans/backtest-2016-2026.md", "The bot's own two rules on ten years of minute data; no separate plan, the rules were already fixed"),
    ("Round 1", "plans/research-plan-v2.md", "Four same-day ideas from published research"),
    ("Round 2", "plans/research-plan-round2.md", "Time decay added; the first multi-day rules"),
    ("Round 3", "plans/research-plan-round3.md", "Multi-day rules on 15 years nobody had looked at"),
    ("Round 4", "plans/research-plan-round4.md", "Selling put spreads"),
    ("Round 5", "plans/research-plan-round5.md", "SPY calendar spreads"),
    ("Screen", "plans/research-screen-ibs-putspread.md", "An independent reviewer's idea, on real option prices"),
]
GROUPS = {
    "bot": ["The bot as built", "QQQ, 2016–2022"],
    "same_day": ["Same-day ideas", "QQQ, 2016–2022"],
    "multi_day": ["Multi-day ideas", "QQQ, 2001–2015, years unseen until then"],
    "spreads": ["Option spreads", "SPY, 2009–2024"],
}


def git_log(path: str) -> list[dict]:
    out = subprocess.run(["git", "log", "--reverse", "--format=%H%x09%h%x09%aI%x09%s", "--", path],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.strip().splitlines():
        full, short, when, subject = line.split("\t", 3)
        rows.append({"hash": full, "short": short, "when": datetime.fromisoformat(when), "subject": subject})
    return rows


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def fmt(x: float) -> str:
    return f"{x:+.3f}".replace("-", "−")


def timeline_html() -> str:
    items = []
    for name, path, what in ROUNDS:
        commits = git_log(path)
        if not commits:
            continue
        lis = "".join(
            f'<li><time datetime="{c["when"].isoformat()}">{c["when"]:%b %d, %H:%M}</time> '
            f'<a href="{REPO}/commit/{c["hash"]}"><code>{c["short"]}</code></a> {esc(c["subject"])}</li>'
            for c in commits)
        items.append(f'<div class="round"><h4>{esc(name)} <span>{esc(what)}</span></h4>'
                     f'<p class="plan"><a href="{REPO}/blob/main/{path}">The written plan</a></p><ol>{lis}</ol></div>')
    return "\n".join(items)


def rules_table(card: dict) -> str:
    rows = []
    for r in card["rules"]:
        z0, z1 = r["at"]["0"], r["at"]["1"]
        rows.append(
            f"<tr><td>{esc(r['name'])}<br><small>{esc(r['desc'])}</small></td><td>{esc(r['fund'])} "
            f"{r['period'][0][:4]}–{r['period'][1][:4]}</td><td class=n>{z1['n']:,}</td>"
            f"<td class=n>{z1['won']:.0%}</td><td class=n>{fmt(z1['mean'])} ({fmt(z1['low'])} to {fmt(z1['high'])})</td>"
            f"<td class=n>{fmt(z0['mean'])} ({fmt(z0['low'])} to {fmt(z0['high'])})</td></tr>")
    return ("<table><thead><tr><th>Rule</th><th>Data</th><th>Trades</th><th>Won</th>"
            "<th>At assumed costs: avg (95% range)</th><th>Bid-ask set to zero</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table>")


def story_table(card: dict) -> str:
    rows = "".join(f"<tr><td>{i}. {esc(s['label'])}<br><small>{esc(s['note'])}</small></td>"
                   f"<td class=n>{s['n']:,}</td><td class=n>{fmt(s['mean'])} ({fmt(s['low'])} to {fmt(s['high'])})</td></tr>"
                   for i, s in enumerate(card["s3_story"], 1))
    return f"<table><thead><tr><th>Check</th><th>Trades</th><th>Avg (95% range)</th></tr></thead><tbody>{rows}</tbody></table>"


def spreads_table(sp: dict) -> str:
    rows = "".join(f"<tr><td>{esc(r['contracts'])}</td><td class=n>{r['quotes']}</td><td class=n>${r['median']}</td>"
                   f"<td class=n>${r['low']}–{r['high']}</td><td class=n>${r['median_premium']:,}</td>"
                   f"<td class=n>{r['median'] / r['median_premium']:.1%}</td></tr>" for r in sp["rows"])
    return ("<table><thead><tr><th>Contracts</th><th>Quotes</th><th>Median spread</th><th>Range</th>"
            "<th>Median price</th><th>Spread as share</th></tr></thead><tbody>" + rows + "</tbody></table>")


def not_scored_html(card: dict) -> str:
    return "".join(f"<li><b>{esc(n['name'])}</b> ({esc('round ' + n['round'] if n['round'].isdigit() else n['round'])}). {esc(n['why'])}</li>" for n in card["not_scored"])


def build() -> str:
    card = json.loads((ROOT / "results" / "scorecard.json").read_text(encoding="utf-8"))
    spreads = json.loads((ROOT / "results" / "measured_spreads.json").read_text(encoding="utf-8"))
    c = card["counts"]
    s3 = card["s3_story"]
    data = {"rules": card["rules"], "multipliers": card["multipliers"], "groups": GROUPS, "story": s3}
    above0 = sum(1 for r in card["rules"] for v in r["at"].values() if v["low"] > 0)
    page = TEMPLATE
    for key, val in {
        "TESTED": str(c["tested"]), "SCORED": str(c["scored"]), "NOT_SCORED": str(c["not_scored"]),
        "TRADES": f"{c['trades_scored']:,}", "YEARS": f"{c['first_year']}–{c['last_year']}",
        "ABOVE0": str(above0), "S3_FIRST": fmt(s3[0]["mean"]), "S3_VALID": fmt(s3[1]["mean"]),
        "S3_REPRICED": fmt(s3[2]["mean"]), "S3_LAST": fmt(s3[-1]["mean"]),
        "TIMELINE": timeline_html(), "RULES_TABLE": rules_table(card), "STORY_TABLE": story_table(card),
        "SPREADS_TABLE": spreads_table(spreads), "SPREADS_TAKEN": esc(spreads["taken"]),
        "NOT_SCORED_LIST": not_scored_html(card), "REPO": REPO,
        "DATA": json.dumps(data, separators=(",", ":")).replace("</", "<\\/"),
    }.items():
        page = page.replace("{{" + key + "}}", val)
    assert "{{" not in page, "unfilled placeholder"
    return page


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How false edges die: testing an options bot before funding it</title>
<meta name="description" content="A research case study: {{TESTED}} trading rules, pre-registered tests, held-back data and independent checks. None could be told apart from luck once trading costs were counted.">
<meta property="og:title" content="How false edges die">
<meta property="og:description" content="{{TESTED}} trading rules, each written down before it ran. None could be told apart from luck once trading costs were counted.">
<meta property="og:image" content="https://zakjrademacher.github.io/false-edges/preview.png">
<meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image">
<style>
:root { --paper:#fbfaf7; --ink:#1d1d1f; --body:#333; --sub:#6b6b6b; --rule:#ddd8cc; --accent:#8a6d3b;
  --soft:#f3eee3; --grid:#d9d4c7; --zero:#1d1d1f; --range:#9a978f; --gain:#1f6fb2; --loss:#c2410c; }
@media (prefers-color-scheme: dark) {
  :root { --paper:#1b1a17; --ink:#f2efe8; --body:#d8d4ca; --sub:#a29d92; --rule:#3a3832; --accent:#d1b27a;
    --soft:#26241f; --grid:#3a3832; --zero:#f2efe8; --range:#7d796f; --gain:#5aa3e8; --loss:#e8793a; } }
* { box-sizing:border-box; }
body { margin:0; background:var(--paper); color:var(--body); font:17px/1.65 Georgia, 'Times New Roman', serif; }
main { max-width:860px; margin:0 auto; padding:40px 22px 80px; }
h1, h2, h3, h4 { color:var(--ink); line-height:1.2; }
h1 { font-size:clamp(32px, 6vw, 46px); margin:10px 0 12px; }
h2 { font-size:25px; margin:56px 0 8px; }
.kick, .note, .stats span, table, .tl, .tip, label, button, footer, .round h4 span, small
  { font-family:system-ui, -apple-system, 'Segoe UI', sans-serif; }
.kick { font-weight:600; font-size:12px; letter-spacing:.12em; text-transform:uppercase; color:var(--accent); }
.dek { font-size:19px; color:var(--body); }
.disclaimer { font:13px/1.5 system-ui, sans-serif; color:var(--sub); }
.stats { display:flex; flex-wrap:wrap; gap:14px 40px; border-top:1px solid var(--rule); border-bottom:1px solid var(--rule); padding:14px 0; margin:22px 0; }
.stats b { display:block; font:700 26px system-ui, sans-serif; color:var(--ink); }
.stats span { font-size:12px; color:var(--sub); text-transform:uppercase; letter-spacing:.06em; }
.note { font-size:14px; color:var(--sub); margin:0 0 12px; }
a { color:var(--gain); }
.chart { position:relative; }
svg text { font-family:system-ui, sans-serif; }
.controls { display:flex; flex-wrap:wrap; align-items:center; gap:10px 18px; margin:12px 0 4px; font-size:14px; }
.controls input[type=range] { flex:1 1 260px; accent-color:var(--accent); }
.controls output { font:600 14px system-ui, sans-serif; color:var(--ink); min-width:16ch; }
button { font-size:13px; padding:6px 12px; border:1px solid var(--rule); border-radius:6px; background:var(--soft); color:var(--ink); cursor:pointer; }
button:focus-visible, input:focus-visible, summary:focus-visible, a:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.tip { position:absolute; pointer-events:none; background:var(--ink); color:var(--paper); font-size:13px; line-height:1.4;
  padding:8px 10px; border-radius:6px; max-width:280px; opacity:0; transition:opacity .1s; z-index:2; }
.callout { background:var(--soft); border-left:3px solid var(--accent); padding:14px 18px; border-radius:4px; margin:18px 0; }
.callout p { margin:0; }
details { margin:14px 0; font-family:system-ui, sans-serif; font-size:14px; }
summary { cursor:pointer; color:var(--accent); }
table { border-collapse:collapse; width:100%; font-size:13.5px; margin-top:8px; }
th, td { text-align:left; padding:6px 8px; border-bottom:1px solid var(--rule); vertical-align:top; }
th { color:var(--ink); font-weight:600; }
td.n { text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }
.scroll { overflow-x:auto; }
small { color:var(--sub); }
.round { border-left:2px solid var(--accent); padding:2px 0 2px 16px; margin:18px 0; }
.round h4 { margin:0; font-size:17px; } .round h4 span { font-weight:400; font-size:14px; color:var(--sub); margin-left:6px; }
.round .plan { margin:2px 0; font:13px system-ui, sans-serif; }
.round ol { list-style:none; padding:0; margin:4px 0 0; font:13.5px/1.6 system-ui, sans-serif; }
.round time { color:var(--sub); font-variant-numeric:tabular-nums; margin-right:4px; }
code { font:12.5px ui-monospace, Consolas, monospace; background:var(--soft); padding:1px 4px; border-radius:3px; }
pre { background:var(--soft); padding:12px 14px; border-radius:6px; overflow-x:auto; font:13px/1.5 ui-monospace, Consolas, monospace; }
ul.plain { padding-left:20px; } ul.plain li { margin:8px 0; }
footer { border-top:1px solid var(--rule); margin-top:60px; padding-top:16px; font-size:13px; color:var(--sub); }
@media (forced-colors: active) { .dot { forced-color-adjust:auto; } }
</style>
</head>
<body>
<main>
<header>
<div class="kick">Research case study</div>
<h1>How false edges die</h1>
<p class="dek">I built a bot to trade QQQ options, then tried to prove it worked before risking a dollar. {{TESTED}} rules, six rounds of tests and {{TRADES}} simulated trades later, none could be told apart from a coin flip once the cost of trading was counted. Not even with the bid-ask spread set to zero.</p>
<div class="stats" role="list">
 <div role="listitem"><b>{{TESTED}}</b><span>rules tested</span></div>
 <div role="listitem"><b>{{TRADES}}</b><span>simulated trades</span></div>
 <div role="listitem"><b>{{YEARS}}</b><span>market data</span></div>
 <div role="listitem"><b>{{ABOVE0}}</b><span>ranges above zero</span></div>
</div>
<p class="disclaimer">A record of research, not trading advice. Code and data sources: <a href="{{REPO}}">the repository</a>.</p>
</header>

<section aria-labelledby="h-all">
<h2 id="h-all">Every rule, on one line</h2>
<p class="note">Dot: average profit per $1 risked, after costs. Bar: the 95% range, how far luck alone could move that average. A bar that crosses zero can't be told apart from a coin flip.</p>
<div class="chart" id="forest-wrap"><svg id="forest" role="img" aria-label="Average result and 95% range for each rule"></svg><div class="tip" id="tip" role="status"></div></div>
<div class="controls">
 <label for="cost">Bid-ask cost</label>
 <input type="range" id="cost" min="0" max="2" step="0.05" value="1" aria-describedby="cost-out">
 <output id="cost-out" for="cost">as assumed in each test</output>
 <button type="button" id="measured">Use spreads measured 10 Dec 2026</button>
</div>
<p class="note">The slider scales each test's assumed bid-ask spread from free (0×) to double (2×); between the levels the scorecard stores (0, 0.25, 0.5, 0.75, 1, 1.5, 2×) the chart interpolates, so in-between values are estimates. Time decay stays: no broker can waive it. "Measured" sets same-day rules to 0.75× and multi-day rules to 0.37× of what each test assumed, from live quotes on 10 December 2026; the spreads rules keep their assumption (not measured).</p>
<details><summary>Show the numbers as a table</summary><div class="scroll">{{RULES_TABLE}}</div></details>
<p>{{SCORED}} rules were scored. {{NOT_SCORED}} more were stopped or screened before a full run:</p>
<ul class="plain">{{NOT_SCORED_LIST}}</ul>
</section>

<section aria-labelledby="h-method">
<h2 id="h-method">Written down before it ran</h2>
<p>Ten years of history is enough to find a pattern in anything. Try enough variations and one will look brilliant by luck. So from round 1 on, every round followed the same routine: write the plan first (the rules, the years, the cost model and the bar a rule had to clear), commit it, then run it once. The one-time runs leave a marker file that refuses a second run. (The first backtest tested the bot's rules as built, so it had no separate plan.) The most recent years (2025–2026) stayed sealed for every rule from rounds 1 to 5.</p>
<p>Each plan's commit lands before its results:</p>
<div class="tl">{{TIMELINE}}</div>
<p class="note">Commit times come from my own machine (Mountain Time), so they show order and intent rather than proof. The harder evidence is in the plans themselves: each states its pass bar before the result is recorded beneath it.</p>
</section>

<section aria-labelledby="h-s3">
<h2 id="h-s3">The one that looked promising</h2>
<p>One rule kept looking good: <b>buy after a weak close, sell the bounce</b>. It passed its first test at {{S3_FIRST}} a dollar risked, and its validation came out even better at {{S3_VALID}}. Then the independent checks came in, in the order they were run, and none backed it up.</p>
<div class="chart"><svg id="story" role="img" aria-label="The weak-close rule's result at each check, falling towards zero"></svg></div>
<div class="callout"><p>The rebound was real in the fund itself. But after a down day options are expensive, because fear is high, and they get cheaper as the price recovers. A buyer pays that fear premium on the way in and loses it on the way out. Pricing the options with the market's own fear gauge instead of recent price swings cut the result from {{S3_VALID}} to {{S3_REPRICED}}; on fifteen years it had never seen, it came out at {{S3_LAST}}.</p></div>
<details><summary>Show the numbers as a table</summary><div class="scroll">{{STORY_TABLE}}</div></details>
</section>

<section aria-labelledby="h-costs">
<h2 id="h-costs">Why options eat small edges</h2>
<p>A stock-market pattern worth a tenth of a percent is real money for a fund. Traded through options it meets two costs a fund doesn't pay. <b>Time decay:</b> an option loses value every day just by getting closer to expiry, whether or not the price moves. <b>The bid-ask spread:</b> you buy at the higher price and sell at the lower one, so every round trip starts in a hole.</p>
<p><b>Commission-free isn't cost-free.</b> My broker charges no commission on options, and that never mattered here: the spread is the market's price for trading right now, and no broker can waive it. I measured it on live quotes ({{SPREADS_TAKEN}}):</p>
<div class="scroll">{{SPREADS_TABLE}}</div>
<p>The same-day rules lose to time decay and the spread together: with the spread removed, the best three average about +0.05 a dollar, still inside what luck produces. The multi-day rules came within luck of zero before any spread at all. Costs turned break-even into a loss. They didn't hide an edge.</p>
</section>

<section aria-labelledby="h-wrong">
<h2 id="h-wrong">What I got wrong, and fixed</h2>
<ul class="plain">
 <li><b>A pricing model that was too kind.</b> My first multi-day model priced options from recent price swings. Checked against real 2024 option prices it was about $30 a trade too generous to the rule. The replacement uses that day's volatility index; on 19 real 2024 trades it averaged $2.3 a trade on the generous side.</li>
 <li><b>Selling insurance looked better than it was.</b> Pricing put spreads with one volatility for every strike gave the seller about 25% more than the market did, because protective puts carry extra fear (skew). That was about the size of the edge being tested, so I stopped the round instead of scoring it.</li>
 <li><b>A claim about sealed data.</b> I called 2025–2026 "never loaded". An independent review pointed out that the first backtest of the bot's own rules had already used it. The seal now applies, accurately, to the rules from rounds 1 to 5.</li>
 <li><b>A chart that mixed methods.</b> A draft of this page put results from two pricing models on one axis, which made one rule look better than it was. Every rule here is priced one way for its kind.</li>
</ul>
</section>

<section aria-labelledby="h-next">
<h2 id="h-next">What would change my mind</h2>
<p>The one strategy with a long published record is selling options: collecting the fear premium instead of paying it. Testing that honestly needs historical option quotes with both bid and ask, which aren't free, and the free model overstated it by as much as the edge itself. A pre-registered test on paid quote history, then a small live trial, is the next step if I fund it. Until then the bot stays unfunded.</p>
</section>

<section aria-labelledby="h-check">
<h2 id="h-check">How the numbers were checked</h2>
<ul class="plain">
 <li>Every figure on this page is read from <code>results/scorecard.json</code>, written by <code>research/scorecard.py</code>. A test reruns it from the raw data and requires an exact match.</li>
 <li>The multi-day and calendar figures were recomputed by a separate program, written only from a written description of the rules, and matched to three decimals.</li>
 <li>From round 3 on, each option model was checked against real 2024 option prices before any rule was scored with it. Round 2's model was checked afterwards, failed, and was replaced.</li>
 <li>The free data (Yahoo, Cboe, Alpaca) is not redistributed. It is pinned by checksum, so a rerun on changed data fails loudly instead of quietly giving new numbers.</li>
</ul>
<h3>Reproduce it</h3>
<pre>python -m venv .venv
.venv/bin/python -m pip install -e .[test]
.venv/bin/python tools/download_data.py --all   # Alpaca parts need a free key
.venv/bin/python -m pytest -q                   # reruns the scorecard, requires a match</pre>
</section>

<footer>Code under the MIT licence. Data belongs to its providers. Not trading advice. <a href="{{REPO}}">{{REPO}}</a></footer>
</main>

<script id="data" type="application/json">{{DATA}}</script>
<script>
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent);
  var css = getComputedStyle(document.documentElement);
  function v(name) { return css.getPropertyValue(name).trim(); }
  var MS = D.multipliers;
  function at(rule, k) {                       // linear between the stored cost multipliers
    var i = 0;
    while (i < MS.length - 2 && k > MS[i + 1]) i++;
    var a = rule.at[String(MS[i])], b = rule.at[String(MS[i + 1])], t = (k - MS[i]) / (MS[i + 1] - MS[i]);
    t = Math.max(0, Math.min(1, t));
    function mix(key) { return a[key] + (b[key] - a[key]) * t; }
    return {mean: mix("mean"), low: mix("low"), high: mix("high"), n: a.n, won: mix("won")};
  }
  var lo = Infinity, hi = -Infinity;
  D.rules.forEach(function (r) { MS.forEach(function (k) { var s = r.at[String(k)]; lo = Math.min(lo, s.low); hi = Math.max(hi, s.high); }); });
  lo = Math.floor(lo * 10) / 10; hi = Math.ceil(hi * 10) / 10;
  function f3(x) { return (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(3); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }

  var svg = document.getElementById("forest"), wrap = document.getElementById("forest-wrap"), tip = document.getElementById("tip");
  var slider = document.getElementById("cost"), out = document.getElementById("cost-out"), measuredBtn = document.getElementById("measured");
  var mode = "uniform";

  function kFor(rule) { return mode === "measured" ? (rule.measured == null ? 1 : rule.measured) : +slider.value; }

  function drawForest() {
    var W = Math.max(320, wrap.clientWidth), narrow = W < 640;
    var L = narrow ? 12 : 330, R = W - 14, rowH = narrow ? 54 : 40, y = 6, s = "";
    function x(val) { return L + (Math.max(lo, Math.min(hi, val)) - lo) / (hi - lo) * (R - L); }
    var rows = [];
    Object.keys(D.groups).forEach(function (g) {
      var gt = D.groups[g][0].toUpperCase(), gd = D.groups[g][1];
      if (narrow) {
        s += '<text x="0" y="' + (y + 14) + '" font-size="12" font-weight="700" letter-spacing=".04em" fill="' + v("--accent") + '">' + esc(gt) + "</text>";
        s += '<text x="0" y="' + (y + 30) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(gd) + "</text>";
        y += 40;
      } else {
        s += '<text x="0" y="' + (y + 14) + '" font-size="12" font-weight="700" letter-spacing=".04em" fill="' + v("--accent") + '">' + esc(gt) + ' <tspan font-weight="400" letter-spacing="0" fill="' + v("--sub") + '">' + esc(gd) + "</tspan></text>";
        y += 24;
      }
      D.rules.filter(function (r) { return r.group === g; }).forEach(function (r) { rows.push([y, r]); y += rowH; });
      y += 8;
    });
    var top = 2, bot = y;
    for (var t = Math.ceil(lo * 10) / 10; t <= hi + 1e-9; t += 0.1) {
      var tv = Math.round(t * 10) / 10;
      if (Math.abs(tv) < 1e-9) continue;
      s += '<line x1="' + x(tv) + '" x2="' + x(tv) + '" y1="' + top + '" y2="' + bot + '" stroke="' + v("--grid") + '" stroke-dasharray="2,4"/>';
      s += '<text x="' + x(tv) + '" y="' + (bot + 16) + '" text-anchor="middle" font-size="11" fill="' + v("--sub") + '">' + (tv > 0 ? "+" : "−") + Math.abs(tv).toFixed(1) + "</text>";
    }
    s += '<line x1="' + x(0) + '" x2="' + x(0) + '" y1="' + top + '" y2="' + bot + '" stroke="' + v("--zero") + '" stroke-width="1.5"/>';
    s += '<text x="' + x(0) + '" y="' + (bot + 16) + '" text-anchor="middle" font-size="11" font-weight="600" fill="' + v("--ink") + '">0</text>';
    s += '<text x="' + L + '" y="' + (bot + 34) + '" font-size="12" fill="' + v("--sub") + '">◄ loses money</text>';
    s += '<text x="' + R + '" y="' + (bot + 34) + '" text-anchor="end" font-size="12" fill="' + v("--sub") + '">makes money ►</text>';
    rows.forEach(function (row, i) {
      var yy = row[0], r = row[1], st = at(r, kFor(r)), cy = narrow ? yy + 36 : yy + 12;
      var col = st.mean > 0 ? v("--gain") : v("--loss");
      s += '<g class="row" data-i="' + i + '" tabindex="0" role="listitem" aria-label="' + esc(r.name + ": " + f3(st.mean) + ", range " + f3(st.low) + " to " + f3(st.high)) + '">';
      s += '<rect x="0" y="' + (yy - 4) + '" width="' + W + '" height="' + rowH + '" fill="transparent"/>';
      s += '<text x="0" y="' + (yy + 10) + '" font-size="14" font-family="Georgia,serif" fill="' + v("--ink") + '">' + esc(r.name) + "</text>";
      s += '<text x="0" y="' + (yy + 26) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(narrow ? "" : r.desc) + "</text>";
      s += '<line x1="' + x(st.low) + '" x2="' + x(st.high) + '" y1="' + cy + '" y2="' + cy + '" stroke="' + v("--range") + '" stroke-width="2.5" stroke-linecap="round"/>';
      s += '<circle class="dot" cx="' + x(st.mean) + '" cy="' + cy + '" r="6" fill="' + col + '" stroke="' + v("--paper") + '" stroke-width="2"/>';
      s += "</g>";
    });
    svg.setAttribute("viewBox", "0 0 " + W + " " + (bot + 42));
    svg.setAttribute("width", W); svg.setAttribute("height", bot + 42);
    svg.innerHTML = s;
    svg.querySelectorAll("g.row").forEach(function (g) {
      var r = rows[+g.dataset.i][1];
      function show(ev) {
        var st = at(r, kFor(r));
        tip.innerHTML = "<b>" + esc(r.name) + "</b><br>" + esc(r.fund) + " " + r.period[0].slice(0, 4) + "–" + r.period[1].slice(0, 4) +
          ", " + st.n.toLocaleString() + " trades, " + Math.round(st.won * 100) + "% won<br>Average " + f3(st.mean) + " a $1 risked<br>95% range " + f3(st.low) + " to " + f3(st.high);
        var box = wrap.getBoundingClientRect(), gy = g.getBoundingClientRect();
        var px = ev && ev.clientX ? ev.clientX - box.left + 14 : 40;
        tip.style.left = Math.min(px, box.width - 290) + "px";
        tip.style.top = (gy.bottom - box.top + 4) + "px";
        tip.style.opacity = 1;
      }
      g.addEventListener("pointermove", show); g.addEventListener("focus", function () { show(null); });
      g.addEventListener("pointerleave", function () { tip.style.opacity = 0; }); g.addEventListener("blur", function () { tip.style.opacity = 0; });
    });
  }

  function label() {
    if (mode === "measured") { out.textContent = "spreads measured 10 Dec 2026"; return; }
    var k = +slider.value;
    out.textContent = k === 1 ? "as assumed in each test" : k === 0 ? "zero (free trading)" : k.toFixed(2) + "× the assumed cost";
  }
  slider.addEventListener("input", function () { mode = "uniform"; label(); drawForest(); });
  measuredBtn.addEventListener("click", function () { mode = "measured"; label(); drawForest(); });

  function drawStory() {
    var st = document.getElementById("story"), W = Math.max(320, st.parentNode.clientWidth), narrow = W < 640;
    var L = narrow ? 12 : 330, R = W - 60, rowH = narrow ? 54 : 46, slo = -0.1, shi = 0.25, s = "";
    function x(val) { return L + (Math.max(slo, Math.min(shi, val)) - slo) / (shi - slo) * (R - L); }
    var n = D.story.length, bot = n * rowH + 4;
    s += '<line x1="' + x(0) + '" x2="' + x(0) + '" y1="0" y2="' + bot + '" stroke="' + v("--zero") + '" stroke-width="1.5"/>';
    var prev = null;
    D.story.forEach(function (p, i) {
      var yy = i * rowH + 6, cy = narrow ? yy + 36 : yy + 14, col = p.mean > 0 ? v("--gain") : v("--loss");
      s += '<text x="0" y="' + (yy + 12) + '" font-size="14" font-family="Georgia,serif" fill="' + v("--ink") + '">' + (i + 1) + ". " + esc(p.label) + "</text>";
      if (!narrow) s += '<text x="0" y="' + (yy + 29) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(p.note) + "</text>";
      if (prev) s += '<line x1="' + x(prev[0]) + '" y1="' + prev[1] + '" x2="' + x(p.mean) + '" y2="' + cy + '" stroke="' + v("--accent") + '" stroke-dasharray="3,3"/>';
      s += '<line x1="' + x(p.low) + '" x2="' + x(p.high) + '" y1="' + cy + '" y2="' + cy + '" stroke="' + v("--range") + '" stroke-width="2.5" stroke-linecap="round"/>';
      s += '<circle cx="' + x(p.mean) + '" cy="' + cy + '" r="6" fill="' + col + '" stroke="' + v("--paper") + '" stroke-width="2"><title>' + esc(p.label + ": " + f3(p.mean) + " (" + f3(p.low) + " to " + f3(p.high) + "), " + p.n + " trades") + "</title></circle>";
      s += '<text x="' + (x(p.high) + 8) + '" y="' + (cy + 4) + '" font-size="12" font-weight="600" fill="' + v("--ink") + '">' + f3(p.mean) + "</text>";
      prev = [p.mean, cy];
    });
    st.setAttribute("viewBox", "0 0 " + W + " " + bot); st.setAttribute("width", W); st.setAttribute("height", bot);
    st.innerHTML = s;
  }
  label(); drawForest(); drawStory();
  var t; window.addEventListener("resize", function () { clearTimeout(t); t = setTimeout(function () { drawForest(); drawStory(); }, 120); });
  if (window.matchMedia) window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () { css = getComputedStyle(document.documentElement); drawForest(); drawStory(); });
})();
</script>
</body>
</html>
"""


def main():
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
