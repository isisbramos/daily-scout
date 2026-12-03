"""Fontes de lançamento de produto (01/12/2026): claude_blog, google_ai_blog,
figma_releases, notion_releases. HTTP mockado, sem rede."""

import json
import os
import time
from unittest.mock import patch

import pytest

from sources.base import SourceRegistry
import sources.rss_generic  # noqa: F401  (registra as fontes)
from tests.test_sources import MockEntry, make_feed

RELEASE_SOURCES = {
    "claude_blog": "Claude Blog",
    "google_ai_blog": "Google AI Blog",
    "figma_releases": "Figma Release Notes",
    "notion_releases": "Notion Releases",
}
CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources_config.json")


@pytest.mark.parametrize("sid,label", RELEASE_SOURCES.items())
def test_fonte_registrada_e_busca_do_feed(sid, label):
    entry = MockEntry(title="Novo recurso", link="https://example.com/x",
                      published_parsed=time.gmtime(), tags=[])
    with patch("sources.rss_generic.fetch_feed", return_value=make_feed([entry])):
        source = SourceRegistry._source_classes[sid]({"limit": 5})
        items = source.fetch()
    assert items[0].source_id == sid
    assert items[0].source_label == label


@pytest.mark.parametrize("sid", RELEASE_SOURCES)
def test_feed_quebrado_devolve_vazio(sid):
    from unittest.mock import MagicMock
    broken = MagicMock()
    broken.bozo = True
    broken.entries = []
    with patch("sources.rss_generic.fetch_feed", return_value=broken):
        assert SourceRegistry._source_classes[sid]({}).fetch() == []


def test_config_tem_as_fontes_com_feed():
    cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))["sources"]
    for sid in RELEASE_SOURCES:
        assert cfg[sid]["enabled"] is True
        assert cfg[sid]["rss_url"].startswith("https://")
        assert cfg[sid]["recency_hours"] >= 72 or sid == "figma_releases"


def test_blogs_oficiais_acima_de_hn_nao_e_regra_mas_nao_ficam_abaixo_do_resto():
    """Trava de regressão do ajuste de 01/12: blogs oficiais de ferramentas em 1,2."""
    cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))["sources"]
    for sid in ("anthropic_blog", "openai_blog", "github_blog", "claude_blog"):
        assert cfg[sid]["weight"] == 1.2
