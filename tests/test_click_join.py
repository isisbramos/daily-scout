"""Cliques por notícia: o que conta, o que é descartado e o que pode ir para o repo público."""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import click_join
from report_email import load_clicks, render, snapshot

ROOT = Path(__file__).resolve().parent.parent
UA_A, UA_B = "Mozilla/5.0 (iPhone)", "Mozilla/5.0 (Windows NT 10.0)"


def row(time, edition, item, ua=UA_A):
    return f'"2026-12-21T{time}.000Z","{edition}","{item}","todos","arxiv_ai","","https://example.com/x","{ua}"'


def record(edition="274"):
    return {"edition": edition, "date": "2026-12-21", "main_find": {"title": "Achado"},
            "quick_finds": [{"title": "Quick 1"}, {"title": "Quick 2"}],
            "launches": [{"title": "Lançamento 1"}], "feedback_score": None}


def totals(*rows, records=None):
    clicks = click_join.drop_noise(click_join.parse_clicks("\n".join(rows)))
    return click_join.count_clicks(records or [record()], clicks)


def test_ordem_sem_numeros_e_empate_no_mesmo_grupo():
    result = totals(row("10:00:00", 274, "q2"), row("11:00:00", 274, "q2", UA_B),
                    row("12:00:00", 274, "main"), row("13:00:00", 274, "l1"))
    records = [record()]
    assert click_join.join_clicks(records, result) == 1
    assert records[0]["clicks_rank"] == [["q2"], ["l1", "main"]]
    assert click_join.join_clicks(records, result) == 0


def test_ignora_teste_edicao_desconhecida_e_id_que_nao_existe():
    assert totals(row("10:00:00", "", "teste"), row("10:01:00", 999, "main"), row("10:02:00", 274, "q3"),
                  row("10:03:00", 274, "l2"), row("10:04:00", 274, "<b>"), "lixo") == {}


def test_repeticao_e_robo():
    result = totals(row("10:00:00", 274, "r2"), row("15:00:00", 274, "r2"),
                    row("16:00:00", 274, "main", "Googlebot/2.1"))
    assert result == {274: {"r2": 1}}


def test_rajada_sai_e_leitura_normal_fica():
    scanner = [row("10:00:00", 274, "main"), row("10:00:03", 274, "q1", UA_B), row("10:00:06", 274, "q2")]
    assert totals(*scanner) == {}
    human = [row("10:00:00", 274, "main"), row("10:01:00", 274, "q1"), row("10:02:00", 274, "q2")]
    assert totals(*human) == {274: {"main": 1, "q1": 1, "q2": 1}}


def test_titulo_do_radar_vem_dos_rotulos(tmp_path):
    (tmp_path / "edition_274_labels.json").write_text(
        json.dumps({"items": [{"field": "radar[1]", "title": "Item do radar"}]}), encoding="utf-8")
    assert click_join.item_title(record(), "r2", str(tmp_path)) == "Item do radar"
    assert click_join.item_title(record(), "r3", str(tmp_path)) == "Radar, item 3"
    assert click_join.item_title(record(), "l1") == "Lançamento 1"


def test_totais_ficam_fora_do_repo_e_do_log(tmp_path):
    sheet, editions, private = (tmp_path / n for n in ("clicks.csv", "editions.jsonl", "private.json"))
    sheet.write_text("\n".join([row("10:00:00", 274, "q1"), row("11:00:00", 274, "q1", UA_B)]), encoding="utf-8")
    editions.write_text(json.dumps(record()) + "\n", encoding="utf-8")
    run = subprocess.run([sys.executable, "click_join.py", "--csv-file", sheet, "--editions-file", editions,
                          "--private-out", private], cwd=ROOT, capture_output=True, text=True, check=True)
    saved = json.loads(editions.read_text(encoding="utf-8"))
    assert set(saved) - set(record()) == {"clicks_rank"}
    assert saved["clicks_rank"] == [["q1"]]
    assert json.loads(private.read_text(encoding="utf-8"))[0]["clicks"] == 2
    assert "Quick 1" not in run.stdout + run.stderr and "274" not in run.stdout + run.stderr


def test_workflow_guarda_totais_so_na_pasta_temporaria():
    workflow = (ROOT / ".github" / "workflows" / "content-report.yml").read_text(encoding="utf-8")
    assert workflow.count("aya-clicks.json") == workflow.count("$RUNNER_TEMP/aya-clicks.json") == 2


def panel(clicks):
    content = dict(date_range=["2026-12-20", "2026-12-22"], themes=Counter(), sources=Counter(),
                   never_used_sources=[], n_enabled_sources=0, repeats=[])
    return {**snapshot([record()], content, {}, {"totals": {}}, {}, [], "", "r.md"), "clicks": clicks}


def test_email_mostra_cliques_da_janela(tmp_path):
    base = {"edition": "274", "item": "q1", "clicks": 2}
    body = render(panel([{**base, "date": "2026-12-21", "title": "<Dentro>"},
                         {**base, "date": "2026-11-01", "title": "Fora"}]))[2]
    assert "&lt;Dentro&gt;" in body and "2 cliques" in body and "Fora" not in body
    assert "Sem cliques" in render(panel([]))[2]
    assert load_clicks(tmp_path / "nao-existe.json") is None
    assert "CLIQUES POR NOTÍCIA" not in render(panel(None))[2]
