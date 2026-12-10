"""The Alpaca history importer, with HTTP replaced by a fake. Nothing here connects."""
import importlib.util
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from optbot import market_calendar
from optbot.config import NY

spec = importlib.util.spec_from_file_location(
    "alpaca_history", Path(__file__).resolve().parents[1] / "scripts" / "alpaca_history.py")
ah = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ah)

KEYS = ("key-id", "secret")


def raw(utc: str, price: float = 400.0) -> dict:
    return {"t": utc, "o": price, "h": price + 0.1, "l": price - 0.1, "c": price, "v": 100, "n": 5, "vw": price}


class FakeGet:
    """Scripted replies: a list of (status, body) returned in order; records every request."""
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, url, headers):
        self.calls.append((url, headers))
        return self.replies.pop(0)


def test_fetch_follows_pages_and_asks_for_the_full_feed():
    get = FakeGet([(200, {"bars": {"QQQ": [raw("2024-01-02T14:30:00Z")]}, "next_page_token": "p2"}),
                   (200, {"bars": {"QQQ": [raw("2024-01-02T14:31:00Z")]}, "next_page_token": None})])
    bars, feed = ah.fetch_month(2024, 1, KEYS, get=get, sleep=lambda s: None)
    assert [b["t"] for b in bars] == ["2024-01-02T14:30:00Z", "2024-01-02T14:31:00Z"] and feed == "sip"
    url, headers = get.calls[0]
    for part in ("symbols=QQQ", "timeframe=1Min", "adjustment=raw", "feed=sip", "start=2024-01-01", "end=2024-02-01"):
        assert part in url
    assert headers == {"APCA-API-KEY-ID": "key-id", "APCA-API-SECRET-KEY": "secret"}
    assert "page_token=p2" in get.calls[1][0]


def test_full_feed_refused_falls_back_to_iex():
    get = FakeGet([(403, {"message": "subscription does not permit querying recent SIP data"}),
                   (200, {"bars": {"QQQ": [raw("2024-01-02T14:30:00Z")]}, "next_page_token": None})])
    bars, feed = ah.fetch_month(2024, 1, KEYS, get=get, sleep=lambda s: None)
    assert feed == "iex" and "feed=iex" in get.calls[1][0] and len(bars) == 1


def test_rate_limit_waits_and_retries():
    waits = []
    get = FakeGet([(429, {}), (200, {"bars": {"QQQ": []}, "next_page_token": None})])
    assert ah.fetch_month(2024, 1, KEYS, get=get, sleep=waits.append) == ([], "sip")
    assert waits == [ah.RATE_LIMIT_WAIT_S]


def test_bad_keys_stop_with_a_clear_message():
    with pytest.raises(SystemExit, match="keys"):
        ah.fetch_month(2024, 1, KEYS, get=FakeGet([(401, {"message": "unauthorized"})]), sleep=lambda s: None)


def test_parse_keeps_regular_hours_in_new_york_time():
    # 14:29Z = 9:29 ET (pre-market), 14:30Z = 9:30, 20:59Z = 15:59, 21:00Z = 16:00 (after hours); January is EST
    bars = ah.parse_bars([raw("2024-01-02T14:29:00Z"), raw("2024-01-02T14:30:00Z"), raw("2024-01-02T20:59:00Z"),
                          raw("2024-01-02T21:00:00Z")])
    assert [b.t for b in bars] == [datetime(2024, 1, 2, 9, 30, tzinfo=NY), datetime(2024, 1, 2, 15, 59, tzinfo=NY)]
    assert bars[0].t.utcoffset() == timedelta(hours=-5)


def day_bars(day: date, last: str = "15:59"):
    h, m = map(int, last.split(":"))
    t, end = datetime(day.year, day.month, day.day, 9, 30, tzinfo=NY), datetime(day.year, day.month, day.day, h, m,
                                                                                  tzinfo=NY)
    out = []
    while t <= end:
        out.append(ah.Bar(t, 400, 400.1, 399.9, 400, 100))
        t += timedelta(minutes=1)
    return out


def test_calendar_inferred_from_the_data():
    # Mon 2024-11-25 .. Fri 2024-11-29: Thursday (Thanksgiving) has no bars, Friday stops at 12:59
    days = {date(2024, 11, 25): day_bars(date(2024, 11, 25)), date(2024, 11, 26): day_bars(date(2024, 11, 26)),
            date(2024, 11, 27): day_bars(date(2024, 11, 27)), date(2024, 11, 29): day_bars(date(2024, 11, 29), "12:59")}
    years = ah.infer_calendar(days)
    assert years == {"2024": {"closed": ["2024-11-28"], "early_close": {"2024-11-29": "13:00"}}}


def test_installing_never_overrides_a_published_year():
    published = market_calendar._calendar()["years"]["2026"]
    ah.install_calendar({"2026": {"closed": [], "early_close": {}}, "2015": {"closed": ["2015-12-25"],
                                                                              "early_close": {}}})
    try:
        assert market_calendar._calendar()["years"]["2026"] is published
        assert market_calendar.session(date(2015, 12, 25)) is None
        assert market_calendar.session(date(2015, 12, 28)) is not None
    finally:
        market_calendar._calendar()["years"].pop("2015")


def test_keys_come_from_credential_manager(monkeypatch):
    store = {("options-bot", "alpaca-key-id"): "id", ("options-bot", "alpaca-secret-key"): "sec"}
    monkeypatch.setattr(ah.keyring, "get_password", lambda s, k: store.get((s, k)))
    assert ah.load_keys() == ("id", "sec")
    store.clear()
    with pytest.raises(SystemExit, match="set_alpaca_keys"):
        ah.load_keys()


def test_whole_run_on_made_up_months(monkeypatch, tmp_path, capsys):
    """Two January 2024 weeks of synthetic bars through fetch, calendar, replay and scoring."""
    def fake_fetch(year, month, keys, get=None, sleep=None, feed="sip", symbol="QQQ"):
        if (year, month) != (2024, 1):
            return [], "sip"
        out = []
        for day in range(8, 20):
            d = date(2024, 1, day)
            if d.weekday() >= 5 or d == date(2024, 1, 15):          # MLK day: no bars
                continue
            drift = 0.02 if day % 2 else -0.02
            for i in range(390):
                t = datetime(2024, 1, day, 14, 30, tzinfo=timezone.utc) + timedelta(minutes=i)
                out.append(raw(t.strftime("%Y-%m-%dT%H:%M:%SZ"), 400 + drift * i))
        return out, "sip"

    monkeypatch.setattr(ah, "fetch_month", fake_fetch)
    monkeypatch.setattr(ah, "load_keys", lambda: KEYS)
    monkeypatch.setattr(ah, "CACHE", tmp_path)
    monkeypatch.setattr("sys.argv", ["alpaca_history.py", "--start", "2024-01"])
    try:
        ah.main()
    finally:
        market_calendar._calendar()["years"].pop("2024", None)
    out = capsys.readouterr().out
    assert "2024-01-09 to 2024-01-19: 8 trading days" in out and "All years" in out
    assert (tmp_path / "QQQ-2024-01.json").exists() and (tmp_path / "trades.csv").exists()
    rows = (tmp_path / "trades.csv").read_text().splitlines()
    assert rows[0] == "day,setup,exit,r_qqq,r_option_est" and len(rows) > 1


def test_other_funds_use_their_own_symbol():
    get = FakeGet([(200, {"bars": {"SPY": [raw("2024-01-02T14:30:00Z")]}, "next_page_token": None})])
    bars, _ = ah.fetch_month(2024, 1, KEYS, get=get, sleep=lambda s: None, symbol="SPY")
    assert "symbols=SPY" in get.calls[0][0] and len(bars) == 1
