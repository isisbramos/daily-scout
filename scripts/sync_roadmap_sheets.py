#!/usr/bin/env python3
"""Espelha data/roadmap.md na planilha "AYA's Daily — Roadmap".

O Markdown é a fonte da verdade; a planilha é só leitura. Mapa das tabelas, regras e
setup dos secrets em scripts/README.md.

    python scripts/sync_roadmap_sheets.py --dry-run   # nunca grava
    python scripts/sync_roadmap_sheets.py             # grava

GCP_SA_KEY (JSON da Service Account) e ROADMAP_SHEET_ID vêm do ambiente. Sem eles, o
--dry-run mostra só o parse; com eles, lê a planilha e mostra também o antes/depois.

Cada tabela é achada pelo texto do cabeçalho, não pelo número da linha: as abas têm várias
tabelas empilhadas, e as de baixo descem quando uma de cima cresce.

Os valores vão como RAW, não USER_ENTERED: o texto do roadmap pode começar com "+" ou
"=" e viraria fórmula. Datas vão como número serial, com o formato da coluna.
"""

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

ROADMAP = Path(__file__).resolve().parent.parent / "data" / "roadmap.md"
BRT = timezone(timedelta(hours=-3))


class SyncError(Exception):
    """Algo não bate com o esperado. Nada é gravado."""


# ── Parse do Markdown ─────────────────────────────────────────────────────────


def plain(text):
    """Markdown inline → texto simples."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"~~(.+?)~~", r"\1", text)
    text = text.replace("`", "").replace("\\|", "|")
    return re.sub(r"\s+", " ", text).strip()


def section(md, title):
    """Linhas entre o título (prefixo) e o próximo título de qualquer nível."""
    found, out = False, []
    for line in md.splitlines():
        heading = re.match(r"#{2,6}\s+(.*)", line)
        if heading:
            if found:
                break
            found = heading.group(1).startswith(title)
        elif found:
            out.append(line)
    if not found:
        raise SyncError(f'Seção "{title}" não encontrada em {ROADMAP.name}.')
    return out


def split_row(line):
    """Divide a linha da tabela em '|', ignorando os escapados e os dentro de `código`."""
    cells, cur, code = [], "", False
    body = line.strip().removeprefix("|")
    for i, ch in enumerate(body):
        if ch == "`":
            code = not code
        if ch == "|" and not code and body[i - 1:i] != "\\":
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        cells.append(cur.strip())
    return cells


def table(md, title, header):
    """Tabela da seção cujo cabeçalho começa com `header`. Exige ao menos uma linha."""
    lines = section(md, title)
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        if [plain(c) for c in split_row(line)][:len(header)] != list(header):
            continue
        width, rows = len(split_row(line)), []
        for row in lines[i + 2:]:
            if not row.startswith("|"):
                break
            cells = split_row(row)
            if len(cells) != width:
                raise SyncError(
                    f'"{title}": linha com {len(cells)} colunas, esperado {width}: {row[:80]}')
            rows.append(cells)
        if rows:
            return rows
    raise SyncError(f'"{title}": tabela com colunas {", ".join(header)} não encontrada ou vazia.')


def split_icon(text):
    match = re.match(r"([^\w\s(]+)\s*(.*)", text)
    return (match.group(1).replace("\ufe0f", ""), match.group(2)) if match else ("", text)


LABELS = {
    "📋": "Planejado", "🔨": "Em andamento", "🚢": "Mergeado, aguardando publicação",
    "📏": "Em produção, em medição", "🎯": "Avaliado", "✅": "Concluído",
    "⏳": "Aguardando decisão", "💤": "Pausado", "❌": "Descartado",
}


def state(text):
    """Estado como está no Markdown; ícone sozinho ganha o nome por extenso."""
    icon, label = split_icon(plain(text))
    return f"{icon} {label or LABELS.get(icon, '')}".strip()


def state_and_detail(text):
    """'📏 #109, 09/12. Sem replay' → ('📏 #109', '09/12. Sem replay')."""
    text = state(text)
    head, sep, rest = next(
        (t for t in (re.split(r"([,;.] | · )", text, maxsplit=1),) if len(t) == 3), (text, "", ""))
    if len(head) <= 40:
        return head, rest
    icon, label = split_icon(text)
    return f"{icon} {LABELS.get(icon, '')}".strip(), label


def serial(day):
    return (day - date(1899, 12, 30)).days


def to_serial(when, year=None):
    """'15/11/2026', ou '15/11' com `year`, → número serial. O resto fica em texto."""
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", when)
    if not match or not (match[3] or year):
        return when
    return serial(date(int(match[3] or year), int(match[2]), int(match[1])))


def number(text):
    return int(text) if text.isdigit() else text


def board(md):
    rows = table(md, "Quadro por estado", ("Estado", "Iniciativa", "1ª publicação real"))
    return [[i, state(st), plain(item), plain(published), plain(step)]
            for i, (st, item, published, step) in enumerate(rows, 1)]


def recent(md):
    today = re.search(r"^## Painel — a AYA em \d{1,2}/(\d{1,2})/(\d{4})", md, re.M)
    if not today:
        raise SyncError('Título do Painel sem a data ("## Painel — a AYA em dd/mm/aaaa").')
    out = []
    for when, change, st, ref in table(md, "O que mudou recentemente", ("Data", "Mudança", "Estado")):
        month = re.fullmatch(r"\d{1,2}/(\d{1,2})", when)
        last_year = month and int(month[1]) > int(today[1])  # dezembro visto em janeiro
        out.append([to_serial(when, int(today[2]) - bool(last_year)), plain(change), state(st),
                    plain(ref)])
    return out


def decisions(md):
    out = []
    for line in section(md, "Próxima decisão"):
        match = re.match(r"(\d+)\.\s+(.+)", line)
        if match:
            done = match[2].startswith("~~")
            out.append([int(match[1]), plain(match[2]), "✅ Concluído" if done else "⏳ Em aberto"])
    if not out:
        raise SyncError('"Próxima decisão" sem itens numerados.')
    return out


BULLET = re.compile(r"- (?P<icons>[^\w*]+)\*\*(?P<title>.+?)\*\*(?P<rest>.*)")
PHASE = re.compile(r"(Fundação|[A-Z][a-zç]{2}/(\d{4}))\b")


def history(md, warnings=None):
    """Entregas da seção 4: blocos "Fundação" e mensais ("Nov/2026 — …")."""
    parts = md.split("\n## 4. ", 1)
    if len(parts) != 2:
        raise SyncError('Seção "4. Histórico de entregas" não encontrada.')
    rows, phase = [], None
    for line in parts[1].splitlines():
        if re.match(r"#{2,6} ", line):
            phase = PHASE.match(line[4:]) if line.startswith("### ") else None
            continue
        if not phase or not line.startswith("- "):
            continue
        match = BULLET.match(line)
        if not match:
            if warnings is not None:
                warnings.append(f'Entrega fora do formato, não sincronizada: "{plain(line)[:80]}"')
            continue
        when, _, title = match["title"].rpartition(" — ")
        done, _, learned = match["rest"].partition("**Aprendizado")
        icons = match["icons"].strip()
        rows.append([
            to_serial(when, phase[2]) if when else phase[1],
            state(icons) if len(icons.split()) == 1 else icons,
            plain(title + done),
            plain(re.sub(r"^[^:]*:\*\*", "", learned)),
        ])
    if not rows:
        raise SyncError("Histórico sem nenhuma entrega reconhecida.")
    return rows


def three(title, header):
    """Tabela de 3 colunas em que a do meio é o estado."""
    return lambda md: [[plain(a), state(b), plain(c)] for a, b, c in table(md, title, header)]


def with_detail(title, header):
    """Tabela Item | Tipo | Estado → quatro colunas, separando o estado do comentário."""
    return lambda md: [[plain(a), plain(b), *state_and_detail(c)]
                       for a, b, c in table(md, title, header)]


def texts(title, header):
    return lambda md: [[plain(c) for c in row] for row in table(md, title, header)]


def paragraph(md, title, limit=480):
    """Parágrafo que abre com **título**, em frases inteiras até `limit` caracteres."""
    match = re.search(rf"^\*\*{re.escape(title)}\.?\*\*\s*(.+)$", md, re.M)
    if not match:
        raise SyncError(f'Painel sem o parágrafo "{title}".')
    out = ""
    for sentence in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú])", plain(match[1])):
        if out and len(out) + len(sentence) > limit:
            break
        out = f"{out} {sentence}".strip()
    return out


# ── Tabelas da planilha ───────────────────────────────────────────────────────


@dataclass(frozen=True)
class Block:
    name: str
    tab: str
    header: tuple
    rows: Callable
    chip: int | None = None      # coluna do estado, que ganha a cor do ícone
    dates: str | None = None     # formato da 1ª coluna, quando é data
    footer: str | None = None    # linha fixa colada no fim da tabela
    spans: tuple = ()            # colunas mescladas, ex.: ("BD", "EH", "IM")
    gap: int = 1                 # linhas em branco até a próxima tabela

    @property
    def cols(self):
        """Índice (A = 0) da coluna de cada campo."""
        if self.spans:
            return [ord(span[0]) - 65 for span in self.spans]
        return list(range(1, len(self.header) + 1))


PANEL, BOARD, STAGE = "Painel", "Quadro Geral", "Etapa 14 & Fila"
FRONTS, BETS, HISTORY = "Frentes Ativas", "Apostas & Descartados", "Histórico & Balanço"

BLOCKS = (
    Block("Próximas decisões", PANEL, ("#", "Próximas Decisões (1 a 3)", "Situação"), decisions,
          chip=2, spans=("BB", "CK", "LM"), gap=2),
    Block("Ciclo de medição", PANEL,
          ("Ciclo de Medição (21/12 vs 26/12)", "Avaliação 21/12",
           "Avaliação 26/12 / Próximo Passo"),
          texts("Ciclo de medição", ("Mudança",)), spans=("BD", "EH", "IM"), gap=2),
    Block("Como ler", PANEL,
          ("Como ler — 7 Estados do Ciclo de Vida", "Significado", "Etapa no Fluxo"),
          texts("Como ler", ("Estado", "Quer dizer")), spans=("BD", "EJ", "KM")),
    Block("Quadro por estado", BOARD,
          ("#", "Estado", "Iniciativa", "1ª Publicação Real",
           "Próximo Passo / Condição para Avançar"), board, chip=1),
    Block("O que mudou recentemente", BOARD, ("Data", "Mudança", "Estado", "Ref."), recent,
          chip=2, dates="d/m"),
    Block("Entregas da etapa 14", STAGE, ("Entrega", "Estado", "DoR", "DoD"),
          lambda md: [[plain(a), state(b), plain(c), plain(d)] for a, b, c, d in
                      table(md, "Implementação da inteligência editorial", ("Entrega", "Estado"))],
          chip=1),
    Block("T2", STAGE, ("Item", "Implementação", "Merge", "Validação", "Produção"),
          texts("T2 · Corroboração", ("Entrega", "Implementação", "Merge")),
          footer="Backlog AYA Studio"),
    Block("Fila única", STAGE, ("Ordem", "Mudança / Escopo", "Critério de Saída / Observação"),
          lambda md: [[number(plain(a)), plain(b), plain(c)] for a, b, c in
                      table(md, "Fila única de mudanças editoriais", ("Ordem", "Mudança isolada"))],
          footer="Regra de saída"),
    Block("Ordem de execução", FRONTS,
          ("Passo", "Frente / Objetivo", "Estado", "Próximo Passo / Critério"),
          lambda md: [[f"Passo {plain(a)}", plain(b), state(c), plain(d)] for a, b, c, d in
                      table(md, "Ordem de execução", ("Passo", "O que é", "Estado"))], chip=2),
    Block("Feedback da ed. 262", FRONTS,
          ("Feedback de Leitor da Ed. 262 (Head de TI / Tech Operator)", "Camada", "Estado",
           "Observação / Pendência"),
          with_detail("Feedback de leitor da ed. 262", ("Item", "Tipo", "Estado")), chip=2),
    Block("Planejado", FRONTS,
          ("Planejado (Tooling & Avaliação)", "Tipo", "Estado", "Critério / Próximo Passo"),
          lambda md: [[plain(a), plain(b), state(c), plain(d)] for a, b, c, d in
                      table(md, "Planejado (decidido", ("Item", "Tipo", "Estado"))], chip=2),
    Block("Apostas", BETS, ("Aposta", "Por quê / Papel", "Gate / Pré-condição"),
          texts("Apostas (não decididas)", ("Aposta", "Por quê"))),
    Block("Pausados e descartados", BETS, ("Item", "Estado", "Motivo / Decisão"),
          three("Pausados e descartados", ("Item", "Estado", "Motivo")), chip=1),
    Block("Propostas técnicas", BETS, ("Escopo", "Proposta / Situação", "Risco / Condição"),
          lambda md: [[plain(a), plain(b), " · ".join(x for x in (plain(c), plain(d)) if x != "—")]
                      for a, b, c, d in table(md, "Propostas técnicas separadas",
                                              ("Proposta", "Benefício", "Risco"))]),
    Block("Entregas", HISTORY,
          ("Período / Data", "Estado", "Entrega / Marco", "Aprendizado / Diagnóstico"),
          history, chip=1, dates="d/m/yyyy"),
    Block("Feedback das ed. 245–260", HISTORY,
          ("Item — Revisão de Feedback das Ed. 245–260 (07/12/2026)", "Camada", "Estado",
           "Detalhe / Evidência"),
          with_detail("Revisão de feedback das ed. 245–260", ("Item", "Tipo", "Estado")), chip=2),
    Block("Frente editorial PM", HISTORY,
          ("Data", "Frente Editorial PM — Passo / Mudança", "Estado / Ref.", "Observação"),
          lambda md: [[to_serial(plain(a)), plain(b), *state_and_detail(c)] for a, b, c in
                      table(md, "Frente editorial PM", ("Data", "Passo", "Estado"))],
          chip=2, dates="d/m/yyyy"),
)
TABS = tuple(dict.fromkeys(b.tab for b in BLOCKS))

# Títulos fixos acima dos textos do topo. Conferidos antes de gravar.
ANCHORS = {(PANEL, "B10"): "O que está rodando hoje",
           (PANEL, "H10"): "⚠️ O que ainda não se sabe",
           (BOARD, "B2"): "Quadro Geral — Roadmap da AYA"}

# Cores que a planilha já usava em cada estado: (fundo, texto).
CHIP_COLORS = {
    "📋": ("#f1f5f9", "#475569"), "🔨": ("#e0e7ff", "#3730a3"), "🚢": ("#cffafe", "#155e75"),
    "📏": ("#dbeafe", "#1e40af"), "🎯": ("#dcfce7", "#166534"), "✅": ("#dcfce7", "#166534"),
    "⏳": ("#fef3c7", "#92400e"), "💤": ("#fee2e2", "#991b1b"), "❌": ("#fee2e2", "#991b1b"),
}
NO_CHIP = ("#ffffff", "#0f172a")


@dataclass
class Roadmap:
    rows: dict       # nome do bloco → linhas
    cells: dict      # (aba, célula) → texto do topo
    warnings: list


def parse_roadmap(md, today):
    warnings = []
    rows = {b.name: b.rows(md) for b in BLOCKS}
    history(md, warnings)
    for row in rows["Quadro por estado"]:
        if split_icon(row[1])[0] not in LABELS:
            warnings.append(f'Estado sem ícone conhecido, fora dos KPIs: "{row[1]}"')
    reviewed = re.search(r"^> last-reviewed: (.+?) · ", md, re.M)
    where = re.search(r"(O detalhe técnico fica.+)$", md, re.M)
    if not reviewed or not where:
        raise SyncError("Cabeçalho do roadmap sem last-reviewed ou sem os arquivos de detalhe.")
    synced = f"last-reviewed: {reviewed[1]} · Sincronizado de data/roadmap.md em {today:%d/%m/%Y}"
    cells = {
        (PANEL, "B3"): synced,
        (PANEL, "B4"): plain(where[1]),
        (PANEL, "B11"): paragraph(md, "O que está rodando hoje"),
        (PANEL, "H11"): paragraph(md, "O que ainda não se sabe"),
        (BOARD, "B3"): synced,
    }
    return Roadmap(rows, cells, warnings)


# ── Planilha ──────────────────────────────────────────────────────────────────


class Grid:
    """Conteúdo de uma aba. Linhas em base 1, colunas em base 0."""

    def __init__(self, values):
        self.values = values

    def get(self, row, col):
        line = self.values[row - 1] if row <= len(self.values) else []
        return line[col] if col < len(line) else ""

    def a1(self, cell):
        return self.get(int(cell[1:]), ord(cell[0]) - 65)

    def blank(self, row):
        return all(str(self.get(row, col)).strip() == "" for col in range(1, 13))


@dataclass
class BlockPlan:
    block: Block
    rows: list
    header_row: int
    capacity: int  # linhas de dados que já cabem, sem encostar no que vem depois
    before: int

    @property
    def insert(self):
        return max(0, len(self.rows) - self.capacity)


def locate(grid, block):
    found = [r for r in range(1, len(grid.values) + 1)
             if all(grid.get(r, col) == text for col, text in zip(block.cols, block.header))]
    if len(found) != 1:
        raise SyncError(f'Aba "{block.tab}": cabeçalho da tabela "{block.name}" '
                        f'{"repetido" if found else "não encontrado"}. A planilha mudou de layout?')
    header_row = found[0]

    def is_footer(row):
        return bool(block.footer) and str(grid.get(row, 1)).startswith(block.footer)

    row, last = header_row + 1, len(grid.values)
    while row <= last and not grid.blank(row) and not is_footer(row):
        row += 1
    before = row - header_row - 1
    while row <= last and grid.blank(row):
        row += 1
    if is_footer(row):
        capacity = row - 1 - header_row
    elif block.footer:
        raise SyncError(f'Aba "{block.tab}": linha "{block.footer}…" não encontrada.')
    elif row <= last:
        capacity = row - 1 - block.gap - header_row
    else:
        capacity = before
    if capacity < max(before, 1):
        raise SyncError(f'Aba "{block.tab}": tabela "{block.name}" sem espaço para os dados.')
    return header_row, capacity, before


def check_formulas(grids, plans):
    """Nenhuma fórmula dentro das tabelas, e as que apontam para elas cobrem todas as linhas."""
    for plan in plans:
        block, first, last = plan.block, plan.header_row + 1, plan.header_row + plan.capacity
        for row in range(first, last + 1):
            if any(str(grids[block.tab].get(row, col)).startswith("=") for col in block.cols):
                raise SyncError(f'Aba "{block.tab}", linha {row}: há fórmula na tabela.')
        pattern = re.compile(rf"'{re.escape(block.tab)}'!\$?[A-Z]+\$?{first}:\$?[A-Z]+\$?(\d+)")
        for grid in grids.values():
            for line in grid.values:
                for cell in line:
                    if str(cell).startswith("=") and any(
                            int(end) != last for end in pattern.findall(cell)):
                        raise SyncError(f'Fórmula cobre só parte da tabela "{block.name}" '
                                        f"(linhas {first} a {last}): {cell}")


def build_plan(sheet, roadmap):
    """Lê a planilha, confere se é a esperada e calcula o que muda. Não grava."""
    titles = {s["properties"]["title"] for s in sheet.fetch_sheet_metadata()["sheets"]}
    missing = [tab for tab in TABS if tab not in titles]
    if missing:
        raise SyncError(f"Abas não encontradas na planilha: {', '.join(missing)}. "
                        "Foram renomeadas, ou o ROADMAP_SHEET_ID é de outra planilha?")
    response = sheet.values_batch_get([f"'{tab}'!A1:Q1000" for tab in TABS],
                                      params={"valueRenderOption": "FORMULA"})
    grids = {tab: Grid(r.get("values", [])) for tab, r in zip(TABS, response["valueRanges"])}
    for (tab, cell), text in ANCHORS.items():
        if grids[tab].a1(cell) != text:
            raise SyncError(f'Aba "{tab}", {cell}: esperava "{text}". A planilha mudou de layout?')
    plans = [BlockPlan(b, roadmap.rows[b.name], *locate(grids[b.tab], b)) for b in BLOCKS]
    check_formulas(grids, plans)
    return plans


def rgb(color):
    return {k: int(color[i:i + 2], 16) / 255 for k, i in (("red", 1), ("green", 3), ("blue", 5))}


def cell_range(sheet_id, row, first_col, last_col):
    return {"sheetId": sheet_id, "startRowIndex": row - 1, "endRowIndex": row,
            "startColumnIndex": first_col, "endColumnIndex": last_col + 1}


def insert_rows(sheet, ids, plans):
    """Insere antes da última linha de cada tabela: fórmulas, gráficos e faixas de cor se
    expandem sozinhos e a linha nova herda a formatação. De baixo para cima, para que uma
    inserção não desloque a próxima."""
    requests = []
    for plan in sorted((p for p in plans if p.insert), key=lambda p: -p.header_row):
        sheet_id, at = ids[plan.block.tab], plan.header_row + plan.capacity - 1
        requests.append({"insertDimension": {
            "range": {"sheetId": sheet_id, "dimension": "ROWS",
                      "startIndex": at, "endIndex": at + plan.insert},
            "inheritFromBefore": plan.capacity > 1}})
        for row in range(at + 1, at + plan.insert + 1):  # mesclagem não é herdada
            requests += [{"mergeCells": {
                "range": cell_range(sheet_id, row, ord(a) - 65, ord(b) - 65),
                "mergeType": "MERGE_ALL"}} for a, b in plan.block.spans if a != b]
    if requests:
        sheet.batch_update({"requests": requests})


def looks(sheet_id, block, first, rows):
    requests = []
    for i, row in enumerate(rows):
        if block.chip is not None:
            col = block.cols[block.chip]
            background, text = CHIP_COLORS.get(split_icon(str(row[block.chip]))[0], NO_CHIP)
            requests.append({"repeatCell": {
                "range": cell_range(sheet_id, first + i, col, col),
                "cell": {"userEnteredFormat": {
                    "backgroundColor": rgb(background),
                    "textFormat": {"foregroundColor": rgb(text)}}},
                "fields": "userEnteredFormat.backgroundColor,"
                          "userEnteredFormat.textFormat.foregroundColor"}})
        if block.dates and isinstance(row[0], int):
            requests.append({"repeatCell": {
                "range": cell_range(sheet_id, first + i, 1, 1),
                "cell": {"userEnteredFormat": {
                    "numberFormat": {"type": "DATE", "pattern": block.dates}}},
                "fields": "userEnteredFormat.numberFormat"}})
    if not block.spans:  # o ajuste automático ignora células mescladas e cortaria o texto
        requests.append({"autoResizeDimensions": {"dimensions": {
            "sheetId": sheet_id, "dimension": "ROWS",
            "startIndex": first - 1, "endIndex": first - 1 + len(rows)}}})
    return requests


def write(sheet, plans, cells):
    ids = {s["properties"]["title"]: s["properties"]["sheetId"]
           for s in sheet.fetch_sheet_metadata()["sheets"]}
    insert_rows(sheet, ids, plans)

    # Uma chamada só, com as linhas que sobraram em branco: ou grava tudo, ou nada.
    data = [{"range": f"'{tab}'!{cell}", "values": [[text]]} for (tab, cell), text in cells.items()]
    requests = []
    for plan in plans:
        block, cols = plan.block, plan.block.cols
        first = plan.header_row + 1 + sum(
            p.insert for p in plans if p.block.tab == block.tab and p.header_row < plan.header_row)
        total = plan.capacity + plan.insert
        rows = plan.rows + [[""] * len(cols)] * (total - len(plan.rows))
        # None = não mexer: são as células escondidas pela mesclagem.
        values = [[row[cols.index(c)] if c in cols else None for c in range(cols[0], cols[-1] + 1)]
                  for row in rows]
        data.append({"range": f"'{block.tab}'!{chr(65 + cols[0])}{first}:"
                              f"{chr(65 + cols[-1])}{first + total - 1}", "values": values})
        requests += looks(ids[block.tab], block, first, plan.rows)
    sheet.values_batch_update({"valueInputOption": "RAW", "data": data})
    sheet.batch_update({"requests": requests})


def connect(key, sheet_id, read_only):
    import gspread  # só aqui: os testes e o dry run local não precisam da lib
    from google.oauth2.service_account import Credentials

    scope = "https://www.googleapis.com/auth/spreadsheets" + (".readonly" if read_only else "")
    try:
        credentials = Credentials.from_service_account_info(json.loads(key), scopes=[scope])
    except ValueError:  # sem repassar a mensagem: ela pode citar o conteúdo da chave
        raise SyncError("GCP_SA_KEY não é o JSON de uma Service Account.") from None
    return gspread.Client(auth=credentials).open_by_key(sheet_id)


# ── CLI ───────────────────────────────────────────────────────────────────────


def print_parse(roadmap):
    for block in BLOCKS:
        rows = roadmap.rows[block.name]
        print(f"\n{block.tab} · {block.name}: {len(rows)} linhas")
        for row in rows:
            print("  - " + " | ".join(str(c)[:60] for c in row[:3]))
    for warning in roadmap.warnings:
        print(f"\nAviso: {warning}")


def print_plan(plans):
    print("\nPlanilha (linhas preenchidas, antes → depois):")
    for plan in plans:
        extra = f", {plan.insert} linhas inseridas" if plan.insert else ""
        print(f"  {plan.block.tab} · {plan.block.name}: {plan.before} → {len(plan.rows)}{extra}")


def sync(key, sheet_id, roadmap, dry_run):
    from google.auth.exceptions import GoogleAuthError
    from gspread.exceptions import APIError, SpreadsheetNotFound

    # Os logs do Actions são públicos: mensagem curta, sem o corpo da resposta do Google.
    try:
        sheet = connect(key, sheet_id, read_only=dry_run)
        plans = build_plan(sheet, roadmap)
        print_plan(plans)
        if dry_run:
            print("\nDry run: nada foi gravado.")
            return
        write(sheet, plans, roadmap.cells)
        print("\nPlanilha atualizada.")
    except SpreadsheetNotFound:
        raise SyncError("Planilha não encontrada. Confira o ROADMAP_SHEET_ID.") from None
    except PermissionError:
        raise SyncError("Sem acesso. A planilha está compartilhada com a Service Account como "
                        "Editor, e a Google Sheets API está ativa?") from None
    except GoogleAuthError as error:
        raise SyncError(f"Login da Service Account recusado ({type(error).__name__}). "
                        "Confira se a chave em GCP_SA_KEY ainda é válida.") from None
    except APIError as error:
        # 400 não se resolve rodando de novo; o motivo do Google cita só abas e intervalos.
        if error.code == 400:
            raise SyncError(f"A Google Sheets API recusou o pedido: {error.error.get('message')}"
                            ) from None
        raise SyncError(f"A Google Sheets API respondeu {error.code}. Rode de novo: o sync "
                        "sempre regrava tudo a partir do Markdown.") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Espelha data/roadmap.md no Google Sheets.")
    parser.add_argument("--dry-run", action="store_true", help="mostra o resumo e não grava")
    args = parser.parse_args(argv)

    key = os.environ.get("GCP_SA_KEY", "").strip()
    sheet_id = os.environ.get("ROADMAP_SHEET_ID", "").strip()
    try:
        roadmap = parse_roadmap(ROADMAP.read_text(encoding="utf-8"), datetime.now(BRT).date())
        print_parse(roadmap)
        if not (key and sheet_id):
            if args.dry_run:
                print("\nDry run sem GCP_SA_KEY e ROADMAP_SHEET_ID: só o parse foi conferido.")
                return 0
            raise SyncError("Faltam GCP_SA_KEY e/ou ROADMAP_SHEET_ID no ambiente.")

        sync(key, sheet_id, roadmap, args.dry_run)
        return 0
    except SyncError as error:
        print(f"\nErro: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
