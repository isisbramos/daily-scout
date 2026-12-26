"""Casos reais reconstruídos. Manter visível o desvio entre decisão e evidência."""
import pytest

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


@pytest.mark.xfail(strict=True, reason="T2: título diferente separa a verificação da Ars", raises=AssertionError)
def test_original_titles_recover_both_origins():
    assert t.compare([t.POST, t.GUARDIAN, t.ARS])[1] is True
