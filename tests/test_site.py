"""The three pages: every figure from the results, nothing unfilled, and no sentence the numbers don't support."""
import html
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools")]

from webpages import figures, markdown, pages, parts  # noqa: E402

LIMITS = {"index.html": 1000, "paper.html": 4500, "engineering.html": 1500}


@pytest.fixture(scope="module")
def d():
    return figures.gather()


@pytest.fixture(scope="module")
def site(d):
    return {page: pages.build(page, d) for page in pages.PAGES}


def words(page: str) -> int:
    """What a reader reads: the main text, without tables, charts, code or the commit list."""
    main = page[page.index("<main"):page.index("</main>")]
    main = re.sub(r"<(table|svg|pre|footer)\b.*?</\1>", " ", main, flags=re.S)
    main = re.sub(r'<div class="(tl|filters)">.*?(?=</details>|<div class="scroll)', " ", main, flags=re.S)
    return len(re.findall(r"\S*\w\S*", html.unescape(re.sub(r"<[^>]+>", " ", main))))


def embedded(page: str) -> dict:
    return json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1))


def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


# the builder

def test_markdown_escapes_and_keeps_its_place():
    out = markdown.render("# A <b> {#top}\n\nOne *two* **three** `a*b*c` [x](y.html)\nstill one\n\n- a\n- b\n  more\n\n| H | I |\n|---|---|\n| 1 | 2 |\n\n```\n<x>\n```\n\n::fold Title\n::made\n::end", {"made": "<hr>"})
    assert '<h1 id="top">A &lt;b&gt;</h1>' in out
    assert '<p>One <i>two</i> <b>three</b> <code>a*b*c</code> <a href="y.html">x</a> still one</p>' in out
    assert "<ul><li>a</li><li>b more</li></ul>" in out and "<td>1</td><td>2</td>" in out and "<pre>&lt;x&gt;</pre>" in out
    assert "<details><summary>Title</summary>\n<hr>\n</details>" in out


def test_an_unknown_figure_or_block_stops_the_build(d):
    for text in ("{{counts.nothing}}", "{{counts.rules|nothing}}"):
        with pytest.raises(KeyError):
            figures.fill(text, d)
    with pytest.raises(KeyError):
        markdown.render("::nothing", {})
    assert figures.fill("{{counts.rules}} and {{rule.stocks-J.mean|points}}", d) == "118 and +3.5"


def test_pages_are_self_contained_filled_in_and_short(site):
    for name, page in site.items():
        assert "{{" not in page and "@@" not in page and "\n::" not in page, name
        assert not re.search(r'<(script|link|img|iframe)[^>]+(src|href)="https?:', page), name
        assert words(page) <= LIMITS[name], (name, words(page))
        assert page.count("<h1") == 1 and 'lang="en"' in page


def test_no_result_is_typed_by_hand():
    for f in (ROOT / "content").glob("*.md"):
        typed = re.sub(r"\]\(https?://[^)]+\)", "]", re.sub(r"\{\{[^}]+\}\}", "", f.read_text(encoding="utf-8")))     # a link's address isn't a result
        assert not re.findall(r"[+−]\d+\.\d|-\d+\.\d", typed), f.name


def test_every_link_and_old_address_lands_somewhere(site):
    ids = {name: set(re.findall(r'\bid="([^"]+)"', page)) for name, page in site.items()}
    for name, page in site.items():
        found = re.findall(r'\bid="([^"]+)"', page)
        assert len(found) == len(set(found)), name
        for href in re.findall(r'<a [^>]*href="([^"]+)"', page):
            if href.startswith("https://github.com/ZakJRademacher/false-edges/blob/main/"):
                assert (ROOT / href.split("/blob/main/")[1].split("#")[0]).exists(), href
            elif not href.startswith("http"):
                where, _, spot = href.partition("#")
                where = where or name
                assert where in ids and (not spot or spot in ids[where]), (name, href)
    for old, new in pages.MOVED.items():
        where, spot = new.split("#")
        assert spot in ids[where], new
        if where != "index.html":
            assert old not in ids["index.html"] and f'"{old}": "{new}"' in site["index.html"]


def test_nothing_published_names_an_account():
    files = [*(ROOT / "plans").rglob("*.md"), *(ROOT / "results").glob("*.json"), *(ROOT / "site").glob("*.html"), *(ROOT / "content").glob("*.md"), *(ROOT / "docs").glob("*.md"), ROOT / "README.md"]
    for f in files:
        assert not re.search(r"keyring|@gmail|C:\\\\?Users", f.read_text(encoding="utf-8"), re.I), f


# what the pages say about all the rules

def test_every_rule_is_in_the_table_once_with_its_plan(d, site):
    table = between(site["paper.html"], '<table id="rules">', "</table>")
    rows = re.findall(r'<tr data-f="(\w+)" data-v="([^"]+)">(.*?)</tr>', table, re.S)
    assert len(rows) == 118 == len(d["every"]["rules"])
    for r, (family, verdict, row) in zip(d["every"]["rules"], rows, strict=True):
        assert family == r["family"] and html.unescape(verdict) == r["verdict"] and f">{parts.esc(r['name'])}</a>" in row
        assert (ROOT / r["plan"]).exists() and f"/blob/main/{r['plan']}" in row
        if r["mean"] is not None and not r["unit"].startswith("times"):
            assert f"{parts.pts(r['mean'])} ({parts.pts(r['low'])} to {parts.pts(r['high'])})" in row


def test_counts_come_from_the_rules(d, site):
    rules, page = d["every"]["rules"], site["index.html"]
    said = {v: sum(r["verdict"] == v for r in rules) for v in ("cleared the bar", "reliably worse", "can't tell", "not judged")}
    assert said["cleared the bar"] == 0 and sum(said.values()) == 118 and d["counts"]["tries"] == 164   # 126, and 38 reruns with the list fixed
    for n, label in ((118, "rules tested"), (0, "cleared the bar"), (said["reliably worse"], "reliably worse"), (said["can't tell"], "too close to call"),
                     (said["not judged"], "couldn&#x27;t be judged")):
        assert f"<b>{n}</b><span>{label}</span>" in page
    assert "164 rules" not in "".join(site.values()) and "164 tries" in site["paper.html"]          # 164 counts reruns, so it isn't a count of rules


def test_the_charts_get_the_recorded_numbers(d, site):
    first, paper = embedded(site["index.html"]), embedded(site["paper.html"])
    assert [r["mean"] for r in first["rules"]] == [r["mean"] for r in d["every"]["rules"]]
    assert paper["options"] == d["card"]["rules"] and paper["stocks"]["rules"] == d["stocks"]["rules"] and paper["stocks"]["softeners"] == d["stocks"]["softeners"]
    for chart in ("dots", "against", "story", "falls"):
        assert f'<svg id="{chart}"' in site["index.html"]
    for chart in ("forest", "stocks", "textbook", "falls"):
        assert f'<svg id="{chart}"' in site["paper.html"]


def test_the_headline_does_not_claim_more_than_the_verdicts(d, site):
    """One rule got past the luck test as it stood when it ran, but none passes the final one, and that one failed on its worst fall too."""
    near, bar = d["stocks"]["near_misses"], d["counts"]["allowed"]
    best = [n for n in near if n["p"] <= n["bar"]]
    assert [n["rule"] for n in best] == ["X4"] and not best[0]["drop_ok"] and not any(n["p"] <= bar for n in near)
    page = " ".join(site["index.html"].split())
    assert "None cleared the bar I'd set" in page and "None passed the final luck test." in page
    assert "It cleared the bar as it stood when it ran, once in 3,000, but not today's." in site["paper.html"]
    assert all(n["since_1990"]["low"] < 0 for n in near) and "None has a range above zero since 1990" in page
    assert d["yearly"]["above"] == len(near) == 5


def test_the_chart_of_falls_on_the_first_page_shows_only_rules_that_passed(d):
    assert all(d["falls"][k]["verdict"] == "does its job" for k in pages.TREND)


def test_claims_are_counted_as_the_text_says(d):
    claims = [r for r in d["every"]["rules"] if r["family"] == "claims"]
    checked = [r for r in claims if r["shows_up"] not in (None, "can't say")]
    assert len(claims) == 35 and len(checked) == d["claims"]["checked_on_their_own_years"]
    assert sum(r["shows_up"].startswith("shows up") for r in checked) == d["claims"]["showed_up"]
    assert not any(r["verdict"] == "cleared the bar" or (r["low"] or 0) > 0 for r in claims)
    picking = [r for r in claims if r["round"] == "22"]
    assert [r["name"] for r in picking if r["mean"] > 0] == ["Trend Template"]
    assert d["best"]["round22-P2"]["company"] == "GameStop" and d["best"]["round22-P2"]["without"] < 0


def test_the_ways_of_selling_options_are_all_there_and_none_led(d):
    sold = [d["rule"][k] for k in figures.SELLING]
    assert len(sold) == 9 and all(re.search(r"sell|wheel", r["name"] + r["desc"], re.I) for r in sold if r["key"] != "round24-O12")
    assert all((r["low"] or 0) <= 0 for r in sold)


def test_what_the_tests_could_see_matches_the_harness(d):
    for r in d["every"]["rules"]:
        if r["mean"] is not None:
            assert figures.error_of(r) > 0
    s = d["sees"]
    assert s["short"] > s["short_one_try"] > 0.10 and s["short"] > s["long"] > 0.04 and s["short_rules"] > 30


def test_the_one_sealed_run_is_shown_with_its_failed_check_and_the_second_program(d, site):
    s = d["sealed"]
    assert s["status"] == "run" and {s["O14"]["verdict"], s["O15"]["verdict"]} == {"didn't hold up"} and s["second_program"]["same_picks"]
    assert all(s[k]["beside_index"]["mean"] < 0 and s[k]["beside_index"]["high"] > 0 and not s[k]["adds"] for k in ("O14", "O15"))
    assert all(f["as_written"] < 95 <= f["as_amended"] for f in s["check"].values())
    for name in ("index.html", "paper.html"):
        page = site[name]
        assert "neither held up" in page and "failed as I'd written it" in page and "same picks" in page, name
        assert "−4.8 and −4.9 points a year" in page and "plans/stocks/sealed-o14-o15.md" in page and "hasn't happened yet" not in page, name
    abstract = site["paper.html"].split("<h2", 2)[1]
    assert "held-back years" in abstract and "neither held up" in abstract
    assert "Opened once, for two rules" in site["paper.html"] and "No share rule has been scored on 2023" not in site["paper.html"]
    assert "That run hasn't happened yet" in pages.sealed({**d, "sealed": {"status": "not run yet"}})


def test_faults_found_late_are_on_the_pages_with_what_they_changed(d, site):
    f = d["every"]["list_gaps"]["fixes"]
    assert "haven't measured" not in "".join(site.values())
    assert f"moved {f['changed']} rules by up to {100 * f['largest_change']:.1f} points a year" in site["index.html"]
    assert f"{f['rerun']} rules in all." in site["engineering.html"] and f"{f['changed']} rules moved" in site["engineering.html"] and "49 heavily traded tickers" in site["paper.html"]
    table = parts.fixes_table(d["every"])
    assert table in site["engineering.html"] and table.count("<tr>") == 1 + f["changed"] and table.count("\u2192") == len(f["verdicts_changed"]) == 0


# sentences carried over from the first version of the page

def test_every_options_round_links_its_plan_and_commits(site):
    page = site["engineering.html"]
    for _, path, _ in parts.ROUNDS:
        assert f"/blob/main/{path}" in page
    assert page.count("/commit/") >= 2 * (len(parts.ROUNDS) - 1) + 1


def test_every_share_round_links_its_plan_and_says_the_times_cannot_be_checked_here(d, site):
    page = site["engineering.html"]
    for r in d["stocks"]["rounds"]:
        assert (ROOT / r["plan"]).exists() and f"/blob/main/{r['plan']}" in page
    assert "private repository" in page and "can't rerun" in page


def test_free_trading_would_not_have_saved_the_options_rules(d, site):
    assert all(v["low"] <= 0 for r in d["card"]["rules"] for v in r["at"].values())
    assert "Even with the spread set to zero, no options rule's range sits above zero" in site["paper.html"]


def test_ranges_above_zero_are_owned_up_to(d, site):
    s = d["stocks"]
    assert len(parts.own(s)) == 17 and len(parts.textbook(s)) == 33 and all(r["low"] < 0 for r in parts.own(s))
    near, by = between(site["paper.html"], 'id="h-old"', "<h3"), {r["id"]: r for r in s["rules"]}
    assert "Five" in near and [n["rule"] for n in s["near_misses"]] == [r["id"] for r in parts.textbook(s) if r["low"] > 0]
    for n in s["near_misses"]:
        assert f"<td>{by[n['rule']]['name']}</td>" in near and parts.pts(n["since_1990"]["gap"]) in near
        assert n["since_1990"]["gap"] > 0 > n["since_1990"]["low"]
    assert all(v["low"] < 0 for v in s["second_tests"].values()) and f"{100 * by['X4']['worst_drop']:.0f}%" in near
    better = near.split("Over the full record", 1)[1].split("also gave", 1)[0]
    for n in s["near_misses"]:
        assert (by[n["rule"]]["name"] in better) == (n["sharpe_gap"][1] > 0)


def test_selling_options_is_tested_not_called_untestable(d, site):
    s = d["stocks"]
    said, by, late = between(site["paper.html"], 'id="h-selling"', "<h3"), {r["id"]: r for r in s["rules"]}, s["after_launch"]["W1"]
    for i in ("W1", "W2", "W3", "Z3"):
        assert by[i]["per_year"] < by[i]["market_per_year"] and f"{100 * by[i]['per_year']:.1f}%" in said
    assert late["sharpe"] < late["spy_sharpe"] and f"{late['sharpe']:.2f}" in said


def test_the_rules_that_passed_as_a_complement_are_shown_failing_since_1990(d, site):
    s = d["stocks"]
    said, late = between(site["paper.html"], "Two more passed", "</p>"), s["since_1990"]
    assert late["trend"]["sharpe"] > late["trend"]["spy_sharpe"] > max(late[k]["sharpe"] for k in ("Y8", "Y10"))
    for k in ("Y8", "Y10", "trend"):
        assert f"{late[k]['sharpe']:.2f}" in said
    assert "hadn't planned" in said and "on this chart" in said
    assert [x["id"] for x in s["softeners"] if x["sharpe_gap"][1] > 0] == ["Y10"]
    low, high = next(x for x in s["softeners"] if x["id"] == "Y10")["sharpe_gap"][1:]
    assert f"+{low:.2f} to +{high:.2f}" in said and "No test of it shows a reliably better return for the risk" in site["paper.html"]


def test_strategies_judged_since_their_index_went_live_do_not_say_there_was_no_second_test(d):
    table = parts.textbook_table(d["stocks"])
    for r in parts.textbook(d["stocks"]):
        row = next(x for x in table.split("<tr>") if f"<td>{parts.esc(r['name'])}<br>" in x)
        assert (">none<" in row) == (r["id"] in ("T2", "T3", "V3", "Y11", "Z3")), r["name"]
        assert ("went live" in row) == (r["id"] in ("W1", "W2", "W3", "W4"))


def test_what_could_not_be_tested_is_listed(site):
    said = between(site["paper.html"], 'id="h-untested"', "</ul>")
    for what in ("analyst", "Judgement", "Chart patterns", "News", "expire within days", "collar"):
        assert what in said


def test_the_gamestop_claim_holds_for_the_three_best_averages(d, site):
    s = d["stocks"]
    best = sorted(parts.own(s), key=lambda r: -r["mean"])[:3]
    assert all(d["solo"][r["id"]]["stock"] == "GameStop" and d["solo"][r["id"]]["without"] < 0 for r in best)
    assert "three best averages all rest on GameStop" in site["paper.html"]


def test_rules_reliably_worse_than_the_index_are_named(d, site):
    said = re.findall(r"wholly below it: (.*?)\.", site["paper.html"])
    for rules, names in zip((parts.own(d["stocks"]), parts.textbook(d["stocks"])), said, strict=True):
        below = [r["name"] for r in rules if r["high"] < 0]
        assert below and all(n in names for n in below) and not any(r["name"] in names for r in rules if r["high"] >= 0)


def test_a_rule_called_reliably_worse_then_cant_tell_stays_there_at_the_final_bar(d, site):
    r = d["rule"]["stocks-E"]
    assert r["first"]["low"] < 0 < r["first"]["high"] and r["first"]["verdict"] == "can't tell"         # after the ETP correction
    assert r["high"] < 0 and r["looser"] == "reliably worse" and r["verdict"] == "can't tell"          # with the list fixed: below zero, within luck
    said = site["engineering.html"].replace("&quot;", '"')
    assert f"<i>{r['name']}</i> went from \"reliably worse\" to \"can't tell\", where it stays at the final bar" in said


def test_one_standard_both_ways_with_the_looser_count_beside(d, site):
    n = d["counts"]
    assert (n["cleared"], n["worse"], n["cant_tell"], n["not_judged"]) == (0, 10, 99, 9) and n["looser"]["worse"] == 30
    assert f"Judged by the range alone, as the rounds first did, {n['looser']['worse']} rules would count, not {n['worse']}." in site["paper.html"]
    assert all(r["verdict"] != "reliably worse" or (r["high"] < 0 and r["looser"] == "reliably worse") for r in d["every"]["rules"])


def test_the_community_sentence_names_exactly_the_rules_it_counts(d, site):
    rs = [r for r in d["every"]["rules"] if r["family"] == "community"]
    worse = [r["name"] for r in rs if r["verdict"] == "reliably worse"]
    below = [r["name"] for r in rs if r["verdict"] != "reliably worse" and r["high"] < 0]
    text = parts.community_text(d["every"]["rules"])
    assert text in site["paper.html"] and sorted(re.findall(r"<i>(.*?)</i>", text)) == sorted(html.escape(x) for x in worse + below)
    assert (f"{parts.WORDS[len(worse)]} reliably lost money" if worse else "None reliably lost money") in text
    assert worse == [] and below == ["Strong shares when SPY turns up"]


def test_the_sealed_rules_figures_say_they_predate_the_fixes(d, site):
    p, now = d["promising"], d["rule"]
    assert round(100 * p["O14"]["beside_index"]["mean"], 1) == 5.2 and round(100 * p["O15"]["beside_index"]["mean"], 1) == 8.3      # the plan's figures
    said = f"moved them to {100 * now['round24-O14']['mean']:.1f} and {100 * now['round24-O15']['mean']:.1f}, as the table of every rule shows"
    assert said in site["paper.html"] and said.startswith("moved them to 6.3 and 8.6")


def test_every_share_rule_shows_its_yearly_growth_beside_the_index(d, site):
    s = d["stocks"]
    tables = parts.stocks_table(s), parts.textbook_table(s)
    assert all(x in site["paper.html"] for x in tables)
    for r in s["rules"]:
        row = next(x for x in "".join(tables).split("<tr>") if f"<td>{parts.esc(r['name'])}<br>" in x)
        assert f">{100 * r['per_year']:.1f}% / {100 * r['market_per_year']:.1f}%</td>" in row


def test_the_rules_that_outgrew_the_index_are_named_and_a_tie_is_called_a_tie(d, site):
    s = d["stocks"]
    said = between(site["paper.html"], "An average isn't growth", "</p>")
    rest = said.split("grew faster than their index:", 1)[1]
    if "about level" in rest:
        faster, level = rest.split("about level", 1)
        level = faster.rsplit(". ", 1)[1] + level.split(". ", 1)[0]
        faster = faster.rsplit(". ", 1)[0]
    else:                                                       # with the list fixed, no rule is within a quarter point
        faster, level = rest.split(". ", 1)[0], ""
    lead = {r["id"]: r["per_year"] - r["market_per_year"] for r in parts.own(s)}
    for r in parts.own(s):
        name = f"<i>{parts.esc(r['name'])}</i>"
        assert (name in faster) == (lead[r["id"]] > 0.0025), r["name"]
        assert (name in level) == (abs(lead[r["id"]]) <= 0.0025), r["name"]
    j = next(r for r in s["rules"] if r["id"] == "J")
    assert j["mean"] > 0 > lead["J"] and parts.pts(j["mean"]) in said


# the second program's figures, in docs/QA.md

def qa_rows(text: str) -> list[list[str]]:
    return [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|")][2:]


def test_the_verification_table_has_a_recomputed_figure_for_every_share_rule(d):
    rows = {r[0]: r[1:3] for r in qa_rows((ROOT / "docs" / "QA.md").read_text(encoding="utf-8").split("**Growth.**", 1)[0])}
    for r in d["stocks"]["rules"]:                              # checked before the list fixes: the figures published then
        published, again = (float(x.replace("−", "-")) for x in rows[r["name"]])
        assert abs(published - 100 * r.get("first", r)["mean"]) < 0.0051 and abs(published - again) < 0.3, r["name"]


def test_the_recomputed_growth_figures_are_listed_and_close(d):
    rows = qa_rows(between((ROOT / "docs" / "QA.md").read_text(encoding="utf-8"), "**Growth.**", "**What"))
    by = {r["name"]: r.get("first", r) for r in d["stocks"]["rules"]}       # checked before the list fixes
    assert len(rows) == 5 + 33
    for name, rule, rule_again, market, market_again in rows:
        assert float(rule) == round(100 * by[name]["per_year"], 2) and float(market) == round(100 * by[name]["market_per_year"], 2)
        assert abs(float(rule) - float(rule_again)) <= 0.15 and abs(float(market) - float(market_again)) <= 0.15


def test_the_sources_name_the_option_quotes_and_their_licence():
    sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
    assert "post-no-preference/options" in sources and "CC BY-SA 4.0" in sources


def test_the_readme_says_what_the_results_say(d):
    said, n = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split()), d["counts"]
    assert f"**{n['rules']} rules. None cleared the bar" in said and n["cleared"] == 0
    assert f"{n['worse']} were reliably worse, {n['cant_tell']} can't be told from luck and {n['not_judged']} couldn't be judged" in said
    assert f"{d['claims']['claims']} edges that people say in public" in said


def test_the_luck_tests_measured_kindness_is_in_the_limits(d, site):
    c = d["calib"]
    assert c["47"]["histories"] == 20000 and c["47"]["range_above_both"] > 0.025 and c["47"]["final"]["times"] > c["84"]["final"]["times"] > 1
    said = (f"Of 20,000 invented worthless 47-month histories, {100 * c['47']['range_above_both']:.1f}% had both ranges above zero, not 2.5%, "
            f"and about {c['47']['final']['times']:.0f} times too many passed the final bar ({c['84']['final']['times']:.0f} times at 84 months)")
    assert said in site["paper.html"]


def test_related_work_cites_each_paper_once_with_its_doi(site):
    said = between(site["paper.html"], 'id="h-related"', 'id="h-limits"')
    refs = site["paper.html"].split('id="h-references"', 1)[1]
    for who, doi in (("McLean and Pontiff", "10.1111/jofi.12365"), ("Harvey, Liu and Zhu", "10.1093/rfs/hhv059"),
                     ("Sullivan, Timmermann and White", "10.1111/0022-1082.00163"), ("Bailey and López de Prado", "10.3905/jpm.2014.40.5.094"),
                     ("Hou, Xue and Zhang", "10.1093/rfs/hhy131"), ("Chen and Zimmermann", "10.1561/104.00000112"),
                     ("Jensen, Kelly and Pedersen", "10.1111/jofi.13249"), ("Moskowitz, Ooi and Pedersen", "10.1016/j.jfineco.2011.11.003"),
                     ("Faber", "10.3905/jwm.2007.674809"), ("Lakonishok and Smidt", "10.1093/rfs/1.4.403"), ("McConnell and Xu", "10.2469/faj.v64.n2.11")):
        assert who.split(",")[0].split(" and ")[0] in said, who
        assert f"https://doi.org/{doi}" in refs and site["paper.html"].count(f"https://doi.org/{doi}") == 1, who


def test_how_the_bots_options_were_priced_lives_on_the_engineering_page(site):
    assert 'id="h-pricing"' in site["engineering.html"] and "<table" in between(site["engineering.html"], 'id="h-pricing"', 'id="h-wrong"')
    assert 'href="engineering.html#h-pricing"' in site["paper.html"] and "$2.3" in site["engineering.html"]


def test_the_factor_leads_are_shown_as_exploratory_and_marked_until_checked(d, site):
    every = d["every"]
    said = between(site["paper.html"], 'id="h-factors"', 'id="h-untested"')
    assert "exploratory" in said and "outside the verdicts" in said and "They aren't wins" in said
    assert ("haven't yet been recomputed by a second program" in said) == (not every["factors"]["checked"])
    assert ("A second program recomputed these figures" in said) == bool(every["factors"]["checked"])
    for r in parts.factor_leads(every):
        assert parts.esc(r["name"]) in said
        for m, _ in parts.MODELS:
            f = r["factors"][m]
            assert f"{100 * f['alpha']:+.1f}, t {f['t']:.1f}".replace("-", "−") in said
    assert said.count("clears, but not with the regressions counted") == sum(
        r["factors"][m]["verdict"] == "cleared" != r["factors"][m]["wide_verdict"] for r in parts.factor_leads(every) for m, _ in parts.MODELS)
    share = every["factors"]["turn_of_month_in_market"]["share"]
    assert f"In cash on {100 * (1 - share):.0f}% of days" in said and "borrowing" in said and "month-end artefact" in said
    assert "None cleared it" in site["paper.html"]
