import time

from scripts.check_feed import summarize, verdict

NOW = 1_800_000_000.0


def _entry(age_days, title="t"):
    return {"title": title, "published_parsed": time.gmtime(NOW - age_days * 86400)}


def test_feed_vivo_passa():
    s = summarize([_entry(0.5), _entry(2), _entry(10)], now=NOW)
    assert s["last_24h"] == 1 and s["last_72h"] == 2 and s["last_7d"] == 2
    assert verdict(s, 30) == []


def test_feed_parado_reprova():
    # caso meta_ai_blog antigo: mais novo de mai/2023
    s = summarize([_entry(900), _entry(950)], now=NOW)
    assert "feed parado" in verdict(s, 30)[0]


def test_feed_vazio_ou_sem_data_reprova():
    assert verdict(summarize([], now=NOW), 30) == ["feed sem itens"]
    assert "data" in verdict(summarize([{"title": "x"}], now=NOW), 30)[0]
