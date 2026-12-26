"""Fonte model_watch (26/12/2026): desligamentos e preços anunciados. HTTP mockado, sem rede."""

import json
import os
from datetime import date, datetime
from unittest.mock import patch

import pytest

import sources.model_watch as mw
from article_fetch import enrich_with_excerpts

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources_config.json")


def _table(*rows):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


OPENAI = _table(
    ["Shutdown date", "Affected model", "Status", "Recommended replacement", "Notice date"],
    ["Jan 14, 2027", "<code>gpt-4o</code> , <code>gpt-4o-2024-08-06</code>", "Deprecated", "gpt-6-luna", "Oct 14, 2026"],
    ["Jan 14, 2027", "gpt-4.1", "Deprecated", "gpt-6-luna", "Oct 14, 2026"],
    ["Jun 1, 2027", "gpt-live-1", "Deprecated", "gpt-live-1.1", "Dec 1, 2026"],
)
ANTHROPIC = _table(
    ["API model name", "Current state", "Deprecated", "Tentative retirement date"],
    ["claude-opus-5-6", "Active", "N/A", "Not sooner than January 14, 2027"],
    ["claude-opus-4-5-20251101", "Deprecated", "November 23, 2026", "January 22, 2027"],
) + _table(
    ["Retirement date", "Deprecated model", "Recommended replacement"],
    ["January 22, 2027", "claude-opus-4-5-20251101", "claude-opus-5-6"],
)
GOOGLE = _table(
    ["Model", "Release date", "Shutdown date", "Recommended replacement"],
    ["`gemini-helium`", "December 18, 2026", "No shutdown date announced", ""],
    ["`gemini-3.1-flash-tts-preview`", "February 26, 2026", "January 30, 2027", "`gemini-3.8-flash-tts`"],
).replace("<", "&lt;").replace(">", "&gt;")
PRICES = "\n## Gemini Helium {#h}\n" + _table(["Input price", "Free", "$1.50"]) + \
    "\n## Gemini 3.8 Flash {#g}\n" + _table(
        ["Input price", "Free", "$0.75 through December 31, 2026. $1.50 starting January 1, 2027."],
        ["Output price", "Free", "$3.75 through December 31, 2026. $7.50 starting January 1, 2027."],
    ) + _table(["Input price", "Free", "$0.375 through December 31, 2026. $0.75 starting January 1, 2027."])


def _fetch_on(day, broken=()):
    pages = {
        mw.SHUTDOWN_PAGES["OpenAI"]: OPENAI, mw.SHUTDOWN_PAGES["Anthropic"]: ANTHROPIC,
        mw.SHUTDOWN_PAGES["Google"]: GOOGLE, mw.PRICE_PAGES["Google"]: PRICES,
    }

    class _Resp:
        def __init__(self, text):
            self.text = text

        def raise_for_status(self):
            pass

    def get(url, **_):
        if url in broken:
            raise ConnectionError("fora do ar")
        return _Resp(pages[url])

    class _Now(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(day.year, day.month, day.day, 7, 55, tzinfo=tz)

    with patch.object(mw.requests, "get", side_effect=get), patch.object(mw, "datetime", _Now):
        return mw.ModelWatchSource({}).fetch()


def test_marco_de_14_dias_agrupa_modelos_do_mesmo_dia():
    [item] = _fetch_on(date(2026, 12, 31))[:1]
    assert item.title == "OpenAI desliga gpt-4o e gpt-4.1 da API em 14/01/2027 (faltam 14 dias)"
    assert "gpt-6-luna" in item.extra["summary"]
    assert item.url.endswith("?shutdown=2027-01-14")


def test_dia_sem_marco_nao_gera_item():
    assert _fetch_on(date(2026, 12, 26)) == []


def test_aviso_novo_entra_mesmo_com_data_distante():
    titles = [i.title for i in _fetch_on(date(2026, 12, 2))]
    assert any(t.startswith("OpenAI desliga gpt-live-1") for t in titles)
    assert _fetch_on(date(2026, 12, 3)) == []  # só uma vez, no dia seguinte ao aviso


def test_recurso_que_nao_e_modelo_sai_sem_da_api():
    page = OPENAI.replace("gpt-4.1<", "Self-serve fine-tuning API and dashboard<")
    source = mw.ModelWatchSource({})
    [item] = source._shutdown_items("OpenAI", "u", mw.parse_shutdowns(page), date(2026, 12, 31))
    assert "da API" not in item.title


def test_data_minima_da_anthropic_nao_e_desligamento():
    parsed = mw.parse_shutdowns(ANTHROPIC)
    assert list(parsed) == ["claude-opus-4-5"]
    assert parsed["claude-opus-4-5"]["replacement"] == "claude-opus-5-6"


def test_google_escapado_e_lido():
    titles = [i.title for i in _fetch_on(date(2026, 12, 31))]
    assert "Google desliga gemini-3.1-flash-tts-preview da API em 30/01/2027 (faltam 30 dias)" in titles


def test_preco_com_data_marcada_usa_o_plano_padrao():
    [item] = _fetch_on(date(2026, 12, 29))
    assert item.title == "Google muda o preço de Gemini 3.8 Flash em 01/01/2027 (faltam 3 dias)"
    assert "entrada de US$ 0,75 para US$ 1,50, saída de US$ 3,75 para US$ 7,50" in item.extra["summary"]


def test_pagina_fora_do_ar_nao_derruba_as_outras(caplog):
    items = _fetch_on(date(2026, 12, 31), broken={mw.SHUTDOWN_PAGES["OpenAI"]})
    assert [i.title.split()[0] for i in items] == ["Google"]
    assert "OpenAI: falha" in caplog.text


@pytest.mark.parametrize("page", ["<html></html>", _table(["a", "b"], ["1", "2"])])
def test_pagina_com_formato_novo_avisa_no_log(page, caplog):
    source = mw.ModelWatchSource({})
    with patch.object(mw, "_fetch_page", return_value=page):
        assert source._guarded("OpenAI", "u", mw.parse_shutdowns, source._shutdown_items, date(2026, 12, 31)) == []
    assert "sem tabela reconhecida" in caplog.text


def test_item_nao_busca_trecho_da_pagina():
    items = _fetch_on(date(2026, 12, 29))
    assert enrich_with_excerpts(items, {"enabled": True})["skipped"] == 1


def test_config():
    cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))
    assert cfg["sources"]["model_watch"]["enabled"] is True
    assert "model_watch" not in cfg["launches"]["sources"]
