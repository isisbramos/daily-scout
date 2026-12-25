"""Voto da editora separado do voto de leitor (item G do roadmap)."""

from pathlib import Path

from content_report import aggregate_content, judge_vs_feedback
from feedback_join import (EDITOR_MARK, aggregate, aggregate_by_origin, count_origins, join,
                           parse_rows, score_without_editor)

ROOT = Path(__file__).resolve().parent.parent

CSV = """timestamp,edition,rating,referrer,comentário
2026-12-01T10:00:00.000Z,254,meh,editor-manual,
2026-12-07T10:00:00.000Z,260,fire,leitor-manual,
2026-12-20T10:00:00.000Z,273,fire,email,
2026-12-23T10:00:00.000Z,276,meh,editor,
2026-12-23T11:00:00.000Z,276,fire,email,
2026-12-24T11:00:00.000Z,277,solid,editor,
"""


def _records(raw=CSV):
    rows = parse_rows(raw)
    recs = [{"edition": str(n), "feedback_score": None, "themes": ["t"]} for n in (254, 260, 273, 276, 277)]
    join(recs, aggregate(rows), aggregate_by_origin(rows))
    return {r["edition"]: r for r in recs}


def test_origem_por_edicao():
    recs = _records()
    assert set(recs["254"]["feedback_by_origin"]) == {"editor"}
    assert set(recs["260"]["feedback_by_origin"]) == {"reader"}
    assert "feedback_by_origin" not in recs["273"]     # antes da 1ª marca: sem identificação
    assert recs["276"]["feedback_by_origin"]["editor"]["meh"] == 1
    assert recs["276"]["feedback_by_origin"]["reader"]["fire"] == 1
    assert count_origins(list(recs.values())) == {"reader": 2, "editor": 3, "unidentified": 1}


def test_marca_manual_antiga_nao_transforma_os_outros_votos_em_leitor():
    recs = _records("\n".join(CSV.splitlines()[:4]))
    assert "feedback_by_origin" not in recs["273"]


def test_feedback_score_segue_com_todos_os_votos():
    # pre_filter usa feedback_score no peso por assunto: separar a origem não muda a edição.
    assert _records()["276"]["feedback_score"] == {"fire": 1, "solid": 0, "meh": 1, "n": 2, "avg": 1.0}


def test_score_sem_a_editora():
    recs = _records()
    assert score_without_editor(recs["276"]) == {"fire": 1, "solid": 0, "meh": 0, "n": 1, "avg": 2.0}
    assert score_without_editor(recs["277"]) is None
    assert score_without_editor(recs["273"])["n"] == 1
    assert score_without_editor({"feedback_score": None}) is None


def test_relatorio_desconta_a_editora():
    recs = list(_records().values())
    c = aggregate_content(recs, set())
    assert dict(c["feedback"]) == {"fire": 3} and c["n_rated"] == 3
    j = judge_vs_feedback(recs, {r["edition"]: {"overall_score": 3} for r in recs})
    assert j["n_pairs"] == 3 and j["total_votes"] == 3


def test_join_e_idempotente():
    rows, recs = parse_rows(CSV), list(_records().values())
    assert join(recs, aggregate(rows), aggregate_by_origin(rows))[0] == 0


def test_csv_sem_cabecalho():
    rows = parse_rows("\n".join(CSV.splitlines()[1:]))
    assert rows[0]["referrer"] == "editor-manual" and len(rows) == 6


def test_pagina_grava_a_mesma_marca_que_o_join_le():
    html = (ROOT / "feedback.html").read_text(encoding="utf-8")
    assert html.count(f'isEditor?"{EDITOR_MARK}"') == 2   # POST e fallback por imagem
