"""Post bissemanal do LinkedIn (social/digest.py): janela, leitura, validação e fluxo."""

from __future__ import annotations

import json
from datetime import date

import pytest

import social_digest
from social import digest


def test_window_monday_covers_friday_to_monday():
    assert digest.digest_window(date(2026, 12, 14)) == (date(2026, 12, 11), date(2026, 12, 14))


def test_window_thursday_covers_tuesday_to_thursday():
    assert digest.digest_window(date(2026, 12, 17)) == (date(2026, 12, 15), date(2026, 12, 17))


@pytest.mark.parametrize("day", [15, 16, 18, 19, 20])
def test_no_post_on_other_days(day):
    assert digest.digest_window(date(2026, 12, day)) is None


def test_period_label():
    assert digest.period_label(date(2026, 12, 11), date(2026, 12, 14)) == "de sexta 11/12 a segunda 14/12"


def _write_editions(path, recs):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n", encoding="utf-8")


def _rec(num, day, title="Achado", qfs=("Outro",)):
    return {"edition": num, "date": day, "main_find": {"title": title},
            "quick_finds": [{"title": q} for q in qfs], "themes": ["t"]}


def test_load_editions_last_record_wins_and_window_filter(tmp_path):
    p = tmp_path / "e.jsonl"
    _write_editions(p, [_rec("263", "2026-12-10"), _rec("264", "2026-12-11", "velho"),
                        _rec("264", "2026-12-11", "novo"), _rec("267", "2026-12-14")])
    eds = digest.editions_in_window(digest.load_editions(p), date(2026, 12, 11), date(2026, 12, 14))
    assert [e["edition"] for e in eds] == ["264", "267"]
    assert eds[0]["main_find"]["title"] == "novo"


NOTE = """---
tipo: insight
fonte_edicao: 266
---

# Custo real de vídeo com IA

O preço anunciado é por tentativa. → No seu trabalho: meça as tentativas num piloto.
- bullet

Fonte: https://example.com/a

---
**Temas:** [[Editorial]]
"""


def test_parse_insight_swaps_internal_marker():
    parsed = digest._parse_insight(NOTE)
    assert parsed["edition"] == "266"
    assert parsed["title"] == "Custo real de vídeo com IA"
    assert parsed["source_url"] == "https://example.com/a"
    assert "No seu trabalho" not in parsed["text"]
    assert "O que muda pra você:" in parsed["text"]
    assert "Temas" not in parsed["text"]


def test_candidates_use_insight_text_and_takeaway(tmp_path):
    (tmp_path / "n.md").write_text(NOTE, encoding="utf-8")
    insights = digest.load_insights(tmp_path)
    items = digest.candidates([_rec("266", "2026-12-13")], insights)
    main, other = items
    assert main["kind"] == "achado do dia" and main["dia"] == "domingo 13/12"
    assert "por tentativa" in main["text"] and "O que muda" not in main["text"]
    assert main["takeaway"] == "meça as tentativas num piloto."
    assert other["kind"] == "outro achado" and other["title"] == "Outro"


def _item(ed, title, kind="outro achado", label="", src="", day="2026-12-14", takeaway="", decision=""):
    return {"edition": ed, "date": day, "dia": "x", "kind": kind, "title": title, "source": src,
            "text": "", "takeaway": takeaway, "label": label, "decision": decision}


def test_score_weights():
    assert digest.score(_item("1", "a", "achado do dia", "P")) == 5
    assert digest.score(_item("1", "a", "outro achado", "P")) == 3
    assert digest.score(_item("1", "a", "achado do dia", "T")) == 0
    assert digest.score(_item("1", "a", "outro achado", "C")) == 0
    assert digest.score(_item("1", "a", "outro achado", "")) == 0


def test_select_ranks_and_caps_per_edition_and_source():
    items = [
        _item("264", "main 264", "achado do dia", "C", "a", "2026-12-11"),   # 2
        _item("264", "qf P 264", "outro achado", "P", "b", "2026-12-11"),    # 3
        _item("264", "qf P2 264", "outro achado", "P", "c", "2026-12-11"),   # 3, mas 264 já tem 2
        _item("265", "main 265", "achado do dia", "P", "d", "2026-12-12"),   # 5
        _item("266", "qf T", "outro achado", "T", "e", "2026-12-13"),        # -2
        _item("267", "main 267", "achado do dia", "P", "d", "2026-12-14"),   # 5, mesma fonte da 265
        _item("267", "qf C 267", "outro achado", "C", "f", "2026-12-14"),    # 0
    ]
    chosen = [it["title"] for it in digest.select_items(items, k=4)]
    # main 265 sai (fonte "d" já usada pela 267, mais recente); main 264 sai (264 já tem 2)
    assert chosen == ["main 267", "qf P 264", "qf P2 264", "qf C 267"]


def test_attach_labels_uses_saved_then_labels_missing(tmp_path, monkeypatch):
    (tmp_path / "edition_265_labels.json").write_text(json.dumps(
        {"items": [{"title": "A", "label": "P", "decision": "migra"}]}), encoding="utf-8")
    monkeypatch.setattr(digest, "LABELS_DIR", tmp_path)
    items = [_item("265", "A"), _item("265", "B")]
    for it in items:
        it.pop("label"); it.pop("decision")
    calls = []
    def fake(payload):
        calls.append([p["title"] for p in payload])
        return [{"label": "T", "decision": ""} for _ in payload]
    out = digest.attach_labels(items, labeler=fake)
    assert calls == [["B"]]
    assert [(i["label"], i["decision"]) for i in out] == [("P", "migra"), ("T", "")]


def test_attach_labels_survives_labeler_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(digest, "LABELS_DIR", tmp_path)
    items = [{k: v for k, v in _item("1", "A").items() if k not in ("label", "decision")}]
    def boom(payload):
        raise RuntimeError("sem rede")
    assert digest.attach_labels(items, labeler=boom)[0]["label"] == ""


def test_build_material_takeaway_or_decision():
    mat = digest.build_material([
        _item("1", "a", "achado do dia", "P", takeaway="teste o clone"),
        _item("2", "b", "outro achado", "P", decision="quem usa revisa"),
        _item("3", "c", "outro achado", "C", decision="não há decisão"),
    ])
    assert [m["ordem"] for m in mat] == [1, 2, 3]
    assert [m["o_que_muda_pra_voce"] for m in mat] == ["teste o clone", "quem usa revisa", ""]


def test_prompt_renders_with_material():
    prompt = digest.build_prompt([{"edicao": "1"}], "de terça 15/12 a quinta 17/12")
    assert "de terça 15/12 a quinta 17/12" in prompt
    assert '"edicao": "1"' in prompt
    assert "{" in prompt  # o exemplo de JSON sobrevive ao format


GOOD = (
    "Farmacêuticas já pagam para entrevistar clones de IA de médicos.\n\n"
    "Separei o que mais pesou de sexta a segunda para quem faz produto:\n"
    "→ Startups treinam clones de especialistas e vendem as respostas. Antes de trocar entrevista real, teste o clone com o que você já sabe.\n"
    "→ A ByteDance vai desligar o recurso que deixava o assistente operar apps no celular. Feature de agente pode sumir.\n"
    "→ Uma extensão maliciosa do VS Code roubou credenciais. Vale revisar as extensões do time.\n\n"
    "Como saber se um clone de IA pode substituir uma entrevista real? Mostrei um teste simples na edição de segunda."
)


def test_validate_accepts_good_body():
    assert digest.validate_body(GOOD) == []


@pytest.mark.parametrize("bad, expected", [
    ("curto → a → b", "curto demais"),
    (GOOD + " Daily Scout", "daily scout"),
    (GOOD + " Feito pela Isis.", "isis"),
    (GOOD + " assineaya.com.br", "link de assinatura"),
    (GOOD.replace("→", "-"), "menos de 2 assuntos"),
    ("**" + GOOD, "markdown"),
    (GOOD + "\nTem mais contexto nas edições.", "convite final genérico"),
    (GOOD + "\nConfira as edições.", "convite final genérico"),
    ("As principais notícias de IA para Product Managers\n" + GOOD, "repete a abertura"),
    (GOOD + " x" * 600, "longo demais"),
])
def test_validate_rejects(bad, expected):
    assert any(expected in p for p in digest.validate_body(bad))


def test_header_same_month_and_across_months():
    assert digest.header(date(2026, 12, 11), date(2026, 12, 14)) == (
        "As principais notícias de IA para Product Managers | 11 a 14 de dezembro")
    assert digest.header(date(2026, 12, 29), date(2027, 1, 1)).endswith("29 de dezembro a 1 de janeiro")


def test_compose_post_opens_with_header_and_ends_with_closing():
    opening = digest.header(date(2026, 12, 11), date(2026, 12, 14))
    post = digest.compose_post(GOOD, digest.clean_hashtags(["IA", "#IA", "#Product Management!", "#x", "#y"]), opening)
    assert post.startswith(opening + "\n\nFarmacêuticas")
    assert "Eu sou a AYA" in post and "Assine grátis: assineaya.com.br" in post
    assert post.endswith("#IA #ProductManagement #x")


def test_clean_hashtags_default():
    assert digest.clean_hashtags([]) == digest.DEFAULT_HASHTAGS


def test_already_sent(tmp_path):
    p = tmp_path / "d.jsonl"
    assert not digest.already_sent(date(2026, 12, 14), p)
    digest.record_digest({"date": "2026-12-14", "status": "email_failed"}, p)
    assert not digest.already_sent(date(2026, 12, 14), p)
    digest.record_digest({"date": "2026-12-14", "status": "emailed"}, p)
    assert digest.already_sent(date(2026, 12, 14), p)


def test_email_text_lists_editions_with_links():
    text = digest.email_text("POST", "de sexta 11/12 a segunda 14/12",
                             [_rec("267", "2026-12-14", "Clones")], {"267": "https://x/267"})
    assert "POST" in text and "#267 (2026-12-14): Clones https://x/267" in text


def test_send_email_without_secrets_returns_false(monkeypatch):
    for k in ("SMTP_USER", "SMTP_PASSWORD", "DIGEST_EMAIL_TO"):
        monkeypatch.delenv(k, raising=False)
    assert digest.send_email("s", "t") is False


# ── Fluxo (sem rede: LLM e e-mail substituídos) ──────────────────────────


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    eds = tmp_path / "e.jsonl"
    _write_editions(eds, [_rec("264", "2026-12-11"), _rec("267", "2026-12-14")])
    monkeypatch.setattr(digest, "EDITIONS_PATH", eds)
    monkeypatch.setattr(digest, "DIGESTS_PATH", tmp_path / "d.jsonl")
    monkeypatch.setattr(digest, "INSIGHTS_DIR", tmp_path / "none")
    monkeypatch.setattr(digest, "ARCHIVE_PATH", tmp_path / "none.json")
    monkeypatch.setattr(digest, "LABELS_DIR", tmp_path)
    real_attach = digest.attach_labels
    monkeypatch.setattr(digest, "attach_labels", lambda items: real_attach(
        items, labeler=lambda payload: [{"label": "P", "decision": "d"} for _ in payload]))
    monkeypatch.setattr(digest, "generate_body",
                        lambda prompt: {"body": GOOD, "hashtags": ["IA"], "editions_used": ["267"]})
    sent = []
    monkeypatch.setattr(digest, "send_email", lambda s, t: sent.append((s, t)) or True)
    return tmp_path, sent


def test_run_sends_once_on_monday(isolated):
    tmp_path, sent = isolated
    assert social_digest.run(date(2026, 12, 14)) == 0
    assert len(sent) == 1
    subject, text = sent[0]
    assert "#264 a #267" in subject and "Eu sou a AYA" in text
    assert "As principais notícias de IA para Product Managers | 11 a 14 de dezembro" in text
    rec = json.loads((tmp_path / "d.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert rec["status"] == "emailed" and rec["editions"] == ["264", "267"]
    assert rec["chosen"][0]["title"] == "Achado" and rec["chosen"][0]["score"] == 5
    assert "Notícias escolhidas" in text
    # segundo run no mesmo dia (ex.: cron nativo depois do disparo externo) não reenvia
    assert social_digest.run(date(2026, 12, 14)) == 0
    assert len(sent) == 1


def test_run_skips_when_todays_edition_missing(isolated):
    _, sent = isolated
    assert social_digest.run(date(2026, 12, 17)) == 0
    assert sent == []


def test_run_preview_does_not_send_or_record(isolated):
    tmp_path, sent = isolated
    assert social_digest.run(date(2026, 12, 14), preview=True) == 0
    assert sent == [] and not (tmp_path / "d.jsonl").exists()


def test_run_does_nothing_on_tuesday(isolated):
    _, sent = isolated
    assert social_digest.run(date(2026, 12, 15)) == 0
    assert sent == []
