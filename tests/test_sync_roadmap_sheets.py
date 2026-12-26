"""Sync do roadmap para o Google Sheets: parse do Markdown e gravação, sem rede."""

import re
from datetime import date

import pytest

from scripts import sync_roadmap_sheets as s

MD = """# Roadmap da AYA

## Painel — a AYA em 25/12/2026

**O que está rodando hoje.** Uma newsletter **diária**. Outra frase.

### Quadro por estado

| Estado | Iniciativa | 1ª publicação real | Próximo passo |
| --- | --- | --- | --- |
| 📏 Em produção, em medição | [Pauta](#pauta): `a|b` | Ed. 273 | Medir |
| ⏳ Aguardando decisão | Analytics | — | Isis escolhe |
| 📋 Planejado | [Fila](#fila-única-de-mudanças-editoriais) | — | Medir |
| 📋 Planejado, sem prazo | Deep dive | — | Calibrar |

### Próxima decisão

1. ~~Feita~~ Ok.
2. **Como medir o leitor**, sem analytics. Mais texto.

### Implementação da inteligência editorial

| Entrega | Estado | DoR · Para iniciar | DoD · Para concluir |
| --- | --- | --- | --- |
| 14.1 · LAB | 🔨 Em validação | Envio | Cópia |

#### Fila única de mudanças editoriais

| Ordem | Mudança isolada | Condição |
| --- | --- | --- |
| 0 · Em observação | Pauta | Cinco edições |
| 1 | Art. 6º | Origem |

### Planejado (decidido, ainda não começou)

| Item | Tipo | Estado | Depende de |
| --- | --- | --- | --- |
| **B** — revisor | Tooling | 📋 | Reauditoria |

### Apostas (não decididas)

| Aposta | Por quê | Gate |
| --- | --- | --- |
| M1 | Base | Passo 5 |

### Pausados e descartados

| Item | Estado | Motivo |
| --- | --- | --- |
| App mobile | ❌ | E-mail basta |

## 4. Histórico de entregas e aprendizados

### Balanço editorial de 26/12/2026

- ✅ **01/12 — Fora** do histórico de entregas.

### Fundação (até out/2026)

- ✅ **Pipeline v5.x** com AI Gate.

### Nov/2026 — envio

- ✅ **15/11 — Recorte** (#50). **Aprendizado:** foco ajuda.
- 📏 **16–18/11 — Disparo externo** (#59).
"""


class FakeSheet:
    """Planilha em memória. Inserir linha expande as fórmulas, como no Sheets."""

    LEGACY = [["Semana 1 — Pipeline", 46104, "v1", "Início", "ok"],
              ["Abril — Fontes", 46131, "Onda 1", "+4 fontes", "ok"]]

    def __init__(self):
        self.tabs = {t.name: {} for t in s.TABS} | {"Resumo": {}}
        old = {s.SHIPPED: self.LEGACY, s.NOW: [["velho", "✅ x", "y"]] * 4,
               s.NEXT: [["P1", "velho", "z", "z", "z"]] * 2, s.LATER: [["velho"] * 3] * 2,
               s.OUT: [["velho"] * 2] * 2}
        for i, (tab, rows) in enumerate(old.items()):
            self.put(tab.name, tab.header_row, 2, [list(tab.header), *rows])
            last = tab.header_row + len(rows)
            name = f"'{tab.name}'" if " " in tab.name else tab.name
            self.tabs["Resumo"][23 + i, 4] = f"=COUNTA({name}!B{tab.first_row}:B{last})"
        for cell, label in s.LABELS.items():
            self.put(*self.parse(cell)[:3], [[label]])
        self.formats = []

    @staticmethod
    def parse(a1):
        name, c1, r1, c2, r2 = re.fullmatch(r"'(.+)'!([A-Z])(\d+)(?::([A-Z])(\d+))?", a1).groups()
        return (name, int(r1), ord(c1) - 64, int(r2 or r1), ord(c2 or c1) - 64)

    def put(self, name, row, col, values):
        for i, line in enumerate(values):
            for j, value in enumerate(line):
                self.tabs[name].pop((row + i, col + j), None)
                if value != "":
                    self.tabs[name][row + i, col + j] = value

    def block(self, a1):
        name, r1, c1, r2, c2 = self.parse(a1)
        rows = []
        for r in range(r1, r2 + 1):
            line = [self.tabs[name].get((r, c), "") for c in range(c1, c2 + 1)]
            while line and line[-1] == "":
                line.pop()
            rows.append(line)
        while rows and not rows[-1]:
            rows.pop()
        return rows

    def values_batch_get(self, ranges, params):
        assert params == {"valueRenderOption": "FORMULA"}
        return {"valueRanges": [{"values": self.block(r)} for r in ranges]}

    def values_batch_update(self, body):
        assert body["valueInputOption"] == "RAW"
        for item in body["data"]:
            name, r1, c1, r2, _ = self.parse(item["range"])
            assert len(item["values"]) == r2 - r1 + 1
            for i, line in enumerate(item["values"]):
                for j in range(len(line)):
                    current = self.tabs[name].get((r1 + i, c1 + j), "")
                    assert not str(current).startswith("="), "sobrescreveu fórmula"
            self.put(name, r1, c1, item["values"])

    def fetch_sheet_metadata(self):
        return {"sheets": [{"properties": {"title": n, "sheetId": n}} for n in self.tabs]}

    def batch_update(self, body):
        for request in body["requests"]:
            if "insertDimension" not in request:
                self.formats.append(request)
                continue
            span = request["insertDimension"]["range"]
            name, at, count = span["sheetId"], span["startIndex"], span["endIndex"] - span["startIndex"]
            self.tabs[name] = {(r + count if r > at else r, c): v
                               for (r, c), v in self.tabs[name].items()}
            quoted = f"'{name}'" if " " in name else name
            for key, value in self.tabs["Resumo"].items():
                if str(value).startswith(f"=COUNTA({quoted}!"):
                    end = int(re.search(r":B(\d+)", value)[1])
                    if end > at:
                        self.tabs["Resumo"][key] = value.replace(f":B{end}", f":B{end + count}")

    def rows(self, tab):
        return self.block(tab.a1(tab.first_row, 200))

    def covered(self, tab):
        return s.formula_last_row(self.block("'Resumo'!A1:Z60"), tab)


def run(sheet, md=MD):
    roadmap = s.parse_roadmap(md)
    s.write(sheet, s.build_plan(sheet, roadmap), s.text_cells(roadmap, date(2026, 12, 26)))
    return roadmap


def test_parse_now_usa_os_icones_que_o_resumo_conta():
    assert s.parse_roadmap(MD).rows[s.NOW] == [
        ["Pauta: a|b", "✅ Em produção, em medição", "Medir · 1ª publicação: Ed. 273"],
        ["Analytics", "⏸ Aguardando decisão", "Isis escolhe"],
    ]


def test_parse_next_junta_fila_etapa_planejado_e_sem_prazo():
    assert [row[:4] for row in s.parse_roadmap(MD).rows[s.NEXT]] == [
        ["P1", "Fila editorial · 0", "🛠 Em observação", "Pauta"],
        ["P1", "Fila editorial · 1", "📋 Na fila", "Art. 6º"],
        ["P1", "Etapa 14 · 14.1 · LAB", "🛠 Em validação", "DoD: Cópia"],
        ["P2", "Tooling", "📋 Planejado", "B — revisor"],
        ["P3", "Deep dive", "📋 Planejado, sem prazo", "Calibrar"],
    ]


def test_parse_shipped_datas_e_aprendizado():
    rows = s.parse_roadmap(MD).rows[s.SHIPPED]
    assert [row[1:3] for row in rows] == [
        ["", "Pipeline v5.x"], [s.serial(date(2026, 11, 15)), "Recorte"],
        ["16–18/11", "Disparo externo"]]
    assert rows[1][4] == "Concluído. Aprendizado: foco ajuda."


def test_foco_pula_decisao_ja_tomada():
    roadmap = s.parse_roadmap(MD)
    assert roadmap.focus == "Próxima decisão: Como medir o leitor, sem analytics."
    assert roadmap.mode == "Uma newsletter diária."


def test_status_desconhecido_vira_aviso():
    roadmap = s.parse_roadmap(MD.replace("⏳ Aguardando decisão", "Em dúvida"))
    assert roadmap.rows[s.NOW][1][1] == "Em dúvida"
    assert len(roadmap.warnings) == 1


@pytest.mark.parametrize("old, new", [
    ("### Quadro por estado", "### Outro título"),
    ("| M1 | Base | Passo 5 |", "| M1 | Base |"),
    ("| M1 | Base | Passo 5 |\n", ""),
])
def test_markdown_fora_do_formato_para_antes_de_gravar(old, new):
    with pytest.raises(s.SyncError):
        s.parse_roadmap(MD.replace(old, new))


def test_grava_expande_formulas_e_limpa_excedente():
    sheet = FakeSheet()
    roadmap = run(sheet)
    assert sheet.rows(s.NEXT) == [[c for c in r] if r[-1] else r[:-1]
                                  for r in roadmap.rows[s.NEXT]]
    assert sheet.covered(s.NEXT) == s.NEXT.header_row + 5   # 2 → 5 linhas
    assert len(sheet.rows(s.NOW)) == 2                      # 4 → 2: sobra limpa
    assert sheet.covered(s.NOW) == s.NOW.header_row + 4     # fórmula intacta
    for tab in s.TABS:
        assert sheet.block(tab.a1(tab.header_row, tab.header_row)) == [list(tab.header)]


def test_shipped_preserva_o_historico_antigo():
    sheet = FakeSheet()
    run(sheet)
    rows = sheet.rows(s.SHIPPED)
    assert rows[:2] == FakeSheet.LEGACY
    assert len(rows) == 5
    assert sheet.covered(s.SHIPPED) == s.SHIPPED.header_row + 5


def test_rodar_de_novo_nao_muda_nada():
    sheet = FakeSheet()
    run(sheet)
    before = {name: dict(cells) for name, cells in sheet.tabs.items()}
    run(sheet)
    assert sheet.tabs == before


def test_encolher_e_crescer_de_novo():
    sheet = FakeSheet()
    run(sheet)
    run(sheet, MD.replace("| 1 | Art. 6º | Origem |\n", ""))
    assert len(sheet.rows(s.NEXT)) == 4
    run(sheet)
    assert len(sheet.rows(s.NEXT)) == 5
    assert sheet.covered(s.NEXT) == s.NEXT.header_row + 5


@pytest.mark.parametrize("tab, row, col", [("Later", 2, 2), ("Resumo", 16, 2)])
def test_layout_diferente_para_antes_de_gravar(tab, row, col):
    sheet = FakeSheet()
    sheet.tabs[tab][row, col] = "mudou"
    with pytest.raises(s.SyncError):
        s.build_plan(sheet, s.parse_roadmap(MD))


def test_dry_run_sem_secrets_so_confere_o_parse(monkeypatch, tmp_path, capsys):
    path = tmp_path / "roadmap.md"
    path.write_text(MD, encoding="utf-8")
    monkeypatch.setattr(s, "ROADMAP", path)
    monkeypatch.delenv("GCP_SA_KEY", raising=False)
    monkeypatch.delenv("ROADMAP_SHEET_ID", raising=False)
    assert s.main(["--dry-run"]) == 0
    assert "Next: 5 linhas" in capsys.readouterr().out
    assert s.main([]) == 1
