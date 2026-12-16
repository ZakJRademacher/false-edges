"""Tables, and the sentences whose words depend on the results. Every number is read from results/ or the git history."""
import html
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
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
WORDS = ["None", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"]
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


def pts(x: float) -> str:
    """A share as signed percentage points."""
    return f"{100 * x:+.1f}".replace("-", "−")


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def listed(xs: list[str]) -> str:
    return xs[0] if len(xs) == 1 else f"{', '.join(xs[:-1])} and {xs[-1]}"


def own(s: dict) -> list[dict]:
    """The rules I put together myself, on the first stock chart."""
    return [r for r in s["rules"] if r["group"] not in s["textbook"]]


def textbook(s: dict) -> list[dict]:
    """The well-known rules, on the second."""
    return [r for r in s["rules"] if r["group"] in s["textbook"]]


def rerun_of(s: dict, rid: str) -> dict:
    r = next(x for x in s["reruns"] if x["id"] == rid)
    return {"name": esc(r["name"]), "first": pts(r["first"]), "again": pts(r["again"])}


def below_text(rules: list[dict], worse: set[str]) -> str:
    """The rules whose whole range is below the index, named, and which of them are reliably worse at the final bar (`worse`, by id)."""
    below = [r for r in rules if r["high"] < 0]
    assert worse & {r["id"] for r in rules} <= {r["id"] for r in below}, "a rule is reliably worse with part of its range above zero"
    if not below:
        return "None sits wholly below it either."
    name = lambda r: f"<i>{esc(r['name'])}</i>"
    out = f"{WORDS[len(below)]} {'sits' if len(below) == 1 else 'sit'} wholly below it: {listed([name(r) for r in below])}. "
    sure = [name(r) for r in below if r["id"] in worse]
    if len(sure) == len(below):
        return out + f"{'That rule' if len(below) == 1 else 'Those rules'} did reliably worse than the index."
    if not sure:
        return out + f"{"It isn't" if len(below) == 1 else "Neither is" if len(below) == 2 else "None is"} far enough below to rule out luck at the final bar, so {'it counts' if len(below) == 1 else 'they count'} as can't tell."
    return out + f"Only {listed(sure)} {'is' if len(sure) == 1 else 'are'} far enough below to rule out luck at the final bar. The others count as can't tell."


def community_text(rows: list[dict]) -> str:
    """The community's rules: the ones that reliably lost money named, with their count, and the ones only their range puts below zero."""
    rs = [r for r in rows if r["family"] == "community"]
    worse = [r for r in rs if r["verdict"] == "reliably worse"]
    below = [r for r in rs if r["verdict"] != "reliably worse" and r["high"] < 0]
    unclear = [r for r in rs if r["verdict"] == "can't tell"]
    assert len(worse) + len(unclear) == len(rs), "a community rule is neither reliably worse nor can't tell: the text needs another case"
    name = lambda r: f"<i>{esc(r['name'])}</i> ({pts(r['mean'])} points a year)"
    out = (f"{WORDS[len(rs)]} rules came from one trading community's own handbook. They're judged against making nothing, not against the index. "
           + (f"{WORDS[len(worse)]} reliably lost money: {listed([name(r) for r in worse])}. The other {WORDS[len(unclear)].lower()} can't be told from luck. " if worse
              else f"None reliably lost money, and all {WORDS[len(rs)].lower()} can't be told from luck. ")
           + (f"{listed([name(r) for r in below])} {'has its' if len(below) == 1 else 'have their'} range wholly below zero, but not by the final luck bar. " if below else "")
           + "Choosing unusually strong or weak shares added nothing reliable over the other large companies that day.")
    assert out.count("<i>") == len(worse) + len(below), "the sentence names a different number of rules than it counts"
    return out


def per_year(r: dict) -> tuple[str, str]:
    """What a rule and its index each grew by a year, over the same months."""
    return f"{100 * r['per_year']:.1f}%", f"{100 * r['market_per_year']:.1f}%"


LEVEL = 0.0025      # a lead this small is a tie: the independent check moves growth gaps by up to 0.15 points


def growth_text(s: dict) -> str:
    """Why an average gap isn't growth, and which rules grew faster than their index."""
    lead = lambda r: r["per_year"] - r["market_per_year"]
    said = lambda r: f"<i>{esc(r['name'])}</i> ({per_year(r)[0]} a year against {per_year(r)[1]})"
    ahead = sorted((r for r in own(s) if lead(r) > LEVEL), key=lead, reverse=True)
    level = [r for r in own(s) if abs(lead(r)) <= LEVEL]
    solo, j = {x["rule"]: x for x in s["one_stock"]}, next(r for r in s["rules"] if r["id"] == "J")
    lean = "".join(f"<i>{esc(r['name'])}</i> falls behind on average without {esc(solo[r['id']]['stock'])}. "
                   for r in ahead + level if r["id"] in solo and solo[r["id"]]["without"] < 0)
    grew, market = per_year(j)
    return (f"<b>An average isn't growth.</b> The chart shows average gaps, and those flatter a jumpy rule: lose half your money, then gain half, "
            f"and the average is zero but you're down a quarter. <i>{esc(j['name'])}</i> averaged {pts(j['mean'])} points a year against the index, yet "
            f"grew {grew} a year while the index grew {market}. {WORDS[len(ahead)]} of these {len(own(s))} rules grew faster than "
            f"their index: {', '.join(said(r) for r in ahead[:-1])} and {said(ahead[-1])}. "
            + "".join(f"{said(r)} came out about level. " for r in level) + f"{lean}No lead is big enough to rule out luck.")


def stocks_table(s: dict) -> str:
    solo = {x["rule"]: x for x in s["one_stock"]}
    rows = "".join(
        f"<tr><td>{esc(r['name'])}<br><small>{esc(r['desc'])}</small></td><td>{r['period'][0][:4]}–{r['period'][1][:4]}</td>"
        f"<td class=n>{pts(r['mean'])} ({pts(r['low'])} to {pts(r['high'])})</td>"
        f"<td class=n>{' / '.join(per_year(r))}</td>"
        f"<td class=n>{pts(solo[r['id']]['without']) if r['id'] in solo else 'not measured'}</td>"
        f"<td class=n>{pct(r['worst_drop'])} / {pct(r['market_worst_drop'])}</td></tr>" for r in own(s))
    return ("<table><thead><tr><th>Rule</th><th>Years</th><th>Points a year against the index (95% range)</th>"
            "<th>Growth a year: rule / index</th><th>Without its best stock</th>"
            "<th>Worst fall: rule / index</th></tr></thead><tbody>" + rows + "</tbody></table>")


def textbook_table(s: dict) -> str:
    gap = lambda m: f"{pts(m['mean'])} ({pts(m['low'])} to {pts(m['high'])})"
    second, live = s["second_tests"], s["after_launch"]

    def again(rid: str) -> str:
        if rid in live:
            x = live[rid]
            return f"Since the index went live in {x['from'][:4]}, growth a year: {100 * x['per_year']:.1f}% / {100 * x['spy_per_year']:.1f}%"
        return gap(second[rid]) if rid in second else "none"
    rows = "".join(
        f"<tr><td>{esc(r['name'])}<br><small>{esc(r['desc'])}</small></td><td>{r['period'][0][:4]}–{r['period'][1][:4]}</td><td class=n>{gap(r)}</td>"
        f"<td class=n>{' / '.join(per_year(r))}</td><td{'' if r['id'] in live else ' class=n'}>{again(r['id'])}</td>"
        f"<td class=n>{pct(r['worst_drop'])} / {pct(r['market_worst_drop'])}</td></tr>" for r in textbook(s))
    return ("<table><thead><tr><th>Rule</th><th>Years</th><th>Points a year against its market (95% range)</th><th>Growth a year: rule / market</th>"
            "<th>Second test (95% range)</th><th>Worst fall: rule / market</th></tr></thead><tbody>" + rows + "</tbody></table>")


MODELS = (("CAPM", "Market only"), ("FF3+MOM", "Three factors and momentum"), ("FF5+MOM", "Five factors and momentum"))


def factor_leads(every: dict) -> list[dict]:
    """The rules whose lead after the risk factors cleared the bar on any model, longest history first."""
    rows = [r for r in every["rules"] if any(r.get("factors", {}).get(m, {}).get("verdict") == "cleared" for m, _ in MODELS)]
    return sorted(rows, key=lambda r: r["factors"]["CAPM"]["first"])


def factors_table(every: dict) -> str:
    """Each factor-adjusted lead that cleared the bar on some model, by model, with C15 again on its daily closes."""
    def cell(f: dict, first: str) -> str:
        said = f"{pts(f['alpha'])}, t {f['t']:.1f}".replace("-", "−")
        if f["verdict"] == "cleared":
            said += "<br><small>clears" + ("" if f["wide_verdict"] == "cleared" else ", but not with the regressions counted") + "</small>"
        return said + (f"<br><small>from {f['first'][:4]}</small>" if f["first"] != first else "")
    rows = ""
    for r in factor_leads(every):
        f = r["factors"]
        rows += (f"<tr><td>{esc(r['name'])}</td><td>{f['CAPM']['first'][:4]}–{f['CAPM']['last'][:4]}</td><td class=n>{pts(r['mean'])}</td>"
                 + "".join(f"<td class=n>{cell(f[m], f['CAPM']['first'])}</td>" for m, _ in MODELS) + "</tr>")
        if r["key"] == every["factors"]["by_day"]["key"]:
            b = every["factors"]["by_day"]
            rows += (f"<tr><td>{esc(r['name'])}, by day</td><td>{b['first'][:4]}–{b['last'][:4]}</td><td class=n>–</td>"
                     + "".join(f"<td class=n>{cell({**b[m], 'first': b['first']}, b['first'])}</td>" for m, _ in MODELS) + "</tr>")
    return ("<table><thead><tr><th>Rule</th><th>Years</th><th>Points a year against its yardstick</th>"
            + "".join(f"<th>{t}: points a year</th>" for _, t in MODELS) + "</tr></thead><tbody>" + rows + "</tbody></table>")


def near_table(s: dict) -> str:
    """The rules with a range above zero, and how each did later and in its second test."""
    by, second = {r["id"]: r for r in s["rules"]}, s["second_tests"]
    gap = lambda mean, low, high: f"{pts(mean)} ({pts(low)} to {pts(high)})"
    rows = "".join(f"<tr><td>{esc(by[n['rule']]['name'])}</td><td class=n>{gap(*(by[n['rule']][k] for k in ('mean', 'low', 'high')))}</td>"
                   f"<td class=n>{gap(*(n['since_1990'][k] for k in ('gap', 'low', 'high')))}</td>"
                   f"<td class=n>{gap(*(second[n['rule']][k] for k in ('mean', 'low', 'high')))}</td></tr>" for n in s["near_misses"])
    return ("<table><thead><tr><th>Rule</th><th>Every year</th><th>Since 1990</th><th>Second test</th></tr></thead><tbody>" + rows + "</tbody></table>")


def near_text(s: dict, bar: float) -> str:
    """The ranges above zero: the one that came closest to the final luck bar (`bar`) and why it still failed, and what became of them all."""
    by, near = {r["id"]: r for r in s["rules"]}, s["near_misses"]
    assert all(n["p"] > bar for n in near), "a rule cleared the final luck bar: this text says none did"
    best = min(near, key=lambda n: n["p"])
    then = best["p"] <= best["bar"]
    safer = [f"<i>{esc(by[n['rule']]['name'])}</i>" for n in near if n["sharpe_gap"][1] > 0]
    r, now, again = by[best["rule"]], sum(n["since_1990"]["low"] > 0 for n in near), sum(n["second_low"] > 0 for n in near)
    return (f"{WORDS[len(near)]} ranges sit above zero, so I'll say plainly why none counts as a pass. The luck bar rises with every rule tried. At the final one, a "
            f"result has to be one that luck would produce less than once in {round(1 / bar, -2):,.0f} tries, and none is. <i>{esc(r['name'])}</i> came closest, averaging "
            f"{pts(r['mean'])} points a year. " + (f"It cleared the bar as it stood when it ran, once in {round(1 / best['bar'], -2):,.0f}, but not today's. " if then else "")
            + f"It failed on risk too: its worst fall was {pct(r['worst_drop'])} against the market's {pct(r['market_worst_drop'])}, more than the "
            f"five extra points I'd allowed. The other {WORDS[len(near) - 1].lower()} missed the luck bar by more. And the leads have faded. {WORDS[now]} of the {WORDS[len(near)].lower()} has a range "
            f"above zero since 1990, and {WORDS[again].lower()} does in its second test. "
            f"Over the full record {listed(safer)} also gave reliably more return for their ups and downs than the market did. That's history worth knowing, not a pass:")


def selling_text(s: dict) -> str:
    by, late = {r["id"]: r for r in s["rules"]}, s["after_launch"]["W1"]
    grew = lambda i: f"{per_year(by[i])[0]} a year against {per_year(by[i])[1]}"
    return (f"Selling a put every month grew {grew('W1')} for holding the index. It fell less, {pct(by['W1']['worst_drop'])} against {pct(by['W1']['market_worst_drop'])}, but that index only went live in "
            f"{late['from'][:4]}; everything earlier is the exchange's own back-test. Since then it has grown {100 * late['per_year']:.1f}% a year against {100 * late['spy_per_year']:.1f}%, with "
            f"less return for its ups and downs than the index itself (a Sharpe ratio of {late['sharpe']:.2f} against {late['spy_sharpe']:.2f}). Selling calls on shares you own grew {grew('Z3')} for the index over its own years, "
            f"and a monthly iron condor grew {grew('W2')}. Buying insurance instead, a put 5% below the market, grew {grew('W3')}.")


def costs_text(s: dict) -> str:
    b, by = s["bounce_costs"], {r["id"]: r for r in s["rules"]}
    names = listed([f"<i>{esc(by[i]['name'])}</i>" for i in s["costs_matter"]])
    return (f"<i>{esc(by['T3']['name'])}</i> is the clearest case. With free trading it grew {100 * b['no_costs']:.1f}% a year, level with the index's {100 * b['spy']:.1f}%. "
            f"With ordinary costs it grew {100 * b['with_costs']:.1f}%. In the last round, {WORDS[len(s['costs_matter'])].lower()} verdicts would change if trading were free: {names}.")


def not_held_text(s: dict) -> str:
    """The two later rules that passed as a complement, and how they did in the US since 1990."""
    by, late = {r["id"]: r for r in s["softeners"]}, s["since_1990"]
    g = by["Y10"]["sharpe_gap"]
    return (f"<b>Two more passed, then didn't hold up.</b> <i>{esc(by['Y8']['name'])}</i> and <i>{esc(by['Y10']['name'].replace('The turn', 'the turn'))}</i> passed on the long US record and again "
            f"abroad. The turn of the month was the only rule on this chart whose return for its ups and downs (the Sharpe ratio) was reliably better than the market's, by {g[0]:.2f} (+{g[1]:.2f} to +{g[2]:.2f}). "
            f"So I looked at the US since 1990 on its own, a check I hadn't planned. There the ratios came to {late['Y8']['sharpe']:.2f} and {late['Y10']['sharpe']:.2f}, "
            f"against {late['trend']['spy_sharpe']:.2f} for simply holding on. The plain 10-month rule managed {late['trend']['sharpe']:.2f}. Of the timing rules, it's the only one I'd still call insurance.")


def falls_table(s: dict) -> str:
    rows = "".join(
        f"<tr><td>{esc(r['name'])}<br><small>{esc(r['desc'])}</small></td><td>{r['period'][0][:4]}–{r['period'][1][:4]}</td>"
        f"<td class=n>{pct(r['worst_drop'])} / {pct(r['market_worst_drop'])}</td>"
        f"<td class=n>{100 * r['per_year']:.1f}% / {100 * r['market_per_year']:.1f}%</td>"
        f"<td>{'yes' if r['verdict'] == 'does its job' else 'no'}</td></tr>" for r in s["softeners"])
    return ("<table><thead><tr><th>Rule</th><th>Years</th><th>Worst fall: rule / market</th><th>Return a year: rule / market</th>"
            "<th>Passed?</th></tr></thead><tbody>" + rows + "</tbody></table>")


def stock_rounds_table(s: dict) -> str:
    when = lambda t: f"{datetime.fromisoformat(t):%b %d, %H:%M}"
    rows = "".join(f"<tr><td><a href=\"{REPO}/blob/main/{r['plan']}\">{esc(r['label'])}</a></td><td>{esc(r['what'])}</td>"
                   f"<td class=n>{when(r['planned'])}</td><td class=n>{when(r['recorded'])}</td></tr>" for r in s["rounds"])
    return ("<table><thead><tr><th>Plan</th><th>What it tested</th><th>Plan committed</th><th>Results committed</th></tr></thead><tbody>"
            + rows + "</tbody></table>")


def reruns_table(s: dict) -> str:
    rows = "".join(f"<tr><td>{esc(r['name'])}</td><td class=n>{pts(r['first'])}</td><td class=n>{pts(r['again'])}</td></tr>" for r in s["reruns"])
    return ("<table><thead><tr><th>Rule</th><th>First run</th><th>On the better data</th></tr></thead><tbody>" + rows + "</tbody></table>")


def fixes_table(every: dict) -> str:
    """Every rule the 2016-2022 list and price fixes changed: the figure published first, the rerun's, and the verdict if it moved."""
    rows = [r for r in every["rules"] if "first" in r]
    verdict = lambda r: esc(r["verdict"]) if r["first"]["verdict"] == r["verdict"] else f"<b>{esc(r['first']['verdict'])} \u2192 {esc(r['verdict'])}</b>"
    body = "".join(f"<tr><td>{esc(r['name'])}</td><td class=n>{pts(r['first']['mean'])}</td><td class=n>{pts(r['mean'])}</td>"
                   f"<td class=n>{pts(r['low'])} to {pts(r['high'])}</td><td>{verdict(r)}</td></tr>" for r in rows)
    return ("<table><thead><tr><th>Rule</th><th>First run</th><th>With the fixes</th><th>95% range now</th><th>Verdict</th></tr></thead><tbody>"
            + body + "</tbody></table>")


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


def all_rules_table(d: dict) -> str:
    """Every rule of every round, for the searchable table."""
    num = lambda x: "" if x is None else f"{x:.6g}"
    rows = []
    for r in d["rules"]:
        gap = "none"
        if r["mean"] is not None:
            show = fmt if r["unit"].startswith("times") else pts
            unit = r["unit"] if not r["unit"].startswith("of") else "% " + r["unit"]
            gap = f"{show(r['mean'])} ({show(r['low'])} to {show(r['high'])})<br><small>{esc(unit)}</small>"
        grew = f"{100 * r['grew']:.1f}% / {100 * r['market_grew']:.1f}%" if r["grew"] is not None else ""
        fall = f"{pct(r['worst_drop'])} / {pct(r['market_worst_drop'])}" if r["worst_drop"] is not None else ""
        about = ". ".join(x for x in (r["desc"], f"Claimed by {r['claimant']}" if r["claimant"] else "") if x)
        years = f"{r['years'][0][:4]}–{r['years'][1][:4]}" if r["years"] else ""
        why = f"<br><small>{esc(r['why'])}</small>" if r["why"] else ""
        rows.append(f"<tr data-f=\"{r['family']}\" data-v=\"{esc(r['verdict'])}\"><td><a href=\"{REPO}/blob/main/{r['plan']}\">{esc(r['name'])}</a><br><small>{esc(about)}</small></td>"
                    f"<td>{years}</td><td class=n data-s=\"{num(r['mean'] if r['unit'].endswith('against the index') else None)}\">{gap}</td><td class=n data-s=\"{num(r['grew'])}\">{grew}</td>"
                    f"<td class=n data-s=\"{num(r['worst_drop'])}\">{fall}</td><td>{esc(r['verdict'])}{why}</td></tr>")
    names = ("Rule and its plan", "Years", "Average result (95% range)", "Grew a year: rule / index", "Worst fall: rule / index", "Verdict")
    heads = "".join(f"<th scope=col><button type=button>{h}</button></th>" for h in names)
    return f'<table id="rules"><thead><tr>{heads}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def filters(d: dict) -> str:
    families = "".join(f'<option value="{k}">{esc(n)}</option>' for k, n in d["families"].items())
    verdicts = "".join(f"<option>{esc(x)}</option>" for x in ("reliably worse", "can't tell", "not judged"))
    return (f'<div class="filters"><label for="q">Search</label><input id="q" type="search" placeholder="covered calls, dividend, 2016…"><label for="fam">Kind</label>'
            f'<select id="fam"><option value="">All</option>{families}</select><label for="ver">Verdict</label><select id="ver"><option value="">All</option>{verdicts}</select>'
            f'<output id="shown" aria-live="polite">{len(d["rules"])} rules</output></div>')


def claims_table(d: dict) -> str:
    """The claims that could be checked both ways: on their author's years, and after they were published."""
    rows = "".join(f"<tr><td>{esc(r['name'])}<br><small>{esc(r['claimant'])}</small></td><td>{'yes' if r['shows_up'] == 'shows up' else 'no'}</td>"
                   f"<td class=n>{pts(r['mean'])} ({pts(r['low'])} to {pts(r['high'])})</td><td>{esc(r['verdict'])}</td></tr>"
                   for r in d["rules"] if r["shows_up"] not in (None, "can't say") and r["verdict"] != "not judged")
    return ("<table><thead><tr><th>Claim</th><th>Held up on its author's own years?</th><th>Since it was published, points a year against the index (95% range)</th>"
            f"<th>Verdict</th></tr></thead><tbody>{rows}</tbody></table>")


def one_best_table(d: dict) -> str:
    by = {r["key"]: r for r in d["rules"]}
    rows = ""
    for x in d["without_best"]:
        r = by[x["key"]]
        rows += (f"<tr><td>{esc(r['name'])}<br><small>{esc(r['claimant'])}</small></td><td class=n>{100 * r['grew']:.1f}% / {100 * r['market_grew']:.1f}%</td>"
                 f"<td class=n>{pts(x['with'])}</td><td class=n>{pts(x['without'])}<br><small>{esc(x['company'])}</small></td></tr>")
    return ("<table><thead><tr><th>Claim</th><th>Grew a year: rule / index</th><th>Average gap, points a year</th><th>The same without its best company</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


SAVERS = {"Hold": "Hold the index", "Trend": "Trend exit", "70/30": "70% shares, 30% Treasury bills"}


def savers_table(d: dict) -> str:
    rows = "".join(f"<tr><td>{name}</td><td class=n>{x['median']:.0f}</td><td class=n>{pct(x['median_fall'])}</td><td class=n>{pct(x['worst_fall'])}</td></tr>"
                   for k, name in SAVERS.items() for x in [d["savers"]["taxable"][k]])
    return ("<table><thead><tr><th>Taxable account</th><th>Ending money, in monthly deposits (middle saver)</th><th>Worst fall, middle saver</th><th>Worst fall of any saver</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")
