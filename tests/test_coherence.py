"""Rec. 6 — coerência: troca do destaque registra, anota o reasoning e reescreve a introdução."""

from __future__ import annotations

import copy
import json
from types import SimpleNamespace

import coherence as co


def _content():
    return {
        "reasoning": {"main_find_rationale": "Escolhi a frota de agentes chinesa porque..."},
        "correspondent_intro": "Hoje tem uma frota de agentes de AI rastreada por pesquisadores. Analisei 302 posts de 22 fontes.",
        "main_find": {"title": "Cloudflare lança API de busca na web para agentes de AI", "body": "Corpo do novo destaque.", "bullets": []},
        "quick_finds": [{"title": "Outro achado", "signal": "s"}],
    }


OLD = {"title": "Pesquisadores rastreiam frota de agentes de AI chinesa"}


def _client(payload):
    text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    create = lambda **kw: SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


class TestNoteMainSwap:
    def test_records_swap_and_annotates_reasoning(self):
        c = _content()
        co.note_main_swap(c, OLD, "repetição de edição recente")
        assert c["main_swaps"] == [{"from": OLD["title"], "to": c["main_find"]["title"],
                                    "reason": "repetição de edição recente", "intro_refreshed": False}]
        r = c["reasoning"]["main_find_rationale"]
        assert r.startswith("[AJUSTE AUTOMÁTICO") and OLD["title"] in r and "Escolhi a frota" in r

    def test_reasoning_not_a_dict_is_ignored(self):
        c = _content()
        c["reasoning"] = "texto"
        co.note_main_swap(c, OLD, "x")
        assert c["reasoning"] == "texto" and len(c["main_swaps"]) == 1


class TestRefreshIntro:
    def test_no_swaps_does_nothing_and_never_calls_llm(self):
        c = _content()
        before = copy.deepcopy(c)

        def boom(**kw):
            raise AssertionError("não deveria chamar o LLM")
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=boom)))
        assert co.refresh_after_swaps(c, client=client) is None
        assert c == before

    def test_llm_rewrite_is_applied(self):
        c = _content()
        co.note_main_swap(c, OLD, "x")
        new = "A Cloudflare abriu busca na web para agentes. Analisei 302 posts de 22 fontes pra você não precisar garimpar tudo."
        res = co.refresh_after_swaps(c, client=_client({"correspondent_intro": new}))
        assert res["method"] == "llm" and c["correspondent_intro"] == new
        assert c["main_swaps"][0]["intro_refreshed"] is True

    def test_runs_only_once_per_swap(self):
        c = _content()
        co.note_main_swap(c, OLD, "x")
        co.refresh_after_swaps(c, client=_client({"correspondent_intro": "A Cloudflare abriu busca para agentes de AI hoje."}))
        assert co.refresh_after_swaps(c, client=_client({})) is None

    def test_llm_error_uses_deterministic_fallback(self):
        c = _content()
        co.note_main_swap(c, OLD, "x")

        def boom(**kw):
            raise RuntimeError("API fora")
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=boom)))
        res = co.refresh_after_swaps(c, client=client)
        assert res["method"] == "fallback"
        assert c["correspondent_intro"].startswith("Separei os achados de hoje")      # sem entidades
        assert "Cloudflare lança API" not in c["correspondent_intro"]             # não reconta o título
        assert "302 posts de 22 fontes" in c["correspondent_intro"]       # frase de volume preservada
        assert "frota" not in c["correspondent_intro"].lower()            # nada do destaque antigo

    def test_reply_that_mentions_old_main_is_rejected(self):
        c = _content()
        co.note_main_swap(c, OLD, "x")
        bad = "Pesquisadores rastreiam frota de agentes de AI chinesa e a Cloudflare lança busca."
        res = co.refresh_after_swaps(c, client=_client({"correspondent_intro": bad}))
        assert res["method"] == "fallback" and "Pesquisadores rastreiam" not in c["correspondent_intro"]

    def test_tone_check_rejects_hype(self):
        c = _content()
        co.note_main_swap(c, OLD, "x")
        hype = "Uma novidade revolucionária da Cloudflare para agentes de AI chegou hoje."
        res = co.refresh_after_swaps(c, tone_check=lambda t: "revolucion" in t, client=_client({"correspondent_intro": hype}))
        assert res["method"] == "fallback"

    def test_invalid_json_or_length_falls_back(self):
        for payload in ("não é json", {"correspondent_intro": "curto"}, {"correspondent_intro": "x" * 600}, {"outra": 1}):
            c = _content()
            co.note_main_swap(c, OLD, "x")
            assert co.refresh_after_swaps(c, client=_client(payload))["method"] == "fallback"


def test_fallback_names_entities_without_repeating_title():
    c = _content()
    c["main_find"]["entities"] = ["Cloudflare"]
    c["quick_finds"][0]["entities"] = ["Anthropic"]
    co.note_main_swap(c, OLD, "x")

    def boom(**kw):
        raise RuntimeError("API fora")
    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=boom)))
    co.refresh_after_swaps(c, client=client)
    intro = c["correspondent_intro"]
    assert intro.startswith("Hoje a edição passa por Cloudflare e Anthropic.")
    assert "lança API" not in intro


def test_swap_descarta_headline_que_fala_do_destaque_antigo():
    c = _content()
    c["edition_headline"] = "Frota de agentes chinesa mostra o tamanho da corrida"
    co.note_main_swap(c, OLD, "x")

    def boom(**kw):
        raise RuntimeError("API fora")
    res = co.refresh_after_swaps(c, client=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=boom))))
    assert c["edition_headline"] == ""
    assert res["headline_dropped"].startswith("Frota")


def test_swap_mantem_headline_que_nao_fala_do_antigo():
    c = _content()
    c["edition_headline"] = "Busca na web vira peça padrão para quem constrói agentes"
    co.note_main_swap(c, OLD, "x")

    def boom(**kw):
        raise RuntimeError("API fora")
    co.refresh_after_swaps(c, client=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=boom))))
    assert c["edition_headline"].startswith("Busca na web")


# ── 19/12/2026: item removido depois da curadoria + chamada reescrita ──
def _counting_client(payload):
    calls = []
    text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)

    def create(**kw):
        calls.append(kw)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))), calls


def _edition():
    c = {
        "correspondent_intro": "Separei o pacote de voz da Mistral e a identidade digital que a China vai exigir de robôs. Analisei 300 posts.",
        "edition_headline": "Voz aberta e robôs com identidade mudam o que dá para lançar",
        "main_find": {"title": "Apple apresenta PhotoPeel para separar fotos em camadas", "body": "Corpo."},
        "quick_finds": [{"title": "Mistral lança pacote de voz aberto para transcrição"},
                        {"title": "China exige identidade digital para cada robô"}],
    }
    co.snapshot_items(c)
    return c


def test_quick_find_removido_citado_dispara_reescrita():
    c = _edition()
    c["quick_finds"].pop(1)  # a trava de repetição tirou o item dos robôs
    assert co.removed_titles(c) == ["China exige identidade digital para cada robô"]
    client, calls = _counting_client({
        "correspondent_intro": "Hoje a edição junta imagem editável e voz aberta. Analisei 300 posts.",
        "edition_headline": "Imagem e voz abertas encurtam o caminho do protótipo",
    })
    res = co.refresh_after_swaps(c, client=client)
    assert len(calls) == 1 and res["reason"] == "item removido depois da curadoria"
    assert "robô" not in c["correspondent_intro"]
    assert c["edition_headline"] == "Imagem e voz abertas encurtam o caminho do protótipo"
    assert "SAÍRAM DA EDIÇÃO" in calls[0]["messages"][1]["content"]
    assert "China exige identidade digital" in calls[0]["messages"][1]["content"]


def test_nada_removido_nao_chama_llm():
    c = _edition()
    client, calls = _counting_client({})
    assert co.refresh_after_swaps(c, client=client) is None and calls == []


def test_item_removido_que_ninguem_cita_nao_chama_llm():
    c = _edition()
    c["correspondent_intro"] = "Separei três achados para quem decide produto. Analisei 300 posts."
    c["edition_headline"] = "O que muda para quem desenha produto esta semana"
    c["quick_finds"].pop(1)
    client, calls = _counting_client({})
    assert co.refresh_after_swaps(c, client=client) is None and calls == []


def test_troca_do_destaque_reescreve_a_chamada_validada():
    """Dry run de 19/12: destaque sobre criptografia trocado, chamada ainda falava dele."""
    c = _content()
    c["edition_headline"] = "A IA quebra a criptografia e a defesa ainda está no escuro"
    co.snapshot_items(c)
    co.note_main_swap(c, OLD, "repetição de edição recente")
    client, _ = _counting_client({
        "correspondent_intro": "Hoje a edição junta busca na web e o que muda para quem monta agentes.",
        "edition_headline": "Busca na web vira peça padrão para quem monta agentes",
    })
    res = co.refresh_after_swaps(c, client=client, headline_check=lambda h: None)
    assert res["method"] == "llm"
    assert c["edition_headline"] == "Busca na web vira peça padrão para quem monta agentes"


def test_chamada_nova_reprovada_cai_no_titulo_so_se_a_antiga_cita_o_que_saiu():
    c = _content()
    c["edition_headline"] = "Frota de agentes chinesa mostra o tamanho da corrida"
    co.note_main_swap(c, OLD, "x")
    client, _ = _counting_client({"correspondent_intro": "Hoje a edição junta busca na web e agentes.",
                                  "edition_headline": "A IA sai do chat"})
    res = co.refresh_after_swaps(c, client=client, headline_check=lambda h: "repete chamada")
    assert c["edition_headline"] == "" and res["headline_dropped"].startswith("Frota")
