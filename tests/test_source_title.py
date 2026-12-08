"""Título original da peça na linha do link (ed. 260: o leitor não reconheceu o artigo no link)."""

from sources.base import SourceItem
from pipeline import attach_source_titles, render_email, SOURCE_TITLE_MAX_CHARS


def _item(title, url):
    return SourceItem(title=title, url=url, source_id="hackernews", source_label="HackerNews")


def _content():
    return {
        "correspondent_intro": "Recorte do dia.",
        "main_find": {
            "title": "Guia cataloga os vícios visuais de interfaces geradas por LLM",
            "body": "Corpo.", "bullets": [], "url": "https://example.com/llm-ui-smells/",
            "display_url": "example.com/llm-ui-smells", "source": "HackerNews",
        },
        "quick_finds": [
            {"title": "Outro", "signal": "s", "url": "https://other.com/x",
             "display_url": "other.com/x", "source": "TechCrunch"},
        ],
        "radar": [
            {"title": "Radar", "why_watch": "w", "url": "https://radar.com/y",
             "display_url": "radar.com/y", "source": "Lobsters"},
        ],
    }


def test_main_find_ganha_titulo_original_ignorando_barra_final():
    content = _content()
    items = {"https://example.com/llm-ui-smells": _item("LLM UI smells", "https://example.com/llm-ui-smells")}
    assert attach_source_titles(content, items) == 1
    assert content["main_find"]["source_title"] == "LLM UI smells"
    assert "source_title" not in content["quick_finds"][0]


def test_quick_find_e_radar_tambem_recebem():
    content = _content()
    items = {
        "https://other.com/x": _item("Original quick", "https://other.com/x"),
        "https://radar.com/y": _item("Original radar", "https://radar.com/y"),
    }
    assert attach_source_titles(content, items) == 2
    assert content["quick_finds"][0]["source_title"] == "Original quick"
    assert content["radar"][0]["source_title"] == "Original radar"


def test_titulo_longo_e_cortado():
    content = _content()
    long_title = "A" * 200
    items = {"https://example.com/llm-ui-smells/": _item(long_title, "https://example.com/llm-ui-smells/")}
    attach_source_titles(content, items)
    t = content["main_find"]["source_title"]
    assert len(t) == SOURCE_TITLE_MAX_CHARS and t.endswith("…")


def test_sem_input_nao_muda_nada():
    content = _content()
    assert attach_source_titles(content, None) == 0
    assert "source_title" not in content["main_find"]


def test_email_mostra_titulo_original_no_link():
    content = _content()
    items = {"https://example.com/llm-ui-smells": _item("LLM UI smells & friends", "https://example.com/llm-ui-smells")}
    attach_source_titles(content, items)
    html = render_email(content, 300, 40, ["hackernews"], "1s")
    flat = " ".join(html.split())
    assert "LLM UI smells &amp; friends</span>" in flat
    assert "HackerNews &middot; example.com" in flat
    # item sem título original vira "Ler em <domínio>"
    assert "Ler em other.com</span>" in flat
