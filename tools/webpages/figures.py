"""The numbers the pages may quote. The text says {{path|format}}, so a figure can't be typed by hand or go stale.

{{rule.stocks-J.mean|points}} is one rule's average gap, {{counts.rules}} a plain number, {{savers.taxable.Hold.median|whole}} a rounded one.
"""
import json
import re
from statistics import NormalDist, median

from harness import luck
from webpages import parts

ROOT = parts.ROOT
SELLING = ("round23-O1", "round23-O3", "round23-O4", "round23-O5", "round24-O8", "round24-O9", "round24-O10", "round24-O11", "round24-O12")  # at real bid and ask
YEARLY = "points a year against the index"
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
FORMATS = {
    "": lambda x: f"{x:,}" if isinstance(x, int) else str(x),
    "whole": lambda x: f"{x:,.0f}",
    "points": lambda x: f"{100 * x:+.1f}".replace("-", "−"),                # with its sign: +3.8
    "size": lambda x: f"{abs(100 * x):.1f}",                                # without: 3.8
    "round": lambda x: f"{abs(100 * x):.0f}",
    "pct": lambda x: f"{100 * x:.0f}%",
    "cash": lambda x: f"{100 * (1 - x):.0f}%",                             # the rest of the time: a share in the market, shown as time out of it
    "pct1": lambda x: f"{100 * x:.1f}%".replace("-", "−"),
    "risk": lambda x: f"{x:+.3f}".replace("-", "−"),                        # a share of each dollar risked
    "cents": lambda x: f"{100 * x:.1f} cents",
    "word": lambda x: WORDS[x] if x < len(WORDS) else str(x),
    "Word": lambda x: (WORDS[x] if x < len(WORDS) else str(x)).capitalize(),
    "odds": lambda x: f"{round(1 / x, -2):,.0f}",
    "two": lambda x: f"{x:.2f}",
    "year": lambda x: x[:4],
}


def load(name: str) -> dict:
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


def error_of(r: dict) -> float:
    """How uncertain a rule's average is, read back from its 95% range."""
    return (r["high"] - r["low"]) / 3.92


def could_see(rules: list[dict], tries: int) -> dict:
    """The true edge the middle rule of each kind would have needed to clear the bar eight times in ten."""
    yearly = [r for r in rules if r["unit"] == YEARLY and r["mean"] is not None]
    short = [r for r in yearly if r["family"] in ("own", "claims", "companies") and r["years"][0] >= "2016" and r["against"] == "SPY"]
    long = [r for r in yearly if r["family"] == "textbook" and r["years"][0] < "1950"]
    need = lambda rs, n: median(luck.edge_needed(error_of(r), n) for r in rs)
    return {"short": need(short, tries), "short_rules": len(short), "short_one_try": need(short, 1), "long": need(long, tries), "long_rules": len(long)}


def gather() -> dict:
    """Everything a page can look up, under short names."""
    card, stocks, every = load("scorecard.json"), load("stocks.json"), load("rules.json")
    rules, counts, claims = every["rules"], every["counts"], every["claims"]
    yearly = [r for r in rules if r["unit"] == YEARLY and r["mean"] is not None]
    said = lambda c: {"cleared": c["cleared the bar"], "worse": c["reliably worse"], "cant_tell": c["can't tell"], "not_judged": c["not judged"]}
    by = {r["key"]: r for r in rules}
    assert not any((by[k]["low"] or 0) > 0 for k in SELLING), "a way of selling options led reliably: the text says none did"
    assert every["checks"]["prices"]["over_two_percent"]["ours"] == 0, "a price gap over 2% was a fault of ours: the paper says none was"
    stricter = every["counts"]["allowed"] / 10
    above = lambda r: (1 - NormalDist().cdf(-r["mean"] / ((r["high"] - r["low"]) / 3.92)),) if r["test"]["kind"] == "per trade" else (r["test"]["above"], r["test"]["wide"]["above"])
    assert all(max(above(r)) <= stricter for r in rules if r["verdict"] == "reliably worse"), "a reliably worse rule fails a bar ten times stricter: the paper says none does"
    fixes = every["list_gaps"]["fixes"]
    assert not fixes["verdicts_changed"], "the fixes changed a verdict at the final bar: the pages say none did"
    assert [v["key"] for v in fixes["looser_changed"]] == ["stocks-C", "stocks-E", "round19-D1"], "the rules the engineering page names as changing by the range alone are others now"
    family = {f: [r for r in rules if r["family"] == f] for f in every["families"]}
    assert [r["key"] for r in parts.factor_leads(every)] == ["stocks-Y10", "stocks-X7", "round21-C15"], "the factor-adjusted leads are other rules now: the paper names these three"
    assert [r["key"] for r in parts.factor_leads(every) if any(r["factors"][m]["wide_verdict"] == "cleared" for m, _ in parts.MODELS)] == ["stocks-Y10"], \
        "with the regressions counted, the paper says only the first lead stands"
    assert every["factors"]["by_day"]["FF5+MOM"]["verdict"] == "can't tell", "the paper says C15 has no reliable lead by day"
    return {
        "card": card, "stocks": stocks, "every": every, "spreads": load("measured_spreads.json"), "demo": load("demo.json"),
        "rule": by, "gaps": every["list_gaps"], "checks": every["checks"],
        "calib": {str(x["months"]): x for x in every["checks"]["calibration"]},
        "counts": {**{k: counts[k] for k in ("rules", "reruns", "tries", "allowed")}, **said(counts), "looser": said(counts["looser"]),
                   "same_again": every["list_gaps"]["fixes"]["rerun"] - every["list_gaps"]["fixes"]["changed"], "trades": card["counts"]["trades_scored"], "selling": len(SELLING),
                   "rounds": sum(r["round"].isdigit() for r in stocks["rounds"])},
        "family": {f: {"rules": len(rs), "worse": sum(r["verdict"] == "reliably worse" for r in rs)} for f, rs in family.items()},
        "against": {"spy": sum(r["against"] == "SPY" for r in rules), "market": sum(r["against"] in ("US market", "Foreign market") for r in rules),
                    "nothing": sum(r["against"] == "no gain" for r in rules)},
        "claims": {"both": sum(r["shows_up"] not in (None, "can't say") and r["verdict"] != "not judged" for r in rules), **{k: claims[k] for k in ("claims", "checked_on_their_own_years", "showed_up")}, **said(claims), "judged": claims["claims"] - claims["not judged"]},
        "yearly": {"rules": len(yearly), "above": sum(r["low"] > 0 for r in yearly), "below": sum(r["high"] < 0 for r in yearly),
                   "cross": sum(r["low"] <= 0 <= r["high"] for r in yearly)},
        "sees": could_see(rules, counts["tries"]),
        "falls": {s["id"]: s for s in stocks["softeners"]}, "solo": {x["rule"]: x for x in stocks["one_stock"]}, "best": {x["key"]: x for x in every["without_best"]},
        "rerun": {x["id"]: x for x in stocks["reruns"]}, "story": {f"s{i}": s for i, s in enumerate(card["s3_story"], 1)},
        "factors": {**every["factors"], "leads": len(parts.factor_leads(every)), "by_rule": {x["key"]: x["factors"] for x in rules if "factors" in x}},
        "savers": every["savers"], "promising": every["promising"], "sealed": every["sealed"], "faults": stocks["faults"],
        "stale": stocks["faults"]["reports_stale"] / stocks["faults"]["reports_sampled"], "lately": stocks["calm_periods"]["SPY, 2016-2022"],
        "abroad": stocks["calm_periods"]["21 countries, 1975-1993"], "countries": stocks["countries"], "deep": stocks["deep_value"], "bounce": stocks["bounce_costs"]}


def look_up(data: dict, path: str):
    x = data
    for key in path.split("."):
        x = x[key]
    return x


def fill(text: str, data: dict) -> str:
    def one(m: re.Match) -> str:
        path, _, how = m[1].partition("|")
        return FORMATS[how](look_up(data, path))
    return re.sub(r"\{\{([^}]+)\}\}", one, text)
