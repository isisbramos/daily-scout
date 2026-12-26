"""Casos reais reconstruídos. Manter visível o desvio entre decisão e evidência."""
from dataclasses import replace

from corroboration import origins
from sources.base import SourceItem
from pipeline import check_highlight

from scripts import t2_sources as t


def test_share_and_independent_measurement():
    assert t.compare([t.POST, t.GUARDIAN]) == (True, False, 2, ("guardian",))
    assert t.rate_origins() == ("promptfoo",)


def test_same_claim_with_controlled_group():
    urls = [t.POST, t.GUARDIAN, t.ARS]
    assert t.compare(urls, aligned=True) == (True, True, 3, ("ars technica", "guardian"))
    assert t.compare(urls, aligned=True, reviewed=False) == (True, False, 3, ())


def test_reverse_order_keeps_official_article_outside_reddit_rule():
    assert t.compare([t.GUARDIAN, t.POST]) == (True, True, 2, ("guardian",))


def test_original_titles_recover_both_origins():
    urls = [t.POST, t.GUARDIAN, t.ARS]
    assert t.compare(urls, linked=False) == (True, False, 2, ("guardian",))
    assert t.compare(urls) == (True, True, 2, ("ars technica", "guardian"))
    assert t.compare(urls, reviewed=False)[1] is False


def test_scope_of_links():
    post = SourceItem("Post", t.POST, "reddit", "Reddit")
    ars = SourceItem("Outro título", t.ARS, "ars", "Ars")
    tech = SourceItem("Percentual", t.TECH, "techcrunch", "TechCrunch")
    review = t.review_for(t.REFUSAL)
    assert origins(post, review, package=[post, tech]) == ("guardian",)
    assert origins(post, replace(review, selected={}), package=[post, ars]) == ()
    assert origins(post, t.review_for(t.RATE[t.ARS].claim), package=[post, ars]) == ()
    for invalid in (t.RATE[t.ARS], replace(t.REVIEW[t.ARS], independent=False),
                    replace(t.REVIEW[t.ARS], reference=t.GUARDIAN)):
        changed = replace(review, evidence={t.REFUSAL: {**t.REVIEW, t.ARS: invalid}})
        assert origins(post, changed, package=[post, ars]) == ("guardian",)


def test_replacement_can_use_reviewed_claim():
    items = [SourceItem(name, url, channel, channel) for name, url, channel in [
        ("Original", "unverified", "reddit"), ("Compartilhamento", t.POST, "reddit"),
        ("Teste", t.ARS, "ars")]]
    content = {"main_find": {"url": "unverified", "title": "Original"},
               "quick_finds": [{"url": t.POST, "title": "Compartilhamento"}]}
    check_highlight(content, items, [], reviews=t.review_for(t.REFUSAL))
    assert content["main_find"]["url"] == t.POST
    assert content["main_swaps"][0]["from"] == "Original"


def test_report():
    assert all(r["after"] == r["expected"] for r in t.rows())
    assert t.render().count('data-loss="False"') == 4
