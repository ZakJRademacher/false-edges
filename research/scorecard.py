"""One scorecard for every rule tested, each kind priced one way (read-only; nothing here trades).

    .venv\\Scripts\\python research\\scorecard.py          writes results/scorecard.json

This re-derives the published results; it tests nothing new. Each rule is scored on the period its own
round used, so no held-back data is spent and the sealed 2025-2026 block is never loaded. What changes:

- one pricing method per kind of rule (same-day: round 2's estimate with time decay; multi-day: round 3's
  VXN/VIX Black-Scholes; calendars: round 5's three-point volatility curve);
- one range for everything: mean +/- 1.96 standard errors (the pre-registered pass bars were stricter);
- every rule scored at several multiples of its assumed bid-ask cost (0 = free trading), for the cost slider.
"""
import json
import math
import sys
from datetime import date
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

import daily_history as dh  # noqa: E402
import replay  # noqa: E402
import research  # noqa: E402
import research2 as r2  # noqa: E402
import research3 as r3  # noqa: E402
import research5 as r5  # noqa: E402
from optbot import config as c  # noqa: E402
from optbot.market_calendar import session  # noqa: E402
from optbot.types import Signal  # noqa: E402

OUT = ROOT / "results" / "scorecard.json"
Z = 1.96
MULTIPLIERS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0)
SAME_DAY = (date(2016, 1, 1), date(2022, 12, 31))
LIMIT = date(2024, 12, 31)

# Measured on Robinhood 2026-12-10 (plans/research-summary-2026-12-10.md): next-day contracts $3 median
# against the $4 assumed; 30-day calls $20 median on a $1,802 premium (1.1%) against the 3% assumed.
MEASURED_SAME_DAY = 3 / 4
MEASURED_MULTI_DAY = round((20 / 1802) / r3.SPREAD, 2)

_SD = {"group": "same_day", "fund": "QQQ", "period": SAME_DAY, "pricing": "same-day estimate with time decay",
       "cost": "$4 bid-ask a contract, plus time decay (not scaled)", "measured": MEASURED_SAME_DAY}
_MD = {"group": "multi_day", "fund": "QQQ", "period": (r3.START, r3.END),
       "pricing": "Black-Scholes at that day's VXN (checked against real 2024 prices)",
       "cost": "bid-ask of 3% of the premium", "measured": MEASURED_MULTI_DAY}
_CA = {"group": "spreads", "fund": "SPY", "period": r5.PERIOD,
       "pricing": "Black-Scholes on Cboe's 1-, 3- and 6-month volatility (checked against real 2024 prices)",
       "cost": "max($5, 1.5% of the leg) per leg each way", "measured": None}

RULE_INFO = {
    "V1M": dict(_SD, group="bot", name="Morning breakout", round="v1",
                desc="The bot's first setup: trade a break of the first five minutes' range, 2:1 target"),
    "V1L": dict(_SD, group="bot", name="Late follow-through", round="v1",
                desc="The bot's second setup: a 0.25% move by 10:00 sets the last half hour's direction"),
    "M1": dict(_SD, name="First five minutes set the day", round="1",
               desc="Trade the direction of the opening five minutes, held to the close"),
    "M2": dict(_SD, name="Breakout, let winners run", round="1",
               desc="The bot's morning setup with no profit target"),
    "L1": dict(_SD, name="The day's move carries on", round="1 and 2 (I1)",
               desc="Follow any 0.25% move since yesterday's close into the last half hour"),
    "I2": dict(_SD, name="The day's move carries on, 0.5%", round="2",
               desc="The same, only after a 0.5% move"),
    "I3": dict(_SD, name="The day's move carries on, 1%", round="2",
               desc="The same, only after a 1% move"),
    "L2": dict(_SD, name="Morning and afternoon agree", round="1",
               desc="The late trade only when the last hour points the same way"),
    "R1": dict(_MD, name="Buy a sharp dip in an uptrend", round="2 (S1) and 3",
               desc="2-day RSI below 10 while above the 200-day average; sell above the 5-day average"),
    "R2": dict(_MD, name="Hold over the turn of the month", round="2 (S2) and 3",
               desc="Last two days of a month to the third of the next"),
    "R3": dict(_MD, name="Buy a weak close, sell the bounce", round="2 (S3) and 3",
               desc="Close near the day's low; sell on a strong close"),
    "R4": dict(_MD, name="Ride the long-term trend", round="3",
               desc="Hold calls while above the 10-month average"),
    "C1": dict(_CA, name="Calendar spread, every month", round="5",
               desc="Sell a 1-month put, buy a 3-month one at the same strike"),
    "C2": dict(_CA, name="Calendar spread, calm months only", round="5",
               desc="The same, only when short-term fear is below longer-term fear"),
}

NOT_SCORED = [
    {"id": "P1", "name": "Sell a put spread every month (0.30 / 0.15 delta)", "round": "4",
     "why": "Stopped at the pricing check: the model paid the seller about 25% more than real 2024 puts, "
            "about the size of the edge being tested."},
    {"id": "P2", "name": "Sell a put spread every month (0.20 / 0.10 delta)", "round": "4",
     "why": "Same pricing check; stopped with P1."},
    {"id": "X1", "name": "Sell a $1 SPY put spread after a weak close", "round": "Independent review's idea",
     "why": "Screened on real 2024 option prices: +$2.8 a trade before costs, -$17.2 after "
            "(every-day control +$1.4). 45 trades."},
]


# ---- pricing ----------------------------------------------------------------------------------------
def intraday_r(stop: float, r_qqq: float, minutes: float, price: float, k: float) -> float | None:
    """Round 2's same-day estimate with the bid-ask scaled by k. Sizing and skips stay the bot's own
    (they assume the $4 spread); time decay is not a trading cost and stays."""
    delta = min(max((c.R_TARGET - r2.SPREAD_INTRADAY) / (stop * 100), c.DELTA_MIN), c.DELTA_MAX)
    if delta * stop * 100 + r2.SPREAD_INTRADAY > c.R_MAX:
        return None
    spread = k * r2.SPREAD_INTRADAY
    decay = r2.DECAY_PER_30 * price / 600 * minutes / 30
    return (delta * r_qqq * stop * 100 - spread - decay) / (delta * stop * 100 + spread)


def swing_vxn(s_in, s_out, held, vol_in, vol_out, r_in, r_out, q_in, q_out, spread) -> dict:
    """Round 2's contract (30 days, 0.50 delta, a dollar spread) priced like round 3. 1R = premium + spread."""
    t0 = r2.DAYS_TO_EXPIRY / 365
    k = r2.strike_for_delta("call", s_in, t0, vol_in, r2.SWING_DELTA, r=r_in, q=q_in)
    prem = r2.bs_price("call", s_in, k, t0, vol_in, r=r_in, q=q_in) * 100
    value = r2.bs_price("call", s_out, k, (r2.DAYS_TO_EXPIRY - held) / 365, vol_out, r=r_out, q=q_out) * 100
    pnl = value - prem - spread
    return {"premium": prem, "pnl": pnl, "r": pnl / (prem + spread)}


def summary(rs: list[float]) -> dict:
    m = mean(rs)
    half = Z * stdev(rs) / math.sqrt(len(rs))
    return {"n": len(rs), "mean": m, "low": m - half, "high": m + half, "won": sum(r > 0 for r in rs) / len(rs)}


def _at_multipliers(per_trade: list[dict]) -> dict:
    """per_trade: [{k: r}]; returns {k: summary} with the trade count fixed at k = 1."""
    return {f"{k:g}": summary([t[k] for t in per_trade]) for k in MULTIPLIERS}


# ---- same-day rules ---------------------------------------------------------------------------------
def same_day_trades(by_day: dict) -> dict[str, list[dict]]:
    days = sorted(d for d in by_day if session(d) is not None)
    makers = {
        "M1": lambda d, b, p: research.m1(d, b), "M2": research.m2, "L1": research.l1, "L2": research.l2,
        "I2": lambda d, b, p: research.l1(d, b, p, 0.005), "I3": lambda d, b, p: research.l1(d, b, p, 0.01),
    }
    out = {name: [] for name in ("V1M", "V1L", *makers)}
    for prev, d in zip(days, days[1:]):
        if not SAME_DAY[0] <= d <= SAME_DAY[1]:
            continue
        bars, pc = by_day[d], by_day[prev][-1].c
        sigs = {name: make(d, bars, pc) for name, make in makers.items()}
        v1 = replay.replay_day(d, bars, pc)
        sigs["V1M"], sigs["V1L"] = v1.get("morning"), v1.get("late")
        for name, s in sigs.items():
            if not isinstance(s, Signal):
                continue
            _, when, r = replay.play_out(s, bars)
            mins = (when - s.at) / research.MINUTE
            per = {k: intraday_r(s.stop_distance, r, mins, s.ref_price, k) for k in MULTIPLIERS}
            if per[1.0] is not None:
                out[name].append(per)
    return out


# ---- multi-day rules (round 3) ----------------------------------------------------------------------
def round3_data(sym: str):
    rows = [dict(r, p=r["close"]) for r in dh.load(sym) if r["day"] <= r3.END]
    days = [r["day"] for r in rows]
    vol = dh.align(days, dh.load_series(r3.VOL_INDEX[sym]))[0]
    irx = dh.align(days, dh.load_series("IRX"))[0]
    return rows, vol, irx, dh.dividends(sym)


def round3_trades(sym: str, rule: str, rows, vol, irx, divs) -> list[dict]:
    out = []
    for i, j in r3.pairs(rows, rule):
        a, b = rows[i], rows[j]
        if a["day"] < r3.START or b["day"] > r3.END:
            continue
        args = (a["close"], b["close"], (b["day"] - a["day"]).days, vol[a["day"]] / 100, vol[b["day"]] / 100,
                irx[a["day"]] / 100, irx[b["day"]] / 100, dh.trailing_yield(divs, a["day"], a["close"]),
                r3.EXPIRY[rule])
        q_out = dh.trailing_yield(divs, b["day"], b["close"])
        out.append({k: r3.price_trade(*args, r3.SPREAD * k, q_out=q_out)["r"] for k in MULTIPLIERS})
    return out


# ---- calendars (round 5) ----------------------------------------------------------------------------
def round5_trades(rule: str, rows, curves, irx, divs) -> list[dict]:
    out = []
    for i, j, long_exp in r5.schedule(rows):
        a, b = rows[i], rows[j]
        if a["day"] < r5.PERIOD[0] or b["day"] > r5.PERIOD[1]:
            continue
        if not r5.takes(rule, curves[a["day"]][30], curves[a["day"]][93]):
            continue
        k = float(round(a["close"]))
        q_in, q_out = (dh.trailing_yield(divs, x["day"], x["close"]) for x in (a, b))
        short_in, long_in = r5.price_legs(a["close"], k, a["day"], [b["day"], long_exp], curves[a["day"]],
                                          irx[a["day"]] / 100, q_in)
        (long_out,) = r5.price_legs(b["close"], k, b["day"], [long_exp], curves[b["day"]], irx[b["day"]] / 100,
                                    q_out)
        out.append({m: r5.outcome(k, short_in, long_in, b["close"], long_out, m)["r"] for m in MULTIPLIERS})
    return out


# ---- the S3 story -----------------------------------------------------------------------------------
def s3_story(qqq_rows: list[dict], funds: dict[str, list[dict]], r3_qqq: list[dict]) -> list[dict]:
    """How S3 ('buy a weak close, sell the bounce') shrank at each independent check."""
    def old(rows, a, b):
        return summary([t["est"]["r"] for t in r2.swing_results(rows, "S3", a, b)])

    days = [r["day"] for r in qqq_rows]
    vxn = dh.align(days, dh.load_series("VXN"))[0]
    irx = dh.align(days, dh.load_series("IRX"))[0]
    divs = dh.dividends("QQQ")
    repriced = []
    for i, j in r2.swing_pairs(qqq_rows, "S3"):
        a, b = qqq_rows[i], qqq_rows[j]
        if not (r2.VALIDATE[0] <= a["day"] and b["day"] <= r2.VALIDATE[1]):
            continue
        t = swing_vxn(a["p"], b["p"], (b["day"] - a["day"]).days, vxn[a["day"]] / 100, vxn[b["day"]] / 100,
                      irx[a["day"]] / 100, irx[b["day"]] / 100, dh.trailing_yield(divs, a["day"], a["close"]),
                      dh.trailing_yield(divs, b["day"], b["close"]), r2.SPREAD_SWING)
        repriced.append(t["r"])
    span = (date(2016, 1, 1), LIMIT)
    return [
        dict(old(qqq_rows, *r2.SCREEN), label="First test, QQQ 2016-2022", note="first pricing model"),
        dict(old(qqq_rows, *r2.VALIDATE), label="Validation, QQQ 2023-2024", note="first pricing model"),
        dict(summary(repriced), label="Same trades, repriced", note="pricing checked against real option prices"),
        *[dict(old(rows, *span), label=f"Another fund: {f} 2016-2024", note="first pricing model")
          for f, rows in funds.items()],
        dict(_at_multipliers(r3_qqq)["1"], label="15 unseen years, QQQ 2001-2015",
             note="pricing checked against real option prices"),
    ]


def build() -> dict:
    """Every rule rescored; the dict written to results/scorecard.json."""
    by_day = r2.load(date(2016, 1, 1), LIMIT)                       # asserts nothing past 2024-12-31
    qqq_rows = r2.daily(by_day)
    per = same_day_trades(by_day)
    d3 = {s: round3_data(s) for s in ("QQQ", "SPY")}
    for rule in ("R1", "R2", "R3", "R4"):
        per[rule] = round3_trades("QQQ", rule, *d3["QQQ"])
        per[rule + "_SPY"] = round3_trades("SPY", rule, *d3["SPY"])
    rows = [r for r in dh.load("SPY") if r["day"] <= r5.PERIOD[1]]
    days = [r["day"] for r in rows]
    curves = r5.load_curves([d for d in days if d >= r5.PERIOD[0]])
    irx, divs = dh.align(days, dh.load_series("IRX"))[0], dh.dividends("SPY")
    for rule in ("C1", "C2"):
        per[rule] = round5_trades(rule, rows, curves, irx, divs)
    funds = {f: r2.daily(research.load_days(date(2016, 1, 1), LIMIT, symbol=f)) for f in ("SPY", "IWM", "DIA")}

    rules = []
    for rid, info in RULE_INFO.items():
        entry = {"id": rid, **{k: v for k, v in info.items() if k != "period"},
                 "period": [info["period"][0].isoformat(), info["period"][1].isoformat()],
                 "at": _at_multipliers(per[rid])}
        if rid + "_SPY" in per:
            entry["spy_check"] = _at_multipliers(per[rid + "_SPY"])
        rules.append(entry)
    out = {
        "generated": date.today().isoformat(), "z": Z, "multipliers": list(MULTIPLIERS),
        "rules": rules, "not_scored": NOT_SCORED,
        "s3_story": s3_story(qqq_rows, funds, per["R3"]),
        "counts": {"scored": len(rules), "not_scored": len(NOT_SCORED), "tested": len(rules) + len(NOT_SCORED),
                   "trades_scored": sum(r["at"]["1"]["n"] for r in rules),
                   "first_year": min(r["period"][0] for r in rules)[:4],
                   "last_year": max(r["period"][1] for r in rules)[:4]},
    }
    return json.loads(json.dumps(out, default=str))


def main():
    out = build()
    rules = out["rules"]
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{'rule':<5}{'n':>6}  {'k=0':>18}  {'k=1 (assumed)':>26}  {'measured':>9}")
    for r in rules:
        z0, z1 = r["at"]["0"], r["at"]["1"]
        print(f"{r['id']:<5}{z1['n']:>6}  {z0['mean']:+.3f} ({z0['low']:+.3f}..{z0['high']:+.3f})"
              f"  {z1['mean']:+.3f} ({z1['low']:+.3f}..{z1['high']:+.3f}) won {z1['won']:.0%}"
              f"  {r['measured'] if r['measured'] is not None else '-':>9}")
    print("\nS3 story:")
    for s in out["s3_story"]:
        print(f"  {s['label']:<34} n={s['n']:>4} {s['mean']:+.3f} ({s['low']:+.3f}..{s['high']:+.3f})  {s['note']}")
    print(f"\ncounts: {out['counts']}\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
