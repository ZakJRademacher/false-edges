"""Fetch the free data the research uses and check it against data/checksums.json.

    python tools/download_data.py           daily prices and volatility (Yahoo, Cboe; no account needed)
    python tools/download_data.py --all     also Alpaca minute bars (2016-2024) and the 2024 option bars;
                                            needs ALPACA_KEY_ID and ALPACA_SECRET_KEY (a free account)
    python tools/download_data.py --record  maintainer only: write the checksums from the files on disk

Raw files go to data/raw/ (git-ignored). Each file is checked in a canonical form, not byte for byte:
Yahoo's responses carry live fields (today's price, metadata) that change on every download, so the
fingerprint covers only the parsed history up to 2024-12-31. A changed history fails the check loudly.
"""
import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

import alpaca_history as ah  # noqa: E402
import daily_history as dh  # noqa: E402
import screen_putspread as sp  # noqa: E402

CHECKSUMS = ROOT / "data" / "checksums.json"
YAHOO_FUNDS, YAHOO_SERIES = ("QQQ", "SPY"), ("VXN", "IRX")
CBOE = ("VIX", "VIX3M", "VIX6M")
MINUTE_SYMBOLS = ("QQQ", "SPY", "IWM", "DIA")
MONTHS = [(y, m) for y in range(2016, 2025) for m in range(1, 13)]


def canonical(path: Path) -> bytes:
    """The part of a raw file the research reads, in a fixed text form."""
    text = path.read_text(encoding="utf-8")
    name = path.name
    if path.parent.name == "daily" and name.endswith(".json"):
        rows, divs, _ = dh.parse_yahoo(json.loads(text))
        lines = [f"{r['day']},{r['open']:.4f},{r['high']:.4f},{r['low']:.4f},{r['close']:.4f}" for r in rows]
        lines += [f"dividend,{d},{a:.6f}" for d, a in sorted(divs.items())]
    elif path.parent.name == "daily":
        lines = [f"{d},{v:.4f}" for d, v in sorted(dh.parse_cboe(text).items())]
    else:
        return json.dumps(json.loads(text), sort_keys=True, separators=(",", ":")).encode()
    return ("\n".join(lines) + "\n").encode()


def sha256(path: Path) -> str:
    return hashlib.sha256(canonical(path)).hexdigest()


def daily_files() -> list[Path]:
    names = [f"{s}.json" for s in YAHOO_FUNDS + YAHOO_SERIES] + [f"{n}.csv" for n in CBOE] + ["VXN_cboe.csv"]
    return [dh.CACHE / n for n in names]


def minute_files() -> list[Path]:
    return [ah.CACHE / f"{s}-{y}-{m:02d}.json" for s in MINUTE_SYMBOLS for y, m in MONTHS]


def fetch_daily() -> None:
    for s in YAHOO_FUNDS:
        dh.load(s)
    for n in YAHOO_SERIES + CBOE:
        dh.load_series(n)
    dh._cached("VXN_cboe.csv", dh.CBOE.format("VXN"))


def fetch_alpaca(option_names: list[str]) -> None:
    keys = ah.load_keys()
    for s in MINUTE_SYMBOLS:
        for y, m in MONTHS:
            ah.load_month(y, m, keys, date.today(), s)
        print(f"  minute bars {s}: done", flush=True)
    for name in option_names:
        symbol, d1, d2 = name.removesuffix(".json").split("_")
        sp._bars(symbol, date.fromisoformat(d1), date.fromisoformat(d2), keys)
    print(f"  option bars: {len(option_names)} files", flush=True)


def record() -> None:
    groups = {"daily": daily_files(), "minute": minute_files(),
              "options": sorted((sp.CACHE).glob("*.json"))}
    out = {"limit": dh.LIMIT.isoformat(),
           "form": "sha256 of each file's canonical form (tools/download_data.py: canonical)"}
    for g, paths in groups.items():
        missing = [p.name for p in paths if not p.exists()]
        if missing:
            raise SystemExit(f"{g}: {len(missing)} files missing, first {missing[0]}")
        out[g] = {p.name: sha256(p) for p in paths}
    CHECKSUMS.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {CHECKSUMS.relative_to(ROOT)}: " + ", ".join(f"{g} {len(out[g])}" for g in groups))


def verify(groups: list[str]) -> int:
    want = json.loads(CHECKSUMS.read_text(encoding="utf-8"))
    where = {"daily": dh.CACHE, "minute": ah.CACHE, "options": sp.CACHE}
    bad = 0
    for g in groups:
        missing = changed = 0
        for name, digest in want[g].items():
            path = where[g] / name
            if not path.exists():
                missing += 1
            elif sha256(path) != digest:
                changed += 1
                print(f"  CHANGED: {g}/{name}")
        print(f"{g}: {len(want[g]) - missing - changed} of {len(want[g])} match"
              + (f", {missing} missing" if missing else "") + (f", {changed} changed" if changed else ""))
        bad += missing + changed
    if bad:
        print("Data differs from what the published results used: review before trusting a rerun.")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="also fetch Alpaca minute and option bars")
    ap.add_argument("--record", action="store_true", help="write checksums from the files on disk")
    args = ap.parse_args()
    if args.record:
        record()
        return
    fetch_daily()
    groups = ["daily"]
    if args.all:
        fetch_alpaca(list(json.loads(CHECKSUMS.read_text(encoding="utf-8"))["options"]))
        groups += ["minute", "options"]
    sys.exit(verify(groups))


if __name__ == "__main__":
    main()
