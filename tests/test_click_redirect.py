"""Camada 2: página de redirect no GitHub Pages (r/index.html) e o que o pipeline manda para ela."""

import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pipeline

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "r" / "index.html").read_text(encoding="utf-8")


def _apps_script_url(html: str) -> str:
    m = re.search(r'APPS_SCRIPT_URL\s*=\s*"([^"]+)"', html)
    assert m, "APPS_SCRIPT_URL não encontrado"
    return m.group(1)


def test_redirect_usa_o_mesmo_apps_script_do_feedback():
    feedback = (ROOT / "feedback.html").read_text(encoding="utf-8")
    assert _apps_script_url(PAGE) == _apps_script_url(feedback)


def test_redirect_so_aceita_http_e_nao_espera_o_registro():
    assert "^https?:" in PAGE
    assert "sendBeacon" in PAGE and "keepalive: true" in PAGE
    assert "window.location.replace(to)" in PAGE
    assert 'name="robots" content="noindex' in PAGE


def test_pagina_le_todos_os_parametros_que_o_pipeline_manda(monkeypatch):
    monkeypatch.setattr(pipeline, "TRACK_BASE_URL", "https://assineaya.com.br/r/")
    url = pipeline.make_tracked_url("https://example.com/a?b=1", 260, "q", 2, "pm", "confirmado", "HackerNews")
    parsed = urlparse(url)
    assert f"{parsed.scheme}://{parsed.netloc}{parsed.path}" == "https://assineaya.com.br/r/"
    params = parse_qs(parsed.query)
    assert params["to"] == ["https://example.com/a?b=1"]
    for key in params:
        assert f'p.get("{key}")' in PAGE, f"r/index.html não lê o parâmetro {key}"


def test_apps_script_grava_clique_vindo_da_pagina():
    gs = (ROOT / "apps-script" / "Code.gs").read_text(encoding="utf-8")
    assert 'data.type === "click"' in gs and 'p.type === "click"' in gs
    assert "function logClick_(" in gs
