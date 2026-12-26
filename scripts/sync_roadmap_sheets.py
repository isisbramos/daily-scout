#!/usr/bin/env python3
"""Espelha data/roadmap.md na planilha "AYA's Daily — Roadmap".

O Markdown é a fonte da verdade; a planilha é só leitura. Mapa das abas, regras e
setup dos secrets em scripts/README.md.

    python scripts/sync_roadmap_sheets.py --dry-run   # nunca grava
    python scripts/sync_roadmap_sheets.py             # grava

GCP_SA_KEY (JSON da Service Account) e ROADMAP_SHEET_ID vêm do ambiente. Sem eles, o
--dry-run mostra só o parse; com eles, lê a planilha e mostra também o antes/depois.

Os valores vão como RAW, não USER_ENTERED: o texto do roadmap pode começar com "+" ou
"=" e viraria fórmula. Datas vão como número serial, que a coluna já formata.
"""

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROADMAP = Path(__file__).resolve().parent.parent / "data" / "roadmap.md"
BRT = timezone(timedelta(hours=-3))


class SyncError(Exception):
    """Algo não bate com o esperado. Nada é gravado."""


# ── Abas ──────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Tab:
    name: str
    header_row: int
    header: tuple
    chips: tuple = ()  # colunas (índice a partir de B) com cor por valor

    @property
    def first_row(self):
        return self.header_row + 1

    @property
    def last_col(self):
        return chr(ord("B") + len(self.header) - 1)

    def a1(self, first, last):
        return f"'{self.name}'!B{first}:{self.last_col}{last}"


SHIPPED = Tab("Shipped", 2, (
    "Fase / Período", "Data", "Versão / Item", "O que foi feito",
    "Problema resolvido / Resultado / Escopo"))
NOW = Tab("Now", 6, ("Item", "Status", "Detalhe"), chips=(1,))
NEXT = Tab("Next", 2, (
    "Prioridade", "Iniciativa", "Status", "Tarefa / Detalhe",
    "Dependências / Bloqueios / Output esperado"), chips=(0, 2))
LATER = Tab("Later", 2, ("Iniciativa", "Hipótese", "O que precisaria ser verdade"))
OUT = Tab("Fora do Roadmap", 2, ("Item", "Decisão"))
TABS = (SHIPPED, NOW, NEXT, LATER, OUT)

# Rótulos fixos ao lado das células de texto que o sync atualiza. Conferidos antes de gravar.
LABELS = {
    "'Resumo'!B15": "Última atualização",
    "'Resumo'!B16": "Modo atual (Now)",
    "'Resumo'!B17": "Foco atual (Now)",
    "'Resumo'!B19": "Estado atual do pipeline",
    "'Resumo'!B23": "Shipped",
    "'Resumo'!B24": "Now",
    "'Resumo'!B25": "Next",
    "'Now'!B3": "Modo atual",
    "'Now'!B4": "Foco agora",
}

# Fases que vêm do Markdown. As outras linhas da aba Shipped (mar–jun/2026) não existem
# no roadmap atual e são preservadas.
MANAGED_PHASE = re.compile(r"^(Fundação|[A-Z][a-zç]{2}/\d{4})\b")

# Cores que a planilha já usava nas células de status e prioridade: (fundo, texto).
GREEN = ("#dbfbe7", "#166533")
AMBER = ("#fef2c7", "#91400d")
BLUE = ("#dfe7ff", "#372fa2")
RED = ("#fee2e2", "#991b1b")
GRAY = ("#f1f5f9", "#465469")
CHIP_COLORS = {"✅": GREEN, "⏸": AMBER, "📋": AMBER, "🛠": BLUE, "P1": RED, "P2": BLUE, "P3": GRAY}


# ── Parse do Markdown ─────────────────────────────────────────────────────────


@dataclass
class Roadmap:
    rows: dict
    mode: str
    focus: str
    warnings: list = field(default_factory=list)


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


def status(text, icons, warnings):
    """Troca o ícone do roadmap pelo da planilha, que é o que as fórmulas do Resumo contam."""
    icon, label = split_icon(plain(text))
    if icon not in icons:
        warnings.append(f'Status sem ícone conhecido, mantido como está: "{plain(text)}"')
        return plain(text)
    return f"{icons[icon][0]} {label or icons[icon][1]}"


NOW_ICONS = {
    "📏": ("✅", "Em medição"), "🔨": ("✅", "Em andamento"), "🚢": ("✅", "Mergeado"),
    "🎯": ("✅", "Avaliado"), "✅": ("✅", "Concluído"), "⏳": ("⏸", "Aguardando"),
    "💤": ("⏸", "Pausado"),
}
NEXT_ICONS = {
    "📋": ("📋", "Planejado"), "🔨": ("🛠", "Em andamento"), "⏳": ("⏸", "Aguardando"),
    "💤": ("⏸", "Pausado"), "✅": ("✅", "Concluído"), "🎯": ("✅", "Avaliado"),
    "📏": ("✅", "Em medição"), "🚢": ("✅", "Mergeado"),
}


def parse_now_and_next(md, warnings):
    now, unscheduled = [], []
    header = ("Estado", "Iniciativa", "1ª publicação real")
    for state, item, published, step in table(md, "Quadro por estado", header):
        if split_icon(state)[0] != "📋":
            published = plain(published)
            detail = plain(step)
            if published not in ("", "—"):
                detail += f" · 1ª publicação: {published}"
            now.append([plain(item), status(state, NOW_ICONS, warnings), detail])
        elif "(#fila-única" not in item:  # a fila entra inteira, item a item
            unscheduled.append(
                ["P3", plain(item), status(state, NEXT_ICONS, warnings), plain(step), ""])

    nxt = []
    for order, change, condition in table(
            md, "Fila única de mudanças editoriais", ("Ordem", "Mudança isolada")):
        number, _, note = plain(order).partition(" · ")
        nxt.append(["P1", f"Fila editorial · {number}", f"🛠 {note}" if note else "📋 Na fila",
                    plain(change), plain(condition)])
    for item, state, ready, done in table(
            md, "Implementação da inteligência editorial", ("Entrega", "Estado")):
        nxt.append(["P1", f"Etapa 14 · {plain(item)}", status(state, NEXT_ICONS, warnings),
                    f"DoD: {plain(done)}", f"DoR: {plain(ready)}"])
    for item, kind, state, depends in table(md, "Planejado (decidido", ("Item", "Tipo", "Estado")):
        nxt.append(["P2", plain(kind), status(state, NEXT_ICONS, warnings), plain(item),
                    plain(depends)])
    return now, nxt + unscheduled


BULLET = re.compile(r"- (?P<icons>[^\w*]+)\*\*(?P<title>.+?)\*\*(?P<rest>.*)")
SHIPPED_STATUS = {"✅": "Concluído", "🎯": "Avaliado", "📏": "Em medição",
                  "🚢": "Mergeado", "🔨": "Em andamento"}


def parse_shipped(md, warnings):
    history = md.split("\n## 4. ", 1)
    if len(history) != 2:
        raise SyncError('Seção "4. Histórico de entregas" não encontrada.')
    rows, phase = [], None
    for line in history[1].splitlines():
        if re.match(r"#{2,6} ", line):
            title = plain(line.lstrip("# "))
            phase = title if line.startswith("### ") and MANAGED_PHASE.match(title) else None
            continue
        match = BULLET.match(line) if phase else None
        if not match:
            if phase and line.startswith("- "):
                warnings.append(f'Entrega fora do formato, não sincronizada: "{plain(line)[:80]}"')
            continue
        when, _, title = match["title"].rpartition(" — ")
        done, _, learned = match["rest"].partition("**Aprendizado")
        result = " / ".join(SHIPPED_STATUS.get(i.replace("\ufe0f", ""), i)
                            for i in re.split(r"[\s/]+", match["icons"].strip()))
        if learned:
            result += ". Aprendizado" + learned.replace("**", "", 1)
        title = plain(title).rstrip(":")
        rows.append([phase, to_serial(when, phase), title,
                     plain(done).lstrip(":;,. ") or title, plain(result)])
    if not rows:
        raise SyncError("Histórico sem nenhuma entrega reconhecida.")
    return rows


def serial(day):
    return (day - date(1899, 12, 30)).days


def to_serial(when, phase):
    """'15/11' + 'Nov/2026 — …' → número serial. Intervalos ('16–18/11') ficam em texto."""
    day = re.fullmatch(r"(\d{1,2})/(\d{1,2})", when)
    year = re.search(r"\b(20\d{2})\b", phase)
    if not (day and year):
        return when
    return serial(date(int(year[1]), int(day[2]), int(day[1])))


def first_sentence(text):
    return re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú])", plain(text), maxsplit=1)[0]


def parse_roadmap(md):
    warnings = []
    now, nxt = parse_now_and_next(md, warnings)
    later = [[plain(c) for c in row]
             for row in table(md, "Apostas (não decididas)", ("Aposta", "Por quê"))]
    out = []
    for item, state, reason in table(md, "Pausados e descartados", ("Item", "Estado", "Motivo")):
        out.append([plain(item), f"{plain(split_icon(state)[1]) or 'Descartado'}. {plain(reason)}"])

    running = re.search(r"^\*\*O que está rodando hoje\.\*\*\s*(.+)$", md, re.M)
    pending = [m[1] for line in section(md, "Próxima decisão")
               if (m := re.match(r"\d+\.\s+(?!~~)(.+)", line))]
    if not running or not pending:
        raise SyncError('Painel sem "O que está rodando hoje" ou sem "Próxima decisão" aberta.')
    return Roadmap(
        rows={SHIPPED: parse_shipped(md, warnings), NOW: now, NEXT: nxt, LATER: later, OUT: out},
        mode=first_sentence(running[1]),
        focus="Próxima decisão: " + first_sentence(pending[0]),
        warnings=warnings,
    )


# ── Planilha ──────────────────────────────────────────────────────────────────


def text_cells(roadmap, today):
    """Textos fora das tabelas que ficariam desatualizados. Nenhuma fórmula aqui."""
    return {
        "'Resumo'!B5": "Espelho automático de data/roadmap.md, no repositório daily-scout. "
                       "Edite o Markdown: o que for digitado nas abas Now, Next, Later e Fora "
                       "do Roadmap é substituído no próximo sync. Em Shipped, as linhas de "
                       "março a junho são mantidas.",
        "'Resumo'!C15": serial(today),
        "'Resumo'!C16": roadmap.mode,
        "'Resumo'!C17": roadmap.focus,
        "'Resumo'!C19": "data/estado-atual.md",
        "'Resumo'!C23": "Entregas concluídas ou em medição",
        "'Resumo'!C24": "Iniciativas em curso, avaliadas ou aguardando decisão",
        "'Resumo'!E24": "✅ ativo ou concluído · ⏸ aguardando",
        "'Resumo'!C25": "Fila editorial, Etapa 14 e itens planejados",
        "'Resumo'!E25": "P1 fila e Etapa 14 · P2 planejado · P3 sem prazo",
        "'Now'!B2": "NOW — Fase atual",
        "'Now'!C3": roadmap.mode,
        "'Now'!C4": roadmap.focus,
    }


def read_ranges(sheet, ranges):
    response = sheet.values_batch_get(ranges, params={"valueRenderOption": "FORMULA"})
    return [r.get("values", []) for r in response["valueRanges"]]


def formula_last_row(resumo, tab):
    """Última linha da aba coberta pelas fórmulas do Resumo."""
    pattern = re.compile(rf"(?:'{re.escape(tab.name)}'|\b{re.escape(tab.name)})"
                         rf"!\$?[A-Z]+\$?{tab.first_row}:\$?[A-Z]+\$?(\d+)")
    ends = {int(end) for row in resumo for cell in row
            if str(cell).startswith("=") for end in pattern.findall(cell)}
    if len(ends) != 1:
        raise SyncError(f'Resumo: esperava um único intervalo da aba "{tab.name}" nas fórmulas, '
                        f"encontrei {sorted(ends) or 'nenhum'}.")
    return ends.pop()


@dataclass
class TabPlan:
    tab: Tab
    rows: list      # linhas finais, sem as vazias
    before: int     # linhas preenchidas hoje
    capacity: int   # linhas já cobertas pelas fórmulas
    extent: int     # até onde a aba tem conteúdo hoje, contando buracos

    @property
    def insert(self):
        return max(0, len(self.rows) - self.capacity)


def build_plan(sheet, roadmap):
    """Lê a planilha, confere se é a esperada e calcula o que muda. Não grava."""
    resumo, *blocks = read_ranges(
        sheet, ["'Resumo'!A1:Z60"] + [t.a1(t.header_row, 1000) for t in TABS])
    labels = read_ranges(sheet, list(LABELS))
    for (cell, expected), got in zip(LABELS.items(), labels):
        if got != [[expected]]:
            raise SyncError(f'{cell}: esperava "{expected}". A planilha mudou de layout.')

    plans = []
    for tab, block in zip(TABS, blocks):
        if not block or tuple(block[0]) != tab.header:
            raise SyncError(f'Aba "{tab.name}": cabeçalho diferente do esperado na linha '
                            f"{tab.header_row}.")
        width = len(tab.header)
        data = [row + [""] * (width - len(row)) for row in block[1:]]
        filled = [row for row in data if any(c != "" for c in row)]
        rows = roadmap.rows[tab]
        if tab is SHIPPED:
            rows = [r for r in filled if not MANAGED_PHASE.match(str(r[0]))] + rows
        capacity = formula_last_row(resumo, tab) - tab.header_row
        plans.append(TabPlan(tab, rows, len(filled), capacity, len(data)))
    return plans


def rgb(color):
    return {k: int(color[i:i + 2], 16) / 255 for k, i in (("red", 1), ("green", 3), ("blue", 5))}


def grid(sheet_id, first_row, last_row, col=None):
    out = {"sheetId": sheet_id, "startRowIndex": first_row - 1, "endRowIndex": last_row}
    if col is not None:
        out |= {"startColumnIndex": col, "endColumnIndex": col + 1}
    return out


def write(sheet, plans, cells):
    ids = {s["properties"]["title"]: s["properties"]["sheetId"]
           for s in sheet.fetch_sheet_metadata()["sheets"]}

    # Insere antes da última linha do intervalo: as fórmulas e as faixas de cor se
    # expandem sozinhas e as linhas novas herdam a formatação. Nenhuma fórmula é gravada.
    inserts = []
    for plan in plans:
        if plan.insert:
            at = plan.tab.header_row + plan.capacity - 1
            inserts.append({"insertDimension": {
                "range": {"sheetId": ids[plan.tab.name], "dimension": "ROWS",
                          "startIndex": at, "endIndex": at + plan.insert},
                "inheritFromBefore": True}})
    if inserts:
        sheet.batch_update({"requests": inserts})

    # Uma chamada só, com as linhas excedentes em branco: ou grava tudo, ou nada.
    data = []
    for plan in plans:
        # Inserir empurra para baixo o que estava além do intervalo das fórmulas.
        total = max(plan.extent + plan.insert, len(plan.rows))
        blank = [[""] * len(plan.tab.header)] * (total - len(plan.rows))
        first = plan.tab.first_row
        data.append({"range": plan.tab.a1(first, first + total - 1), "values": plan.rows + blank})
    data += [{"range": cell, "values": [[value]]} for cell, value in cells.items()]
    sheet.values_batch_update({"valueInputOption": "RAW", "data": data})

    looks = []
    for plan in plans:
        sheet_id, first = ids[plan.tab.name], plan.tab.first_row
        for i, row in enumerate(plan.rows):
            for col in plan.tab.chips:
                key = next((k for k in CHIP_COLORS if row[col].startswith(k)), None)
                background, text = CHIP_COLORS.get(key, GRAY)
                looks.append({"repeatCell": {
                    "range": grid(sheet_id, first + i, first + i, col + 1),
                    "cell": {"userEnteredFormat": {
                        "backgroundColor": rgb(background),
                        "textFormat": {"foregroundColor": rgb(text)}}},
                    "fields": "userEnteredFormat.backgroundColor,"
                              "userEnteredFormat.textFormat.foregroundColor"}})
        looks.append({"autoResizeDimensions": {"dimensions": {
            "sheetId": sheet_id, "dimension": "ROWS",
            "startIndex": first - 1, "endIndex": first - 1 + len(plan.rows)}}})
    sheet.batch_update({"requests": looks})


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
    print(f"Modo: {roadmap.mode}\nFoco: {roadmap.focus}")
    for tab, rows in roadmap.rows.items():
        print(f"\n{tab.name}: {len(rows)} linhas")
        for row in rows:
            print("  - " + " | ".join(str(c)[:60] for c in row[:3]))
    for warning in roadmap.warnings:
        print(f"\nAviso: {warning}")


def print_plan(plans):
    print("\nPlanilha (linhas preenchidas, antes → depois):")
    for plan in plans:
        extra = f", {plan.insert} linhas inseridas" if plan.insert else ""
        print(f"  {plan.tab.name}: {plan.before} → {len(plan.rows)}{extra}")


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
        write(sheet, plans, text_cells(roadmap, datetime.now(BRT).date()))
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
        raise SyncError(f"A Google Sheets API respondeu {error.code}. Rode de novo: o sync "
                        "sempre regrava tudo a partir do Markdown.") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Espelha data/roadmap.md no Google Sheets.")
    parser.add_argument("--dry-run", action="store_true", help="mostra o resumo e não grava")
    args = parser.parse_args(argv)

    key = os.environ.get("GCP_SA_KEY", "").strip()
    sheet_id = os.environ.get("ROADMAP_SHEET_ID", "").strip()
    try:
        roadmap = parse_roadmap(ROADMAP.read_text(encoding="utf-8"))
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
