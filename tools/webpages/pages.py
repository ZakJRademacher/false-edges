"""Puts the three pages together: text from content/, figures and tables from results/, charts drawn in the browser from embedded data."""
import json
import re
from pathlib import Path

from webpages import figures, markdown, parts

HERE, ROOT = Path(__file__).resolve().parent, parts.ROOT
PAGES = {                                   # file: (menu name, content, title, description)
    "index.html": ("Findings", "findings.md", "How false edges die: {{counts.rules}} trading rules, tested before funding them",
                   "{{counts.rules}} trading rules, each written down before it ran. None cleared the bar I'd set for beating an index fund."),
    "paper.html": ("Paper", "paper.md", "The paper: how {{counts.rules}} trading rules were tested, and what came out",
                   "The method, the data, every result and the limits, with a searchable table of all {{counts.rules}} rules."),
    "engineering.html": ("Engineering", "engineering.md", "The engineering: a test harness built not to fool its author",
                         "How the test harness works: dated company lists, runs that count once, a second program, and the faults they caught."),
}
MOVED = {                                   # sections of the old single page, and where each one lives now
    "h-all": "paper.html#h-all", "h-method": "engineering.html#h-method", "h-s3": "index.html#h-s3", "h-costs": "paper.html#h-costs",
    "h-stocks": "paper.html#h-stocks", "h-textbook": "paper.html#h-textbook", "h-old": "paper.html#h-old", "h-selling": "paper.html#h-selling",
    "h-costs2": "paper.html#h-costs", "h-untested": "paper.html#h-untested", "h-falls": "paper.html#h-falls", "h-wrong": "engineering.html#h-wrong",
    "h-next": "index.html#h-next", "h-check": "engineering.html#h-check"}
TREND = ("G", "Q1", "Q2", "I")              # the few smaller-falls tests shown on the Findings page


def chart(name: str, label: str, extra: str = "", focus: bool = False) -> str:
    return (f'<div class="chart" id="{name}-wrap"><svg id="{name}" role="img" aria-label="{parts.esc(label)}"{" tabindex=0" if focus else ""}></svg>'
            f'<div class="tip" role="status"></div></div>{extra}')


def legend(*items: tuple[str, str]) -> str:
    return '<p class="legend">' + "".join(f'<span><i class="{k}"></i>{parts.esc(t)}</span>' for k, t in items) + "</p>"


def steps(items, key: int) -> str:
    """Numbered boxes joined by arrows. They stack on a phone, where a drawing would be too small to read."""
    made = "".join(f'<li{" class=key" if i == key else ""}><b>{title}</b>{what}<small>{how}</small></li>' for i, (title, what, how) in enumerate(items, 1))
    return f'<ol class="flow">{made}</ol>'


FLOW = steps((
    ("Raw files", "Filings, prices, option quotes, dividends", "Saved as they came, never edited"),
    ("Clean", "Fake prices, reused tickers and wrong payouts taken out", "<code>harness/prices.py</code>"),
    ("Dated company list", "Who could be bought on that day, dead companies included", "<code>harness/companies.py</code>"),
    ("Picks, read by name", "What the rule would have bought, before any return is computed", "A hand check"),
    ("Account", "Costs, takeovers, collapses, new tickers", "<code>harness/portfolio.py</code>"),
    ("Luck test", "A range, and a bar that rises with every try", "<code>harness/luck.py</code>")), key=4)
ROUND = steps((
    ("Write the plan", "Rules, years, costs, what counts as a pass", "Committed before anything runs"),
    ("Attack it", "An automated review looks for peeking and gaps", "Changes are listed in the plan"),
    ("Check the data", "Names, gaps, endings, jumps", "No returns shown"),
    ("Rehearse", "The whole run, with its output thrown away", "Finds crashes"),
    ("Score once", "A marker file refuses a second run", "<code>harness/once.py</code>"),
    ("Recompute", "A second program, written from the plan alone", "Differences are chased to a cause")), key=5)


def years(run: dict) -> str:
    shut = "Not opened for any rule" if run["status"] == "not run yet" else "Opened once, for two rules"
    return ('<div class="years"><div><b>2016 to 2022</b>Open: share rules are scored here</div>'
            f'<div class="shut"><span><b>2023 to 2026, sealed</b>{shut}</span></div></div>')


def sealed(d: dict, short: bool = False) -> str:
    """The one run on the sealed years: why two rules earned it, and what happened, with the data check that failed as written. `short`: the Findings page's version."""
    f, p, s = figures.FORMATS, d["promising"], d["sealed"]
    size, pts, pct1 = f["size"], f["points"], f["pct1"]
    names = [f"<i>{parts.esc(d['rule'][k]['name'])}</i>" for k in ("round24-O14", "round24-O15")]
    now = {k: d["rule"][k]["mean"] for k in ("round24-O14", "round24-O15")}
    assert all(abs(p[k[-3:]]["beside_index"]["mean"] - d["rule"][k]["first"]["mean"]) < 1e-12 for k in now), "the plan's figures are no longer the first run's"
    why = (f"<p>Two rules, {names[0]} and {names[1]}, led the index by {size(p['O14']['beside_index']['mean'])} and {size(p['O15']['beside_index']['mean'])} points a year "
           f"over 2020 to 2022, the plan's figures; later fixes to the data moved them to {size(now['round24-O14'])} and {size(now['round24-O15'])}, as the table of every rule shows. "
           "That's within luck, but it met my conditions for one last test, a single unchanged run on the sealed years: ahead of the index, still ahead without their best company, and ahead in two of three years. ")
    if s["status"] == "not run yet":
        return why + "<b>That run hasn't happened yet.</b> Its result will go here, whatever it is.</p>"
    a, b, two = s["O14"], s["O15"], s["second_program"]
    plan_link = f'<a href="{parts.REPO}/blob/main/plans/stocks/sealed-o14-o15.md">'
    if short:
        return (f"<p>Two rules, {names[0]} and {names[1]}, earned one unchanged run on these years by leading the index from 2020 to 2022, though within luck. "
                f"<b>That run is done, and neither held up</b>: {pts(a['beside_index']['mean'])} and {pts(b['beside_index']['mean'])} points a year against the index, "
                "and no better than all the companies they chose from. A second program made the same picks. "
                f"The run's data check failed as I'd written it, on quotes the rules don't read; I changed it before any result. {plan_link}The plan</a> and "
                '<a href="paper.html#h-sealed">the paper</a> have the details.</p>')
    two_dp = lambda x: f"{100 * x:+.2f}".replace("-", "−")
    rng = lambda r: f"{pts(r['beside_index']['low'])} to {pts(r['beside_index']['high'])}"
    written = ", ".join(f"{v['as_written']:.1f}%" for v in s["check"].values())
    amended = ", ".join(f"{v['as_amended']:.1f}%" for v in s["check"].values())
    plan = f'<a href="{parts.REPO}/blob/main/plans/stocks/sealed-o14-o15.md">The plan</a>'
    return (why + "<b>That run is done, and neither held up.</b></p>"
            f"<p>From 2023 to November 2026 they grew {pct1(a['grew'])} and {pct1(b['grew'])} a year, while the index grew {pct1(a['market_grew'])} and {pct1(b['market_grew'])} over the same days: "
            f"{pts(a['beside_index']['mean'])} and {pts(b['beside_index']['mean'])} points a year (ranges {rng(a)} and {rng(b)}). "
            f"They also did no better than buying all the companies they chose from ({two_dp(a['beside_its_500']['mean'])} and {two_dp(b['beside_its_500']['mean'])} points a year), so the signal itself added nothing. "
            "Most of the gap came from holding hundreds of companies equally while the largest carried the index. "
            f"A second program, written from the plan alone, made the same picks in all {two['cycles']} cycles. The rules are dropped.</p>"
            "<p>Its data check failed as I'd written it. It counted every option quoted, and from September 2023 the source also listed far-off options nobody bid for: "
            f"usable quotes were {written} by year, with 95% needed. Before any result, I changed it to count the option nearest the share price, the only one the rules read "
            f"({amended} usable), and kept the failure on record. {plan} has both, and an outside reader's view that I should have stopped instead.</p>")


def blocks(d: dict) -> dict[str, str]:
    """Everything a page can place with a `::name` line."""
    card, stocks, every, n = d["card"], d["stocks"], d["every"], d["counts"]
    assert not n["cleared"], "a rule cleared the bar: the legends, the headline and the text need rewriting"
    scroll = lambda table: f'<div class="scroll">{table}</div>'
    p = lambda text: f"<p>{text}</p>"
    worse = {r["id"] for r in every["rules"] if r["key"].startswith("stocks-") and r["verdict"] == "reliably worse"}
    stats = ((n["rules"], "rules tested"), (n["cleared"], "cleared the bar"), (n["worse"], "reliably worse"), (n["cant_tell"], "too close to call"),
             (n["not_judged"], "couldn't be judged"))
    slider = ('<div class="controls"><label for="cost">Bid-ask cost</label><input type="range" id="cost" min="0" max="2" step="0.05" value="1" aria-describedby="cost-out">'
              '<output id="cost-out" for="cost">as assumed in each test</output><button type="button" id="measured">Use spreads measured 10 Dec 2026</button></div>')
    y = d["yearly"]
    return {
        "stats": '<div class="stats" role="list">' + "".join(f'<div role="listitem"><b>{a}</b><span>{parts.esc(b)}</span></div>' for a, b in stats) + "</div>",
        "flow": FLOW, "round": ROUND, "years": years(d["sealed"]), "sealed": sealed(d, short=True), "sealed-full": sealed(d), "timeline": f'<div class="tl">{parts.timeline_html()}</div>',
        "chart-dots": legend(("k-pass", "cleared the bar (none)"), ("k-miss", "reliably worse"), ("k-market", "can't be told from luck"), ("k-none", "couldn't be judged"))
        + chart("dots", f"One dot for each of {n['rules']} rules, by kind and verdict. None cleared the bar and {n['worse']} were reliably worse. Left and right arrows move through the rules.", focus=True),
        "chart-against": legend(("k-market", "range includes zero"), ("k-miss", "range wholly below zero"), ("k-pass", "range wholly above zero, but the rule still missed the bar"))
        + chart("against", f"{y['rules']} rules against an index, best average first. {y['cross']} ranges include zero, {y['below']} sit below it and {y['above']} above. Up and down arrows move through the rules.", focus=True),
        "chart-story": chart("story", "The weak-close rule's result at each check, falling towards zero"),
        "chart-falls": legend(("k-market", "the market's worst fall"), ("k-pass", "the rule's, passed"), ("k-miss", "the rule's, didn't pass"))
        + chart("falls", "Worst fall of each rule beside the market's over the same years"),
        "chart-falls-short": legend(("k-market", "the market's worst fall"), ("k-pass", "the rule's")) + chart("falls", "Worst fall of each rule beside the market's over the same years"),
        "chart-forest": chart("forest", "Average result and 95% range for each options rule", slider),
        "chart-stocks": chart("stocks", "Points a year against the index and 95% range for each of my own share rules"),
        "chart-textbook": chart("textbook", "Points a year against the market and 95% range for each textbook rule"),
        "all-rules": parts.filters(every) + f'<div class="scroll tall" tabindex="0" role="region" aria-label="Every rule">{parts.all_rules_table(every)}</div>',
        "options-table": scroll(parts.rules_table(card)), "story-table": scroll(parts.story_table(card)), "spreads-table": scroll(parts.spreads_table(d["spreads"])),
        "stocks-table": scroll(parts.stocks_table(stocks)), "textbook-table": scroll(parts.textbook_table(stocks)), "near-table": scroll(parts.near_table(stocks)),
        "falls-table": scroll(parts.falls_table(stocks)), "rounds-table": scroll(parts.stock_rounds_table(stocks)), "reruns-table": scroll(parts.reruns_table(stocks)), "fixes-table": scroll(parts.fixes_table(d["every"])),
        "factors-table": scroll(parts.factors_table(every)),
        "claims-table": scroll(parts.claims_table(every)), "one-best-table": scroll(parts.one_best_table(every)), "savers-table": scroll(parts.savers_table(every)),
        "near-text": p(parts.near_text(stocks, every["counts"]["allowed"])), "community-text": p(parts.community_text(every["rules"])), "selling-text": p(parts.selling_text(stocks)), "dip-text": p(parts.costs_text(stocks)), "not-held-text": p(parts.not_held_text(stocks)),
        "growth-text": p(parts.growth_text(stocks)), "own-below": p(parts.below_text(parts.own(stocks), worse)), "textbook-below": p(parts.below_text(parts.textbook(stocks), worse))}


def data_for(page: str, d: dict) -> dict:
    """Only what that page's charts draw."""
    card, stocks, every = d["card"], d["stocks"], d["every"]
    if page == "index.html":
        keep = ("name", "family", "verdict", "why", "unit", "years", "mean", "low", "high")
        return {"families": every["families"], "rules": [{k: r[k] for k in keep} for r in every["rules"]], "yearly": figures.YEARLY,
                "story": card["s3_story"], "falls": [d["falls"][k] for k in TREND]}
    if page == "paper.html":
        return {"options": card["rules"], "multipliers": card["multipliers"], "groups": parts.GROUPS,
                "stocks": {k: stocks[k] for k in ("rules", "groups", "textbook", "second_tests", "softeners", "one_stock")}}
    return {}


def contents(body: str) -> str:
    found = re.findall(r'<h2 id="([\w-]+)">(.+?)</h2>', body)
    return '<ol class="contents">' + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in found) + "</ol>"


def scripts(page: str, data: dict) -> str:
    out = ""
    if page == "index.html":                                                # an old link to a section that moved still lands on it
        moved = json.dumps({k: v for k, v in MOVED.items() if not v.startswith(page)})
        out += f"<script>(function () {{ var to = {moved}[location.hash.slice(1)]; if (to) location.replace(to); }})();</script>\n"
    if data:
        safe = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
        out += f'<script id="data" type="application/json">{safe}</script>\n<script>{(HERE / "charts.js").read_text(encoding="utf-8")}</script>'
    return out


def build(page: str, d: dict) -> str:
    _, source, title, about = PAGES[page]
    text = figures.fill((ROOT / "content" / source).read_text(encoding="utf-8"), d)
    body = markdown.render(text, {**blocks(d), "contents": "<!--contents-->"})
    menu = "".join(f'<a href="{f}"{" aria-current=page" if f == page else ""}>{p[0]}</a>' for f, p in PAGES.items())
    fields = {"TITLE": parts.esc(figures.fill(title, d)), "ABOUT": parts.esc(figures.fill(about, d)), "STYLE": (HERE / "style.css").read_text(encoding="utf-8"),
              "MENU": menu, "BODY": body.replace("<!--contents-->", contents(body)), "SCRIPT": scripts(page, data_for(page, d)), "REPO": parts.REPO}
    return re.sub(r"@@(\w+)@@", lambda m: fields[m[1]], (HERE / "template.html").read_text(encoding="utf-8"))
