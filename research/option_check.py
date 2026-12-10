"""Does the Black-Scholes model flatter S3? Price its Feb-Dec 2024 trades with REAL option prices from Alpaca.

    .venv\\Scripts\\python scripts\\option_check.py

Read-only market data. 2024 was already used for validation, so this spends no sealed data. For each S3
trade: the call nearest the money, expiring on the Friday nearest 30 days out, priced at 15:55 on the entry
and exit days from Alpaca's 1-minute option bars (last trade price, no bid-ask). Compares the real price
change with the model's for the same strike and expiry.
"""
import argparse
import json
import sys
import urllib.parse
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import alpaca_history as ah  # noqa: E402
import daily_history as dh  # noqa: E402
import research2 as r2  # noqa: E402
from optbot.config import NY  # noqa: E402
from optbot.market_calendar import session  # noqa: E402

URL = "https://data.alpaca.markets/v1beta1/options/bars"
FIRST = date(2024, 2, 15)


def friday_near(d: date) -> date:
    """The Friday closest to d (ties go later)."""
    back, ahead = (d.weekday() - 4) % 7, (4 - d.weekday()) % 7
    return d + timedelta(days=ahead) if ahead <= back else d - timedelta(days=back)


def occ(expiry: date, kind: str, strike: float) -> str:
    return f"QQQ{expiry:%y%m%d}{kind[0].upper()}{round(strike * 1000):08d}"


def price_at_1555(symbol: str, day: date, keys) -> float | None:
    cutoff = session(day)[1] - timedelta(minutes=5)
    q = {"symbols": symbol, "timeframe": "1Min", "start": f"{day}T12:00:00Z", "end": f"{day + timedelta(days=1)}T02:00:00Z",
         "limit": 10000}
    status, body = ah._http_get(f"{URL}?{urllib.parse.urlencode(q)}",
                                {"APCA-API-KEY-ID": keys[0], "APCA-API-SECRET-KEY": keys[1]})
    if status != 200:
        raise SystemExit(f"Alpaca options error {status}: {json.dumps(body)[:200]}")
    bars = [b for b in (body.get("bars") or {}).get(symbol, [])
            if datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY) + timedelta(minutes=1) <= cutoff]
    return bars[-1]["c"] if bars else None


def puts_check(keys) -> None:
    """Round 4's pricing gate: model put-spread credit (one VXN for both legs) against real 2024 last trades."""
    import research4 as r4
    vxn, irx, divs = dh.load_series("VXN"), dh.load_series("IRX"), dh.dividends("QQQ")
    rows = r2.daily(r2.load(date(2024, 1, 1), date(2024, 12, 31)))
    for rule, (d_s, d_l) in r4.RULES.items():
        out = []
        for i, j in r4.schedule(rows):
            a, exp = rows[i], rows[j]["day"]
            if a["day"] < FIRST:
                continue
            t = (exp - a["day"]).days / 365
            v, r, q = vxn[a["day"]] / 100, irx[a["day"]] / 100, dh.trailing_yield(divs, a["day"], a["p"])
            ks, kl = r4.strikes(a["p"], t, v, r, q, d_s, d_l)
            real = [price_at_1555(occ(exp, "put", k), a["day"], keys) for k in (ks, kl)]
            if None in real:
                print(f"  {rule} {a['day']} {ks:.0f}/{kl:.0f}: no trade price, skipped")
                continue
            model = [r2.bs_price("put", a["p"], k, t, v, r=r, q=q) for k in (ks, kl)]
            out.append({"real": (real[0] - real[1]) * 100, "model": (model[0] - model[1]) * 100})
            print(f"  {rule} {a['day']} -> {exp} {ks:.0f}/{kl:.0f}: real credit ${out[-1]['real']:.0f}, "
                  f"model ${out[-1]['model']:.0f}")
        real_avg, model_avg = mean(t["real"] for t in out), mean(t["model"] for t in out)
        gap = model_avg / real_avg - 1
        print(f"{rule}: {len(out)} spreads. Average credit real ${real_avg:.0f}, model ${model_avg:.0f} "
              f"({gap:+.0%}) -> {'FAIL: model flatters the seller, stop' if gap > 0.10 else 'PASS'}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vol", choices=("realised", "vxn"), default="realised",
                    help="realised: round 2's stand-in fixed at entry; vxn: that day's VXN, plus T-bill rate and dividends")
    ap.add_argument("--puts", action="store_true", help="round 4's put-spread pricing check instead")
    args = ap.parse_args()
    if args.puts:
        return puts_check(ah.load_keys())
    vxn_mode = args.vol == "vxn"
    if vxn_mode:
        vxn, irx, divs = dh.load_series("VXN"), dh.load_series("IRX"), dh.dividends("QQQ")
    keys = ah.load_keys()
    rows = r2.daily(r2.load(date(2022, 1, 1), date(2024, 12, 31)))
    pairs = [(i, j) for i, j in r2.swing_pairs(rows, "S3") if rows[i]["day"] >= FIRST and i >= 21]
    out = []
    for i, j in pairs:
        a, b = rows[i], rows[j]
        exp, k = friday_near(a["day"] + timedelta(days=30)), float(round(a["p"]))
        sym = occ(exp, "call", k)
        p_in, p_out = price_at_1555(sym, a["day"], keys), price_at_1555(sym, b["day"], keys)
        if p_in is None or p_out is None:
            print(f"  {a['day']} {sym}: no trade price, skipped")
            continue
        t_in, t_out = (exp - a["day"]).days / 365, (exp - b["day"]).days / 365
        if vxn_mode:
            m_in, m_out = (r2.bs_price("call", x["p"], k, t, vxn[x["day"]] / 100, r=irx[x["day"]] / 100,
                                       q=dh.trailing_yield(divs, x["day"], x["p"]))
                           for x, t in ((a, t_in), (b, t_out)))
        else:
            vol = r2.implied_vol([r["close"] for r in rows[i - 21:i]])
            m_in, m_out = r2.bs_price("call", a["p"], k, t_in, vol), r2.bs_price("call", b["p"], k, t_out, vol)
        out.append({"day": a["day"], "real": (p_out - p_in) * 100, "model": (m_out - m_in) * 100,
                    "prem_real": p_in * 100, "prem_model": m_in * 100})
        print(f"  {a['day']} -> {b['day']} {sym}: real {p_in:.2f}->{p_out:.2f} ({out[-1]['real']:+.0f}) "
              f"model {m_in:.2f}->{m_out:.2f} ({out[-1]['model']:+.0f})")
    print(f"\n{len(out)} trades priced. Average change per contract: real ${mean(t['real'] for t in out):+.0f}, "
          f"model ${mean(t['model'] for t in out):+.0f}")
    print(f"Average premium: real ${mean(t['prem_real'] for t in out):,.0f}, model ${mean(t['prem_model'] for t in out):,.0f}")
    print(f"Real total ${sum(t['real'] for t in out):+,.0f} vs model ${sum(t['model'] for t in out):+,.0f} "
          f"(before spread); trades where real beat model: {sum(t['real'] > t['model'] for t in out)}/{len(out)}")
    kinder = mean(t["model"] - t["real"] for t in out)
    print(f"Model kinder than real by ${kinder:+.1f} a trade "
          f"-> {'PASS (within $15)' if kinder <= 15 else 'FAIL: round 3 stops here'}")


if __name__ == "__main__":
    main()
