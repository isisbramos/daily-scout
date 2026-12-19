"""Checagem de cobertura: filtro de lançamento, casamento com o pool e seção do relatório."""

import json
from datetime import datetime, timedelta

import coverage_check as cc
from content_report import _coverage_block, load_coverage


def test_strip_publisher_and_launch_filter():
    assert cc.strip_publisher("Meta lança Muse no Brasil - Tecnoblog") == "Meta lança Muse no Brasil"
    assert cc.is_launch("Meta lança Muse no Brasil")
    assert cc.is_launch("OpenAI launches GPT-6 for developers")
    assert not cc.is_launch("Nvidia stock hits record")          # sem verbo de lançamento
    assert not cc.is_launch("Startup lança app de finanças")      # sem empresa da lista


def test_similarity_crosses_languages_on_names():
    # pt x en: o que casa é o nome do produto, não o verbo
    assert cc.similarity("OpenAI lança GPT-6", "OpenAI launches GPT-6") == 1.0
    assert cc.similarity("Meta lança Muse no Brasil", "Google releases Gemini 4") == 0.0


def test_check_lists_only_what_pool_missed_and_clusters_outlets(monkeypatch):
    monkeypatch.setattr(cc, "MIN_OUTLETS", 1)
    refs = [
        {"title": "Meta lança Muse, agente pessoal, no Brasil", "outlet": "Tecnoblog", "url": "u1"},
        {"title": "Meta lança agente pessoal Muse no Brasil", "outlet": "g1", "url": "u2"},
        {"title": "OpenAI launches GPT-6 for developers", "outlet": "TechCrunch", "url": "u3"},
        {"title": "Nvidia stock hits record", "outlet": "CNBC", "url": "u4"},
    ]
    pool = ["OpenAI launches GPT-6 with a new reasoning mode", "Algo sem relação"]
    r = cc.check(refs, pool)
    assert r["n_launches"] == 2 and r["n_covered"] == 1
    assert len(r["missed"]) == 1
    m = r["missed"][0]
    assert m["companies"] == ["Meta"] and m["n_outlets"] == 2


def test_load_pool_uses_items_and_published(tmp_path):
    (tmp_path / "edition_300_items.json").write_text(json.dumps([{"title": "Item do pool"}]))
    eds = [
        {"edition": "300", "main_find": {"title": "Achado"}, "quick_finds": [{"title": "QF"}]},
        {"edition": "301", "main_find": {"title": "Outro"}, "quick_finds": []},
    ]
    titles, missing = cc.load_pool(eds, str(tmp_path))
    assert set(titles) == {"Item do pool", "Achado", "QF", "Outro"}
    assert missing == ["301"]


def test_load_window_filters_by_date(tmp_path):
    now = datetime(2026, 12, 19, 8, 0, tzinfo=cc._BRT)
    path = tmp_path / "editions.jsonl"
    path.write_text("\n".join(json.dumps(e) for e in [
        {"edition": "265", "date": "2026-12-12"},
        {"edition": "266", "date": "2026-12-13"},
        {"edition": "272", "date": "2026-12-19"},
    ]))
    assert [e["edition"] for e in cc.load_window(str(path), 7, now)] == ["266", "272"]


def test_offline_run_and_report_block(tmp_path, monkeypatch):
    monkeypatch.setattr(cc, "MIN_OUTLETS", 1)
    refs = tmp_path / "refs.json"
    refs.write_text(json.dumps([{"title": "Meta lança Muse no Brasil", "outlet": "Tecnoblog", "url": "u"}]))
    eds = tmp_path / "editions.jsonl"
    eds.write_text(json.dumps({"edition": "999", "date": datetime.now(cc._BRT).strftime("%Y-%m-%d"),
                               "main_find": {"title": "Outra coisa"}, "quick_finds": []}))
    result = cc.run(7, str(eds), str(tmp_path), offline=str(refs))
    assert result["editions"] == ["999"] and len(result["missed"]) == 1

    out = cc.output_path(str(tmp_path))
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f)
    cov = load_coverage(str(tmp_path))
    md = "\n".join(_coverage_block(cov))
    assert "2c. Cobertura" in md and "Meta lança Muse no Brasil" in md and "**Não chegaram:** 1" in md
    assert "#999" in md   # edição sem arquivo de itens é avisada


def test_old_coverage_file_is_ignored(tmp_path):
    old = datetime.now(cc._BRT) - timedelta(days=5)
    (tmp_path / f"coverage_{old.strftime('%Y%m%d')}.json").write_text("{}")
    assert load_coverage(str(tmp_path)) is None
    assert "Sem checagem de cobertura" in "\n".join(_coverage_block(None))


def test_not_launch_words_and_min_outlets():
    assert not cc.is_launch("New York Attorney General Launches Investigation Into Nvidia")
    refs = [{"title": "Anthropic launches Claude Quick Write", "outlet": o} for o in ("A", "B", "C")]
    refs += [{"title": "Apple lança macOS 27.3", "outlet": "Só um"}]
    r = cc.check(refs, [])
    assert r["n_relevant_launches"] == 1 and [m["title"] for m in r["missed"]] == ["Anthropic launches Claude Quick Write"]
    assert r["n_missed_single"] == 1


def test_real_case_from_first_run_matches_pool():
    # 1ª execução (19/12): a manchete curta não casava com o título do pool (0,4 < 0,5)
    assert cc.similarity("OpenAI lança Skydive para controlar computadores por voz",
                         "OpenAI lança Skydive, agente que vê e opera o Mac em tempo real") >= cc.MATCH_THRESHOLD
    assert cc.similarity("Apple Intelligence chega oficialmente aos utilizadores na China, com suporte ao modelo Qwen para melhorar a Siri",
                         "Apple Intelligence Finally Launches in China With iOS 27.3") >= cc.CLUSTER_THRESHOLD
