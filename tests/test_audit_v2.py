"""Audit régua v2 (14/12/2026): TESTE DE DECISÃO na Dimensão 1 e nos false negatives."""

import json

import audit_agent as aa


def _write(tmp_path, edition, payload):
    (tmp_path / f"edition_{edition}_audit.json").write_text(json.dumps(payload), encoding="utf-8")


def test_prompt_do_judge_usa_teste_de_decisao():
    assert "TESTE DE DECISÃO" in aa.AUDIT_SYSTEM
    prompt = aa.build_audit_prompt("999", {"reasoning": {"x": 1}}, [])
    dim1 = prompt.split("DIMENSÃO 2")[0]
    assert "TESTE DE DECISÃO" in dim1
    fn = prompt.split("FALSE NEGATIVES")[1].split("FALSE POSITIVES")[0]
    assert "TESTE DE DECISÃO" in fn
    assert "paper" in fn


def test_sem_nome_legado_no_prompt():
    prompt = aa.build_audit_prompt("999", {"reasoning": {"x": 1}}, [])
    assert "Daily Scout" not in aa.AUDIT_SYSTEM + prompt


def test_needs_audit_sem_arquivo(tmp_path):
    assert aa.needs_audit("250", str(tmp_path))


def test_needs_audit_reaudita_v1_a_partir_de_245(tmp_path):
    _write(tmp_path, "250", {"overall_score": 3})
    _write(tmp_path, "200", {"overall_score": 3})
    assert aa.needs_audit("250", str(tmp_path))
    assert not aa.needs_audit("200", str(tmp_path))


def test_needs_audit_pula_v2(tmp_path):
    _write(tmp_path, "250", {"overall_score": 3, "audit_version": aa.AUDIT_VERSION})
    assert not aa.needs_audit("250", str(tmp_path))


def test_report_antigo_carrega_como_v1():
    raw = json.loads(open(sorted(__import__("glob").glob("debug/edition_*_audit.json"))[-1], encoding="utf-8").read())
    raw.pop("audit_version", None)
    assert aa.AuditReport(**raw).audit_version == "v1"


def test_needs_audit_v2_so_reaudita_edicoes_com_lancamentos(tmp_path):
    _write(tmp_path, "250", {"overall_score": 3, "audit_version": "v2"})
    _write(tmp_path, "273", {"overall_score": 3, "audit_version": "v2"})
    assert not aa.needs_audit("250", str(tmp_path))   # antes da seção: v2 vale como v2.1
    assert aa.needs_audit("273", str(tmp_path))       # com a seção: audita de novo


def test_prompt_do_audit_conhece_a_secao_lancamentos():
    p = aa.build_audit_prompt("273", {"launches": [{"title": "X"}]}, [])
    assert "SEÇÃO LANÇAMENTOS" in p and "nem em main_find, quick_finds, radar ou launches" in p
