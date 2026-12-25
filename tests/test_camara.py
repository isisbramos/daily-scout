"""Fonte camara_noticias (25/12/2026): Agência Câmara, só notícias de IA. HTTP mockado, sem rede."""

import json
import os
import time
from unittest.mock import patch

from sources.base import SourceRegistry
import sources.rss_generic  # noqa: F401  (registra as fontes)
from sources.rss_generic import _CAMARA_KEYWORDS as K, _matches_keywords
from tests.test_sources import MockEntry, make_feed

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources_config.json")


def _entry(title, link):
    return MockEntry(title=title, link=link, published_parsed=time.gmtime(), tags=[])


def test_le_os_dois_feeds_filtra_e_tira_duplicata():
    pl = _entry("Votação do projeto da Lei Geral de Inteligência Artificial fica para fevereiro", "https://camara/1")
    outro = _entry("Comissão aprova projeto sobre custas judiciais", "https://camara/2")
    with patch("sources.rss_generic.fetch_feed", return_value=make_feed([pl, outro])) as fetch:
        items = SourceRegistry._source_classes["camara_noticias"]({}).fetch()
    assert fetch.call_count == 2                      # tema + últimas
    assert [i.url for i in items] == ["https://camara/1"]  # mesmo item nos 2 feeds entra 1 vez
    assert items[0].source_id == "camara_noticias"
    assert items[0].source_label == "Agência Câmara"


def test_filtro_so_de_ia():
    assert _matches_keywords("Comissão aprova projeto que proíbe substituir professores por inteligência artificial", K)
    assert _matches_keywords("Projeto considera ato atentatório uso de comandos ocultos para manipular IA", K)
    assert not _matches_keywords("Câmara aprova projeto do ajuste fiscal que taxa big techs", K)
    assert not _matches_keywords("Polícia Federal ganha reforço", K)  # 'ia' dentro de palavra


def test_feed_quebrado_devolve_vazio():
    from unittest.mock import MagicMock
    broken = MagicMock()
    broken.bozo = True
    broken.entries = []
    with patch("sources.rss_generic.fetch_feed", return_value=broken):
        assert SourceRegistry._source_classes["camara_noticias"]({}).fetch() == []


def test_config():
    cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))["sources"]["camara_noticias"]
    assert cfg["enabled"] is True
    assert cfg["region"] == "latam"
    assert cfg["recency_hours"] == 72
