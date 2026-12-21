"""Memória da chamada (19/12/2026): a curadoria vê as chamadas recentes e o código
descarta a chamada que repete uma expressão de uma delas."""

import json

import memory_store
from memory_store import (
    format_memory_block,
    headline_expressions,
    load_recent_headlines,
    repeated_headline_expression,
)
from pipeline import build_subject, headline_problem

# Chamadas reais (archive/editions.json) que motivaram a trava.
PREV = [
    {"edition": "263", "headline": "A IA sai do chat e vira camada de trabalho em equipe"},
    {"edition": "264", "headline": "Agentes saem do chat e ganham app, canvas e contrato próprio"},
    {"edition": "270", "headline": "Figma leva o agente de design para dentro do Slack"},
]


def _content(headline, title="Claude passa a permitir retenção zero de dados para clientes de empresas"):
    return {"edition_headline": headline, "main_find": {"title": title, "source": "claude_blog"}, "quick_finds": []}


class TestExpressions:
    def test_verb_forms_and_articles_collapse(self):
        assert ("sai", "chat") in headline_expressions("Agentes saem do chat")
        assert ("sai", "chat") in headline_expressions("A IA sai do chat")

    def test_subject_words_are_not_expressions(self):
        # "agentes de IA" e "modelos abertos" são o assunto da AYA, podem voltar.
        assert headline_expressions("Agentes de IA") == set()
        assert headline_expressions("Modelos abertos") == {("modelo", "aberto")} - {("modelo", "aberto")}


class TestRepeatedExpression:
    def test_ed_271_is_caught(self):
        reason = repeated_headline_expression("A IA sai do chat e entra no atendimento, no código e no contrato", PREV)
        assert reason and "sai chat" in reason and "ed.264" in reason

    def test_fresh_angle_passes(self):
        assert repeated_headline_expression("Privacidade de dados vira cláusula de contrato com IA", PREV) is None

    def test_same_topic_different_words_passes(self):
        # O assunto (agentes no Slack e no Figma) pode voltar; a fórmula de abertura, não.
        assert repeated_headline_expression("O Slack e o Figma ganham agentes de IA", PREV) is None

    def test_movement_formula_is_caught_with_new_words(self):
        # Ed. 273 x 271 (21/12): mesma fórmula, nenhum par de palavras igual.
        prev = [{"edition": "271", "headline": "A IA sai do chat e entra no atendimento, no código e no contrato"}]
        reason = repeated_headline_expression("A IA entra na auditoria, no código e na pesquisa — e cobra regras", prev)
        assert reason and "ed.271" in reason
        assert repeated_headline_expression("Agentes de IA chegam ao Slack e ao Figma", PREV)

    def test_movement_formula_only_at_the_start(self):
        # Quem "vira" aqui é a confiança, não a IA.
        assert repeated_headline_expression("Confiança no fornecedor de IA vira o tema do dia", PREV) is None

    def test_verb_infinitive_and_plural_collapse(self):
        prev = [{"edition": "259", "headline": "Plataformas começam a cobrar regras"}]
        assert "ed.259" in repeated_headline_expression("A conta chega e cobra regras", prev)
        assert ("cobra", "regra") in headline_expressions("e cobra regras")
        assert ("cobra", "regra") in headline_expressions("começam a cobrar regras")

    def test_no_history_passes(self):
        assert repeated_headline_expression("A IA sai do chat", []) is None

    def test_history_rate_stays_low(self):
        """Edições 180–274: só a fórmula repetida e expressões repetidas de verdade (21/12:
        253, 256, 259 e 273 entram pela fórmula "IA/agentes + entra/sai/vira/chega")."""
        with open(memory_store.ARCHIVE_PATH, encoding="utf-8") as f:
            eds = sorted(json.load(f)["editions"], key=lambda e: e["num"])
        eds = [e for e in eds if 180 <= e["num"] <= 274]
        flagged = []
        for i, e in enumerate(eds):
            prev = [{"edition": p["num"], "headline": p["title"]} for p in eds[max(0, i - 14):i]]
            if repeated_headline_expression(e["title"], prev):
                flagged.append(e["num"])
        assert flagged == [253, 256, 259, 261, 263, 264, 268, 271, 273]


class TestSubject:
    def test_repeated_headline_falls_back_to_title(self):
        c = _content("A IA sai do chat e entra no atendimento")
        assert headline_problem(c["edition_headline"], c, PREV).startswith("repete")
        assert build_subject(271, c, PREV) == f"AYA #271 — {c['main_find']['title']}"

    def test_without_history_keeps_old_behavior(self):
        c = _content("A IA sai do chat e entra no atendimento")
        assert build_subject(271, c) == "AYA #271 — A IA sai do chat e entra no atendimento"


class TestHistory:
    def test_record_keeps_headline(self):
        rec = memory_store.build_memory_record("273", {"main_find": {"title": "t"}}, headline="Uma chamada")
        assert rec["headline"] == "Uma chamada"

    def test_load_uses_field_then_archive(self, tmp_path, monkeypatch):
        jsonl = tmp_path / "editions.jsonl"
        jsonl.write_text(
            json.dumps({"edition": "270", "main_find": {"title": "a"}}) + "\n"
            + json.dumps({"edition": "271", "headline": "Do registro", "main_find": {"title": "b"}}) + "\n",
            encoding="utf-8",
        )
        archive = tmp_path / "editions.json"
        archive.write_text(json.dumps({"editions": [{"num": 270, "title": "Do arquivo"}]}), encoding="utf-8")
        monkeypatch.setattr(memory_store, "EDITIONS_PATH", str(jsonl))
        monkeypatch.setattr(memory_store, "ARCHIVE_PATH", str(archive))
        assert load_recent_headlines() == [
            {"edition": "270", "headline": "Do arquivo"},
            {"edition": "271", "headline": "Do registro"},
        ]

    def test_missing_files_return_empty(self, tmp_path, monkeypatch):
        monkeypatch.setattr(memory_store, "EDITIONS_PATH", str(tmp_path / "nada.jsonl"))
        assert load_recent_headlines() == []

    def test_memory_block_lists_headlines(self):
        recs = [{"edition": "271", "date": "2026-12-18", "main_find": {"title": "t"}, "quick_finds": []}]
        block = format_memory_block(recs, PREV)
        assert "CHAMADAS RECENTES" in block
        assert "ed.264: Agentes saem do chat" in block

    def test_memory_block_without_headlines_is_unchanged(self):
        recs = [{"edition": "271", "date": "2026-12-18", "main_find": {"title": "t"}, "quick_finds": []}]
        assert format_memory_block(recs) == format_memory_block(recs, [])
        assert "CHAMADAS RECENTES" not in format_memory_block(recs)
