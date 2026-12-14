"""Fonte tecnoblog (14/12/2026): imprensa tech BR, só a editoria de IA. HTTP mockado, sem rede."""

import json
import os
import time
from unittest.mock import MagicMock, patch

from sources.base import SourceRegistry
import sources.rss_generic  # noqa: F401  (registra as fontes)
from tests.test_sources import MockEntry, make_feed

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources_config.json")


def test_tecnoblog_registrada_e_busca_do_feed():
    entry = MockEntry(title="Meta lança o Muse no Brasil", link="https://tecnoblog.net/noticias/muse",
                      published_parsed=time.gmtime(), tags=[])
    with patch("sources.rss_generic.fetch_feed", return_value=make_feed([entry])) as fetch:
        items = SourceRegistry._source_classes["tecnoblog"]({"limit": 5}).fetch()
    assert items[0].source_id == "tecnoblog"
    assert items[0].source_label == "Tecnoblog"
    assert "tema/inteligencia-artificial" in fetch.call_args[0][0]


def test_tecnoblog_feed_quebrado_devolve_vazio():
    broken = MagicMock()
    broken.bozo = True
    broken.entries = []
    with patch("sources.rss_generic.fetch_feed", return_value=broken):
        assert SourceRegistry._source_classes["tecnoblog"]({}).fetch() == []


def test_tecnoblog_config_usa_feed_do_tema_ia_e_regiao_latam():
    """O feed geral é firehose (ofertas, tutoriais, telecom): trava contra a troca por engano."""
    cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))["sources"]["tecnoblog"]
    assert cfg["enabled"] is True
    assert cfg["rss_url"] == "https://tecnoblog.net/tema/inteligencia-artificial/feed/"
    assert cfg["region"] == "latam"
