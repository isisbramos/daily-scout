"""Sync do roadmap para o Google Sheets: parse do Markdown e gravação, sem rede.

Usa o data/roadmap.md real: se uma tabela que a planilha espelha mudar de nome ou de coluna,
o erro aparece no PR, e não no sync depois do merge.
"""

import copy
import os
import re
import subprocess
from dataclasses import replace
from datetime import date, datetime, timezone

import pytest

from scripts import roadmap_visuals as v
from scripts import sync_roadmap_sheets as s

MD = s.ROADMAP.read_text(encoding="utf-8")
NOW = datetime(2026, 12, 26, 17, 0, tzinfo=timezone.utc)
BLOCK = {b.name: b for b in s.BLOCKS}
BOARD = BLOCK["Quadro por estado"]


def parse(md=MD):
    return s.parse_roadmap(md, NOW)


class FakeSheet:
    """Planilha em memória, com as tabelas empilhadas. Inserir linha empurra o que está
    abaixo e expande as fórmulas, como no Sheets. Nasce com os nomes de antes das abas visuais.
    `order` guarda [id, nome, oculta] na ordem das abas; `drawn`, o que `updateCells` escreveu."""

    def __init__(self, filled=3):
        self.tabs = {tab: {} for tab in s.TABS}
        self.requests, self.guards = [], {}
        next_row = dict.fromkeys(s.TABS, 20)
        for (tab, cell), text in s.ANCHORS.items():
            self.tabs[tab][int(cell[1:]), ord(cell[0]) - 65] = text
        for block in s.BLOCKS:
            cells, row = self.tabs[block.tab], next_row[block.tab]
            for col, text in zip(block.cols, block.header):
                cells[row, col] = text
                for i in range(1, filled + 1):
                    cells[row + i, col] = "velho"
            if block is BOARD:
                self.tabs[s.PANEL][5, 16] = f"=COUNTA('{block.tab}'!C{row + 1}:C{row + filled})"
            row += filled + 1
            if block.footer:
                cells[row, 1] = block.footer + " (texto fixo)"
                row += 1
            next_row[block.tab] = row + block.gap
        # Rótulos soltos ficam no fim da aba, onde qualquer inserção acima os desloca.
        for note in s.NOTES:
            cells = self.tabs[note.tab]
            if not any(c == 1 and str(v).startswith(note.label) for (_, c), v in cells.items()):
                cells[max(r for r, _ in cells) + 4, 1] = note.label
        self.order = [[i, tab, False] for i, tab in enumerate(s.TABS)]
        self.drawn = {}
        for tab in s.TABS:
            self.rename(tab, s.legacy_name(tab))

    def rename(self, old, new):
        """Troca o nome da aba e as fórmulas que a citam."""
        self.tabs[new] = self.tabs.pop(old)
        next(x for x in self.order if x[1] == old)[1] = new
        for cells in self.tabs.values():
            for key, value in cells.items():
                if str(value).startswith("="):
                    cells[key] = value.replace(f"'{old}'!", f"'{new}'!")

    def title(self, sheet_id):
        return next(x[1] for x in self.order if x[0] == sheet_id)

    def texts(self, tab):
        return [cell["userEnteredValue"]["stringValue"] for row in self.drawn[tab]
                for cell in row["values"] if "userEnteredValue" in cell]

    def fetch_sheet_metadata(self):
        return {"sheets": [{"properties": {"title": t, "sheetId": n, "index": i, "hidden": h},
                            "protectedRanges": self.guards.get(n, [])}
                           for i, (n, t, h) in enumerate(self.order)]}

    def values_batch_get(self, ranges, params):
        assert params == {"valueRenderOption": "FORMULA"}
        out = []
        for a1 in ranges:
            cells = self.tabs[re.fullmatch(r"'(.+)'!A1:Q1000", a1)[1]]
            height = max((r for r, _ in cells), default=0)
            out.append({"values": [[cells.get((r, c), "") for c in range(17)]
                                   for r in range(1, height + 1)]})
        return {"valueRanges": out}

    def values_batch_update(self, body):
        assert body["valueInputOption"] == "RAW"
        for item in body["data"]:
            tab, col, row, end = re.fullmatch(
                r"'(.+)'!([A-Z])(\d+)(?::[A-Z](\d+))?", item["range"]).groups()
            assert len(item["values"]) == int(end or row) - int(row) + 1
            for i, line in enumerate(item["values"]):
                for j, value in enumerate(line):
                    key = int(row) + i, ord(col) - 65 + j
                    if value is None:
                        continue
                    assert not str(self.tabs[tab].get(key, "")).startswith("="), "apagou fórmula"
                    self.tabs[tab].pop(key, None)
                    if value != "":
                        self.tabs[tab][key] = value

    def batch_update(self, body):
        self.requests += body["requests"]
        replies = []
        for request in body["requests"]:
            if "addSheet" in request:
                new = request["addSheet"]["properties"]
                assert new["title"] not in self.tabs
                self.tabs[new["title"]], number = {}, len(self.order)
                self.order.insert(new.get("index", number), [number, new["title"], False])
                replies.append({"addSheet": {"properties": {"sheetId": number}}})
            if "updateSheetProperties" in request:
                change = request["updateSheetProperties"]["properties"]
                self.rename(self.title(change["sheetId"]), change["title"])
                next(x for x in self.order if x[0] == change["sheetId"])[2] = change["hidden"]
            if "rows" in request.get("updateCells", {}):
                tab = self.title(request["updateCells"]["start"]["sheetId"])
                assert tab in v.VISUALS
                self.drawn[tab] = request["updateCells"]["rows"]
            if "addProtectedRange" in request:
                guard = request["addProtectedRange"]["protectedRange"]
                assert guard["warningOnly"]
                self.guards.setdefault(guard["range"]["sheetId"], []).append(guard)
            if "insertDimension" not in request:
                continue
            span = request["insertDimension"]["range"]
            tab, at = self.title(span["sheetId"]), span["startIndex"]
            count = span["endIndex"] - at
            self.tabs[tab] = {(r + count if r > at else r, c): v
                              for (r, c), v in self.tabs[tab].items()}
            for cells in self.tabs.values():
                for key, value in cells.items():
                    if str(value).startswith("=") and f"'{tab}'!" in value:
                        cells[key] = re.sub(r"\d+", lambda m: str(
                            int(m[0]) + count * (int(m[0]) > at)), value)
        return {"replies": replies}

    def read(self, block):
        """Linhas preenchidas da tabela, achada pelo cabeçalho."""
        grid = s.Grid(self.values_batch_get(
            [f"'{block.tab}'!A1:Q1000"], {"valueRenderOption": "FORMULA"})["valueRanges"][0]["values"])
        header, _, before = s.locate(grid, block)
        return [[grid.get(header + i, c) for c in block.cols] for i in range(1, before + 1)]


def run(sheet, roadmap=None):
    roadmap = roadmap or parse()
    s.write(sheet, s.build_plan(sheet, roadmap), roadmap)
    return roadmap


# ── Parse ─────────────────────────────────────────────────────────────────────


def test_roadmap_real_preenche_todas_as_tabelas():
    roadmap = parse()
    assert roadmap.warnings == []
    for block in s.BLOCKS:
        rows = roadmap.rows[block.name]
        assert rows, block.name
        assert {len(row) for row in rows} == {len(block.header)}, block.name


@pytest.mark.parametrize("text, expected", [
    ("📋", "📋 Planejado"),
    ("📏 Em produção, em medição", "📏 Em produção, em medição"),
    ("**🔨 Em validação**", "🔨 Em validação"),
])
def test_estado(text, expected):
    assert s.state(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("📏 #109, 09/12. Sem replay", ("📏 Em produção, em medição", "#109, 09/12. Sem replay")),
    ("🔨 Em revisão (22/12); ver Planejado", ("🔨 Em revisão (22/12)", "ver Planejado")),
    ("✅ #101", ("✅ Concluído", "#101")),
])
def test_estado_separado_do_detalhe(text, expected):
    assert s.state_and_detail(text) == expected


def test_topo_mostra_as_duas_datas_em_horario_de_brasilia():
    changed = datetime(2026, 12, 26, 1, 30, tzinfo=timezone.utc)
    assert s.sync_line(NOW, changed) == (
        "Roadmap atualizado em 25/12/2026 às 22:30 · "
        "Último sync em 26/12/2026 às 14:00 (horário de Brasília)")
    assert s.sync_line(NOW, None) == "Último sync em 26/12/2026 às 14:00 (horário de Brasília)"


def test_versoes_usam_a_hora_do_merge(tmp_path, monkeypatch):
    def git(*args, when="2026-01-01T10:00:00+00:00"):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                        "commit.gpgsign=false", *args], cwd=tmp_path, check=True,
                       capture_output=True, env={**os.environ, "GIT_COMMITTER_DATE": when})

    monkeypatch.setattr(s, "ROADMAP", tmp_path / "roadmap.md")
    assert s.versions() is None  # fora de um repositório
    git("init", "-b", "main")
    git("commit", "--allow-empty", "-m", "base")
    git("checkout", "-b", "pr")
    s.ROADMAP.write_text("x")
    git("add", ".")
    git("commit", "-m", "roadmap", when="2026-01-02T10:00:00+00:00")
    git("checkout", "main")
    git("merge", "--no-ff", "pr", when="2026-01-03T10:00:00+00:00")
    git("commit", "--allow-empty", "-m", "outro", when="2026-01-04T10:00:00+00:00")
    past = s.versions()
    assert past.changed == datetime(2026, 1, 3, 10, tzinfo=timezone.utc)
    assert past.previous == past.day_start == ""
    for text, hour in (("y", 11), ("z", 12)):
        s.ROADMAP.write_text(text)
        git("commit", "-am", text, when=f"2026-01-05T{hour}:00:00+00:00")
    past = s.versions()
    assert (past.previous, past.day_start) == ("y", "x")


def test_datas():
    assert s.to_serial("15/11/2026") == s.serial(date(2026, 11, 15)) == 46341
    assert s.to_serial("15/11", "2026") == 46341
    assert s.to_serial("16–18/11", "2026") == "16–18/11"


def test_dezembro_visto_em_janeiro_e_do_ano_anterior():
    md = ("## Painel — a AYA em 05/01/2027\n\n### O que mudou recentemente\n\n"
          "| Data | Mudança | Estado | Ref. |\n| --- | --- | --- | --- |\n"
          "| 03/01 | a | 🎯 | #1 |\n| 30/12 | b | 🎯 | #2 |\n")
    assert [row[0] for row in s.recent(md)] == [
        s.serial(date(2027, 1, 3)), s.serial(date(2026, 12, 30))]


def test_decisao_riscada_esta_concluida():
    md = "### Próxima decisão\n\n1. ~~Feita~~ Ok.\n2. **Medir** o leitor.\n\n### Outra\n"
    assert [row[2] for row in s.decisions(md)] == ["✅ Concluído", "⏳ Em aberto"]


def test_historico_ignora_balanco_e_avisa_do_que_nao_entendeu():
    md = ("\n## 4. Histórico\n\n### Balanço editorial\n\n- ✅ **01/12 — Fora**\n\n"
          "### Nov/2026 — envio\n\n- ✅ **15/11 — Recorte** (#50). **Aprendizado:** foco.\n"
          "- sem formato\n")
    warnings = []
    assert s.history(md, warnings) == [[46341, "✅ Concluído", "Recorte (#50).", "foco."]]
    assert len(warnings) == 1


def test_paragrafo_corta_em_frase_inteira():
    md = "**Título.** Uma frase. Outra frase. Mais uma.\n"
    assert s.paragraph(md, "Título", limit=25) == "Uma frase. Outra frase."


@pytest.mark.parametrize("old, new", [
    ("### Quadro por estado", "### Outro título"),
    ("| Estado | Iniciativa |", "| Situação | Iniciativa |"),
    ("**O que está rodando hoje", "**Outro"),
])
def test_markdown_fora_do_formato_para_antes_de_gravar(old, new):
    assert old in MD
    with pytest.raises(s.SyncError):
        parse(MD.replace(old, new))


def test_texto_corrido_do_roadmap_real_e_encontrado():
    roadmap = parse()
    texts = [*roadmap.notes, *(c for rows in roadmap.rows.values() for row in rows for c in row)]
    assert s.SEE_FULL not in texts
    assert all(roadmap.notes)


def test_texto_corrido_que_mudou_de_nome_nao_trava_o_sync():
    roadmap = parse(MD.replace("### Marco agente", "### Agente").replace("**Problema:**", "**Dor:**"))
    assert roadmap.rows["Passos do deep dive"] == [["—", s.SEE_FULL, "—", ""]]
    assert roadmap.rows["Frentes em curso"][0][2] == s.SEE_FULL
    assert any("Marco agente" in w for w in roadmap.warnings)


def test_passos_numerados():
    md = "### X\n\n**Ordem.**\n0. ✅ API de busca: Tavily.\n1. 📋 Plano (algo).\n\n**Fim.**\n2. 📋 Fora\n"
    assert s.steps(md, "X", "Ordem.") == [
        (0, "API de busca", "✅ Concluído", "Tavily."), (1, "Plano", "📋 Planejado", "(algo).")]


def test_balanco_divide_o_texto_sem_perder_nada():
    bullets = [s.plain(x) for x in s.section(MD, s.BALANCE) if x.startswith("- **")]
    rows = parse().rows["Balanço"]
    assert len(rows) == len(bullets) + 1
    for bullet, row in zip(bullets, rows):
        assert bullet.endswith(f"{row[1]} {row[2]}".strip())


def test_aba_completa_tem_todas_as_secoes_e_todo_o_texto():
    full = parse().full
    headings = [s.plain(h) for h in re.findall(r"^#{3,6} (.+)$", MD, re.M)]
    assert set(headings) <= {row[1] for row in full}
    text = " ".join(row[3] for row in full)
    for line in MD.splitlines():
        if line.startswith("- "):
            assert s.plain(line[2:]) in text


# ── Gravação ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("filled", [1, 3, 60])  # crescer e encolher
def test_grava_todas_as_tabelas(filled):
    sheet = FakeSheet(filled)
    roadmap = run(sheet)
    for block in s.BLOCKS:
        assert sheet.read(block) == roadmap.rows[block.name], block.name
    assert "velho" not in [v for cells in sheet.tabs.values() for v in cells.values()]
    footers = [v for v in sheet.tabs[s.STAGE].values() if "(texto fixo)" in str(v)]
    assert len(footers) == 2


def test_notas_ficam_no_lugar_depois_de_inserir_linhas():
    sheet = FakeSheet(1)
    roadmap = run(sheet)
    for note, text in zip(s.NOTES, roadmap.notes):
        cells = sheet.tabs[note.tab]
        if note.label == "Regras de evidência":
            assert text in cells.values()
            continue
        row = next(r for (r, c), v in cells.items() if c == 1 and str(v).startswith(note.label))
        assert cells[row + note.down, ord(note.col) - 65] == text


def test_aba_completa_e_aviso_de_edicao_sao_criados_uma_vez():
    sheet = FakeSheet()
    roadmap = run(sheet)
    run(sheet)
    full = sheet.tabs[s.FULL]
    assert [[full.get((s.FULL_FIRST + i, c), "") for c in range(1, 5)]
            for i in range(len(roadmap.full))] == roadmap.full
    assert {sheet.title(n) for n in sheet.guards} == {*s.TABS, *v.VISUALS, s.FULL}
    assert all(len(g) == 1 for g in sheet.guards.values())


def test_aba_completa_limpa_o_que_sobra():
    sheet, roadmap = FakeSheet(), parse()
    run(sheet, roadmap)
    run(sheet, replace(roadmap, full=roadmap.full[:10]))
    assert max(r for r, _ in sheet.tabs[s.FULL]) == s.FULL_FIRST + 9


def test_formula_cobre_as_linhas_novas():
    sheet = FakeSheet()
    roadmap = run(sheet)
    first, last = map(int, re.findall(r"C(\d+)", sheet.tabs[s.PANEL][5, 16]))
    assert last - first + 1 == len(roadmap.rows[BOARD.name])


def test_linha_nova_do_painel_e_mesclada():
    sheet = FakeSheet(1)
    plans, _ = s.build_plan(sheet, parse())
    run(sheet)
    panel = next(n for n, tab, _ in sheet.order if tab == s.PANEL)
    merged = [r for r in sheet.requests
              if r.get("mergeCells", {}).get("range", {}).get("sheetId") == panel]
    expected = sum(p.insert * sum(x[0] != x[1] for x in p.block.spans) for p in plans)
    assert len(merged) == expected > 0


def test_rodar_de_novo_nao_muda_nada():
    sheet = FakeSheet()
    run(sheet)
    before = copy.deepcopy((sheet.tabs, sheet.order, sheet.drawn))
    run(sheet)
    assert (sheet.tabs, sheet.order, sheet.drawn) == before


def test_encolher_e_crescer_de_novo():
    sheet, roadmap = FakeSheet(), parse()
    run(sheet, roadmap)
    rows = roadmap.rows[BOARD.name]
    run(sheet, replace(roadmap, rows=roadmap.rows | {BOARD.name: rows[:5]}))
    assert sheet.read(BOARD) == rows[:5]
    run(sheet, roadmap)
    assert sheet.read(BOARD) == rows


def rename_tab(sheet):
    sheet.rename(v.BETS, "Outra")


def change_header(sheet):
    sheet.tabs[v.BOARD][20, 2] = "Situação"


def formula_in_table(sheet):
    sheet.tabs[v.BOARD][21, 2] = "=A1"


def short_formula(sheet):
    sheet.tabs[s.PANEL][5, 16] = f"=COUNTA('{v.BOARD}'!C21:C22)"


def drop_label(sheet):
    cells = sheet.tabs[v.FRONTS]
    del cells[next(k for k, v in cells.items() if v == "Marco Agente")]


@pytest.mark.parametrize("change, message", [
    (rename_tab, "Abas não encontradas na planilha: Apostas"),
    (change_header, "Quadro por estado"),
    (formula_in_table, "há fórmula na tabela"),
    (short_formula, "cobre só parte"),
    (drop_label, 'rótulo "Marco Agente'),
])
def test_layout_diferente_para_antes_de_gravar(change, message):
    sheet = FakeSheet()
    change(sheet)
    with pytest.raises(s.SyncError, match=message):
        s.build_plan(sheet, parse())


# ── Destaque do que mudou ─────────────────────────────────────────────────────


def compared(previous=MD, day_start=MD):
    return s.compare(parse(), s.Versions(NOW, previous, day_start))


def fills(sheet, tab):
    """{linha: cor} dos últimos preenchimentos de fundo na aba."""
    number = next(n for n, title, _ in sheet.order if title == tab)
    out = {}
    for request in sheet.requests:
        cell = request.get("repeatCell", {})
        if cell.get("fields") == "userEnteredFormat.backgroundColor" and (
                cell["range"]["sheetId"] == number):
            for row in range(cell["range"]["startRowIndex"], cell["range"]["endRowIndex"]):
                out[row + 1] = cell["cell"]["userEnteredFormat"]["backgroundColor"]
    return out


def test_niveis_do_destaque():
    rows = parse().rows["Quadro por estado"]
    latest, earlier = rows[0][2][:20], rows[1][2][:20]
    assert MD.count(latest) and MD.count(earlier)
    before = MD.replace(latest, "Outro nome")
    news = compared(before, before.replace(earlier, "Mais um nome")).news
    assert news.rows["Quadro por estado"][:3] == [2, 1, 0]
    assert "Quadro Geral (1)" in s.news_line(news)
    assert 2 in news.full and 1 in news.full


def test_sem_mudanca_nada_e_destacado():
    news = compared().news
    assert not any(n for levels in news.rows.values() for n in levels) and not any(news.full)
    assert s.news_line(news).endswith("nenhum item")


def test_mudar_a_ordem_nao_destaca():
    assert s.row_key([1, "a", "b"]) == s.row_key([2, "a", "b"])


def test_versao_antiga_em_outro_formato_nao_trava():
    news = compared("# Outro formato\n", "").news
    assert not any(n for levels in news.rows.values() for n in levels)
    assert set(news.full) == {2}


def test_destaque_e_pintado_e_some_na_atualizacao_seguinte():
    sheet = FakeSheet()
    changed = compared(MD.replace("Como medir o leitor", "Como ver o leitor"))
    run(sheet, changed)
    strong = v.rgb(v.NEWS_COLORS[2])
    assert "🟣" in sheet.tabs[s.PANEL][3, 1]
    assert list(fills(sheet, s.PANEL).values()).count(strong) == 1
    assert strong in fills(sheet, s.FULL).values()
    assert any("🟣" in text for text in sheet.texts(v.BOARD))
    run(sheet, compared())
    assert strong not in [*fills(sheet, s.PANEL).values(), *fills(sheet, s.FULL).values()]
    assert not any("🟣" in text for text in sheet.texts(v.BOARD))


# ── Abas visuais ──────────────────────────────────────────────────────────────


def test_primeira_gravacao_separa_detalhe_e_visual_sem_mudar_a_ordem():
    sheet = FakeSheet()
    run(sheet)
    assert [tab for _, tab, hidden in sheet.order if not hidden] == [s.PANEL, *v.VISUALS, s.FULL]
    assert {tab for _, tab, hidden in sheet.order if hidden} == set(s.TABS) - {s.PANEL}
    assert v.detail_name(v.BOARD) in sheet.tabs[s.PANEL][5, 16]


def test_visual_apagada_e_recriada():
    sheet = FakeSheet()
    run(sheet)
    sheet.order = [x for x in sheet.order if x[1] != v.BETS]
    for n, item in enumerate(sheet.order):
        item[0] = n  # ids sem buraco: a planilha falsa numera pela quantidade de abas
    sheet.guards.clear()
    del sheet.tabs[v.BETS]
    run(sheet)
    assert [tab for _, tab, hidden in sheet.order if not hidden] == [s.PANEL, *v.VISUALS, s.FULL]


def test_visual_mostra_todos_os_itens():
    sheet = FakeSheet()
    rows = run(sheet).rows
    titles = [text.split("\n")[0] for text in sheet.texts(v.BOARD)]
    notes = " ".join(c.get("note", "") for r in sheet.drawn[v.BOARD] for c in r["values"])
    for row, (title, *_) in zip(rows["Quadro por estado"], parse().cards):
        assert title in titles
        assert row[2] in notes and row[4] in notes  # segunda camada, sem cortes
    for tab, block, column in ((v.STAGE, "Entregas da etapa 14", 0), (v.FRONTS, "Planejado", 0),
                               (v.FRONTS, "Feedback da ed. 262", 0), (v.HISTORY, "Entregas", 2)):
        for row in rows[block]:
            assert v.short(row[column], 80) in sheet.texts(tab)


def test_todo_card_tem_texto_curto_e_completo():
    for title, what, now in parse().cards:
        assert len(title) <= 45 and len(what) <= 120 and len(now) <= 100, title


def test_card_sem_texto_proprio_usa_resumo_e_avisa():
    roadmap = parse(re.sub(r"\*\*Agora:\*\*", "Agora:", MD, count=1))
    assert roadmap.cards[0] is None and roadmap.cards[1] is not None
    assert any("No quadro" in w for w in roadmap.warnings)
    sheet = FakeSheet()
    run(sheet, roadmap)
    first = v.short(roadmap.rows["Quadro por estado"][0][2], 58)
    assert any(text.startswith(first) for text in sheet.texts(v.BOARD))


def test_visual_grande_demais_para_antes_de_gravar(monkeypatch):
    sheet, roadmap = FakeSheet(), parse()
    plan = s.build_plan(sheet, roadmap)
    monkeypatch.setattr(s, "VISUAL_ROWS", 10)
    with pytest.raises(s.SyncError, match="VISUAL_ROWS"):
        s.write(sheet, plan, roadmap)
    assert sheet.requests == []


@pytest.mark.parametrize("state, expected", [
    ("📏 Em produção, em medição", (3, "📏")),
    ("🚢 PR A · 🔨 PR B", (1, "🔨")),
    ("⏳ Aguardando decisão", (0, "⏳")),
    ("💤 Pausado", (None, "💤")),
    ("Substituído pelo 1.1", (None, "")),
])
def test_etapa_atual(state, expected):
    assert v.current_stage(state) == expected


@pytest.mark.parametrize("text, expected", [
    ("#108, 09/12; falta conferir. Depois", "Falta conferir"),
    ("Corroboração do art. 6º: fontes", "Corroboração do art. 6º"),
    ("Feedback de leitor da ed. 262 (09/12)", "Feedback de leitor da ed. 262"),
    ("#66 (e v5.5.1 no #67), desde 18/11", "#66 (e v5.5.1 no #67), desde 18/11"),
    ("pipeline.py: separar em módulos", "pipeline.py"),
])
def test_titulo_curto(text, expected):
    assert v.short(text) == expected


def test_card_marca_o_detalhe_na_posicao_da_api():
    canvas = v.Canvas("t", "s", (100,))
    v.card(canvas, 1, "🔨 Título", "detalhe", "🔨")
    _, _, runs = canvas.cells[canvas.row, 1]
    assert runs[1]["startIndex"] == 9  # o emoji conta 2 em UTF-16


def test_dry_run_sem_secrets_so_confere_o_parse(monkeypatch, capsys):
    monkeypatch.delenv("GCP_SA_KEY", raising=False)
    monkeypatch.delenv("ROADMAP_SHEET_ID", raising=False)
    assert s.main(["--dry-run"]) == 0
    assert "só o parse foi conferido" in capsys.readouterr().out
    assert s.main([]) == 1
