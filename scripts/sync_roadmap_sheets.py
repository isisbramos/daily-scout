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
import subprocess
import sys
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts import roadmap_visuals as visuals  # noqa: E402
from scripts.roadmap_visuals import (  # noqa: E402
    CHIP_COLORS, LABELS, NEWS_COLORS, NO_CHIP, detail_name, rgb, split_icon)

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


def state(text):
    """Estado como está no Markdown; ícone sozinho ganha o nome por extenso."""
    icon, label = split_icon(plain(text))
    return f"{icon} {label or LABELS.get(icon, '')}".strip()


def state_and_detail(text):
    """'🔨 Em revisão (22/12); ver Planejado' → ('🔨 Em revisão (22/12)', 'ver Planejado')."""
    text = state(text)
    head, sep, rest = next(
        (t for t in (re.split(r"([,;.] | · )", text, maxsplit=1),) if len(t) == 3), (text, "", ""))
    icon, label = split_icon(text)
    # Só o número do PR não diz o estado: vale o nome do ícone, e o PR vai para o detalhe.
    if len(head) <= 40 and not split_icon(head)[1].startswith("#"):
        return head, rest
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
            for i, (st, item, published, step, *_) in enumerate(rows, 1)]


def cards(md, warnings):
    """Texto de cada card do Quadro Geral, da coluna "No quadro": (título, o que é, agora)."""
    out = []
    for _, item, _, _, *extra in table(md, "Quadro por estado", ("Estado", "Iniciativa")):
        match = re.match(r"\*\*(.+?)\.?\*\* (.+?) \*\*Agora:\*\* (.+)", extra[0] if extra else "")
        if not match:
            warnings.append(f'Sem o texto da coluna "No quadro", o card fica resumido: '
                            f'"{plain(item)[:60]}"')
        out.append(tuple(plain(part) for part in match.groups()) if match else None)
    return out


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


def sentences(text):
    return re.split(r"(?<=[.!?])(?<!\bed\.)\s+(?=[A-ZÀ-Ú0-9])", plain(text))


def brief(text, limit=480):
    """Texto simples em frases inteiras até `limit` caracteres. A primeira entra sempre."""
    out = ""
    for sentence in sentences(text):
        if out and len(out) + len(sentence) > limit:
            break
        out = f"{out} {sentence}".strip()
    return out


def paragraph(md, title, limit=480):
    """Parágrafo que abre com **título**, resumido."""
    match = re.search(rf"^\*\*{re.escape(title)}\.?\*\*\s*(.+)$", md, re.M)
    if not match:
        raise SyncError(f'Painel sem o parágrafo "{title}".')
    return brief(match[1], limit)


# ── Texto corrido ─────────────────────────────────────────────────────────────
# Trechos sem tabela no Markdown. Se um rótulo mudar, a célula aponta para a aba com o
# texto completo e o log avisa: melhor que travar o sync ou deixar um resumo velho.

FULL = "Roadmap completo"
SEE_FULL = f'Ver a aba "{FULL}".'


def labeled(md, title, label, limit=450):
    """'- **Rótulo:** texto' ou '**Rótulo.** texto' dentro da seção."""
    for line in section(md, title):
        match = re.match(rf"(?:- )?\*\*{re.escape(label)}[^*]*\*\*\s*(.+)", line)
        if match:
            text = brief(match[1], limit)
            return text[:1].upper() + text[1:]
    raise SyncError(f'"{title}" sem o trecho "{label}".')


def opening(md, title):
    """Estado de abertura da seção: '📏 **Em produção, em medição.** …' ou '**… · 🔨 …**'."""
    for line in section(md, title):
        if line.strip() and not line.startswith(("|", "-", "#")):
            return plain(line)
    raise SyncError(f'"{title}" sem parágrafo de abertura.')


def icon_state(text):
    """Primeiro estado com ícone citado no texto, por extenso."""
    found = [(text.index(icon), icon) for icon in LABELS if icon in text]
    if found:
        icon = min(found)[1]
    elif re.search(r"em (preparação|andamento)", text):
        icon = "🔨"
    elif "Planejado" in text:
        icon = "📋"
    else:
        return "—"
    return f"{icon} {LABELS[icon]}"


FRONT_SECTIONS = ("Pauta repetida entre edições", "Recorte PM", "Mix de fontes e pesos",
                  "Calibrar os instrumentos de avaliação")


def soft(warnings, read, *args, **kwargs):
    try:
        return read(*args, **kwargs)
    except SyncError as error:
        warnings.append(f"{error} A célula aponta para a aba {FULL}.")
        return SEE_FULL


def fronts(md, warnings):
    out = []
    for title in FRONT_SECTIONS:
        state_text = soft(warnings, opening, md, title)
        out.append([title, icon_state(state_text) if state_text != SEE_FULL else "—",
                    *(soft(warnings, labeled, md, title, label)
                      for label in ("Problema", "Evidência disponível", "Próximo passo"))])
    return out


def steps(md, title, label):
    """Lista numerada depois de **label** → (número, título, estado, detalhe)."""
    lines, out = section(md, title), []
    start = next((i for i, line in enumerate(lines) if line.startswith(f"**{label}")), None)
    for line in lines[start + 1:] if start is not None else []:
        match = re.match(r"(\d+)\.\s+(\S+)\s+(.+)", line)
        if match:
            text = plain(match[3])
            # Título até o primeiro ":", "(" ou ";". O resto é detalhe.
            head = re.match(r"[^:(;]+", text)[0].strip()
            out.append((int(match[1]), head.rstrip("."), icon_state(match[2]),
                        text[len(head):].lstrip(":; ")))
        elif out and line.strip():
            break
    if not out:
        raise SyncError(f'"{title}" sem a lista numerada "{label}".')
    return out


def step_rows(title, label, prefix=""):
    def rows(md, warnings):
        found = soft(warnings, steps, md, title, label)
        if found == SEE_FULL:
            return [["—", SEE_FULL, "—", ""]]
        return [[f"{prefix}{n}" if prefix else n, *rest] for n, *rest in found]
    return rows


def planned(md, warnings):
    out = []
    for title in ("Repertório interno da AYA", "Sinalização de erros e retificações"):
        text = soft(warnings, opening, md, title)
        out.append([title, "—" if text == SEE_FULL else icon_state(text),
                    brief(split_icon(text)[1])])
    return out


BALANCE = "Balanço editorial de"


def balance(md, warnings):
    """Bullets do balanço. O texto segue na ordem, dividido entre evidência e leitura: a
    fonte abre cada item com os números e fecha com a interpretação."""
    out = []
    try:
        for line in section(md, BALANCE):
            match = re.match(r"- \*\*(.+?)\*\*\s*(.+)", line)
            if match:
                evidence = brief(match[2], len(plain(match[2])) // 2)
                out.append([plain(match[1]).rstrip(".:"), evidence,
                            plain(match[2])[len(evidence):].strip(), ""])
    except SyncError as error:
        warnings.append(str(error))
    out.append(["Próximos passos aprovados", "", "",
                soft(warnings, labeled, md, BALANCE, "Próximos passos", limit=900)])
    return out


def rules(md):
    items = [plain(line[2:]) for line in section(md, "Como ler") if line.startswith("- ")]
    if not items:
        raise SyncError('"Como ler" sem a lista de regras.')
    return "Regras de evidência: " + " ".join(items)


def bets_notes(md):
    lines = [plain(line) for line in section(md, "Apostas (não decididas)")
             if re.match(r"\*\*\d", line)]
    if not lines:
        raise SyncError('"Apostas" sem as notas datadas.')
    return " ".join(lines)


def metrics(md, first):
    """Passo 2: o que já se sabe e a decisão pendente (first), depois o que falta."""
    items = [plain(line[2:]) for line in section(md, "Passo 2: confirmar")
             if line.startswith("- ")]
    if len(items) < 3:
        raise SyncError('"Passo 2" com menos itens que o esperado.')
    return " ".join(items[:2] if first else items[2:])


def full_text(md):
    """O roadmap inteiro, uma linha por parágrafo, item ou linha de tabela."""
    out, chapter, topic, header, fence = [], "", "", None, False
    for line in md.splitlines():
        if line.startswith("```"):
            fence = not fence
        heading = re.match(r"(#{1,6})\s+(.*)", line)
        if fence or line.startswith("```") or not line.strip() or re.fullmatch(r"-{3,}", line):
            header = None
        elif heading:
            header, level = None, len(heading[1])
            if level <= 2:
                chapter, topic = plain(heading[2]), ""
            else:
                topic = plain(heading[2])
        elif line.startswith("|"):
            cells = [plain(c) for c in split_row(line)]
            if header is None:
                header = cells
            elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
                text = " · ".join(f"{h}: {c}" for h, c in zip(header, cells) if c not in ("", "—"))
                out.append([chapter, topic, "Tabela", text])
        else:
            header = None
            item = re.match(r"\s*(?:-|\d+\.)\s+", line)
            text = plain(line[item.end():] if item else line.removeprefix(">"))
            out.append([chapter, topic, "Item" if item else "Texto", text])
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
    prose: bool = False          # vem de texto corrido: `rows` também recebe os avisos
    mark: int | None = None      # coluna de fundo branco que ganha a cor do que mudou

    @property
    def cols(self):
        """Índice (A = 0) da coluna de cada campo."""
        if self.spans:
            return [ord(span[0]) - 65 for span in self.spans]
        return list(range(1, len(self.header) + 1))


PANEL = "Painel"
# As tabelas completas ficam nas abas de detalhe, ocultas. As visuais usam o nome curto.
BOARD, STAGE, FRONTS, BETS, HISTORY = map(detail_name, visuals.VISUALS)

BLOCKS = (
    Block("Próximas decisões", PANEL, ("#", "Próximas Decisões (1 a 3)", "Situação"), decisions,
          chip=2, spans=("BB", "CK", "LM"), gap=2, mark=1),
    Block("Ciclo de medição", PANEL,
          ("Ciclo de Medição (21/12 vs 26/12)", "Avaliação 21/12",
           "Avaliação 26/12 / Próximo Passo"),
          texts("Ciclo de medição", ("Mudança",)), spans=("BD", "EH", "IM"), gap=2,
          mark=0),
    Block("Como ler", PANEL,
          ("Como ler — 7 Estados do Ciclo de Vida", "Significado", "Etapa no Fluxo"),
          texts("Como ler", ("Estado", "Quer dizer")), spans=("BD", "EJ", "KM"),
          mark=1),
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
    Block("Frentes em curso", FRONTS,
          ("Frente", "Estado", "Problema / Decisão", "Evidência Atual",
           "Próximo Passo / Critério"), fronts, chip=1, prose=True),
    Block("Feedback da ed. 262", FRONTS,
          ("Feedback de Leitor da Ed. 262 (Head de TI / Tech Operator)", "Camada", "Estado",
           "Observação / Pendência"),
          with_detail("Feedback de leitor da ed. 262", ("Item", "Tipo", "Estado")), chip=2),
    Block("Planejado", FRONTS,
          ("Planejado (Tooling & Avaliação)", "Tipo", "Estado", "Critério / Próximo Passo"),
          lambda md: [[plain(a), plain(b), state(c), plain(d)] for a, b, c, d in
                      table(md, "Planejado (decidido", ("Item", "Tipo", "Estado"))], chip=2),
    Block("Passos do deep dive", FRONTS, ("Passo", "Entrega / Critério", "Estado", "Detalhe"),
          step_rows("Marco agente", "Ordem.", "Passo "), chip=2, prose=True),
    Block("Passos do LinkedIn", FRONTS,
          ("Etapa", "Ação / Próximo Passo", "Estado", "Condição"),
          step_rows("Distribuição: leitura", "Próximos passos."), chip=2, prose=True),
    Block("Frentes futuras", BETS, ("Item", "Estado", "Escopo / Direção"), planned,
          chip=1, footer="Notas de", prose=True),
    Block("Apostas", BETS, ("Aposta", "Por quê / Papel", "Gate / Pré-condição"),
          texts("Apostas (não decididas)", ("Aposta", "Por quê"))),
    Block("Pausados e descartados", BETS, ("Item", "Estado", "Motivo / Decisão"),
          three("Pausados e descartados", ("Item", "Estado", "Motivo")), chip=1),
    Block("Propostas técnicas", BETS, ("Escopo", "Proposta / Situação", "Risco / Condição"),
          lambda md: [[plain(a), plain(b), " · ".join(x for x in (plain(c), plain(d)) if x != "—")]
                      for a, b, c, d in table(md, "Propostas técnicas separadas",
                                              ("Proposta", "Benefício", "Risco"))]),
    Block("Balanço", HISTORY,
          ("Dimensão", "Evidência / Métrica", "Achado / Diagnóstico", "Próximo Passo"),
          balance, prose=True),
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



@dataclass(frozen=True)
class Note:
    """Célula de texto fora das tabelas, achada pelo começo do rótulo na coluna B."""
    tab: str
    label: str
    down: int            # linhas abaixo do rótulo
    col: str
    text: Callable
    chars: int = 0       # caracteres por linha; se dado, ajusta a altura (célula mesclada)
    chip: bool = False


def state_of(title):
    return lambda md: icon_state(opening(md, title))


def opening_of(title, limit=700):
    return lambda md: brief(opening(md, title), limit)


IDENTITY, PROMPTS = "Identidade e autonomia editorial", "Engenharia de prompts"
DEEP_DIVE, LINKEDIN = "Marco agente", "Distribuição: leitura"

NOTES = (
    Note(PANEL, "Regras de evidência", 0, "B", rules, 190),
    Note(STAGE, "Identidade e Autonomia", 1, "B", state_of(IDENTITY), chip=True),
    Note(STAGE, "Identidade e Autonomia", 1, "C", opening_of(IDENTITY), 210),
    Note(STAGE, "Engenharia de Prompts", 1, "B", state_of(PROMPTS), chip=True),
    Note(STAGE, "Engenharia de Prompts", 1, "C", opening_of(PROMPTS), 210),
    Note(STAGE, "Backlog AYA Studio", 0, "C",
         lambda md: labeled(md, "T2 · Corroboração", "Backlog do AYA Studio", 900), 210),
    Note(STAGE, "Regra de saída", 0, "C",
         lambda md: labeled(md, "Fila única", "Regra de saída", 900), 100),
    Note(FRONTS, "Passo 2: Confirmar", 1, "B", lambda md: metrics(md, True), 215),
    Note(FRONTS, "Passo 2: Confirmar", 2, "B", lambda md: metrics(md, False), 215),
    Note(FRONTS, "Marco Agente", 0, "C", state_of(DEEP_DIVE), chip=True),
    Note(FRONTS, "Marco Agente", 1, "B",
         lambda md: "Guardrails: " + labeled(md, DEEP_DIVE, "Guardrails", 700), 165),
    Note(FRONTS, "Distribuição: Leitura", 0, "C", state_of(LINKEDIN), chip=True),
    Note(FRONTS, "Distribuição: Leitura", 1, "B",
         lambda md: labeled(md, LINKEDIN, "O que é", 700), 165),
    Note(BETS, "Notas de", 0, "C", bets_notes, 125),
    Note(HISTORY, "Dimensão", -2, "B", lambda md: next(
        plain(x)[4:] for x in md.splitlines() if x.startswith("### " + BALANCE))),
    Note(HISTORY, "Dimensão", -1, "B",
         lambda md: "Decisão de Isis: " + labeled(md, BALANCE, "Decisão", 600), 185),
)

# Títulos fixos acima dos textos do topo. Conferidos antes de gravar.
ANCHORS = {(PANEL, "B10"): "O que está rodando hoje",
           (PANEL, "H10"): "⚠️ O que ainda não se sabe",
           (BOARD, "B2"): "Quadro Geral — Roadmap da AYA"}


@dataclass
class Roadmap:
    rows: dict       # nome do bloco → linhas
    cells: dict      # (aba, célula) → texto do topo
    warnings: list
    notes: list      # texto de cada item de NOTES
    full: list       # o Markdown inteiro, para a aba FULL
    cards: list      # texto de cada card do Quadro Geral; None se faltar
    news: "News | None" = None


@dataclass
class News:
    """O que mudou no roadmap. Níveis: 2 = última atualização; 1 = antes, no mesmo dia."""
    rows: dict       # nome do bloco → nível de cada linha
    full: list       # nível de cada linha de Roadmap.full
    day: str         # dia da última atualização


@dataclass
class Versions:
    changed: datetime  # quando a versão atual entrou no branch
    previous: str      # o Markdown antes da última atualização
    day_start: str     # o Markdown antes da primeira atualização daquele dia


def versions():
    """Versões anteriores do roadmap, pelo Git; None se ele não souber dizer."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROADMAP.parent), *args], check=True, text=True,
                              capture_output=True).stdout.strip()
    try:
        # Num clone raso, o Git atribuiria o arquivo ao commit mais recente, seja qual for.
        if git("rev-parse", "--is-shallow-repository") != "false":
            return None
        # --first-parent: vale a hora do merge, não a do commit dentro do PR.
        def log(*args):
            return git("log", "--first-parent", *args, "--", str(ROADMAP)).split()

        def text(commits):
            return git("show", f"{commits[0]}:./{ROADMAP.name}") if commits else ""

        when = log("-1", "--format=%cI")
        if not when:
            return None
        changed = datetime.fromisoformat(when[0])
        midnight = changed.astimezone(BRT).replace(hour=0, minute=0, second=0)
        return Versions(changed, text(log("-2", "--format=%H")[1:]),
                        text(log("-1", f"--before={midnight.isoformat()}", "--format=%H")))
    except (OSError, subprocess.CalledProcessError):
        return None


def row_key(row):
    """O texto da linha. Número de ordem fica fora: inserir um item não muda os de baixo."""
    return tuple(cell for cell in row if not isinstance(cell, int))


def rows_of(md, block):
    """Linhas do bloco numa versão antiga; None se ela tinha outro formato."""
    try:
        rows = block.rows(md, []) if block.prose else block.rows(md)
    except Exception:  # o destaque é um extra: versão antiga ilegível não pode parar o sync
        return None
    found = rows and not any(SEE_FULL in row for row in rows)
    return {row_key(row) for row in rows} if found else None


def compare(roadmap, past):
    """Marca o que mudou em relação às versões anteriores."""
    def levels(keys, previous, day_start):
        if previous is None:
            return [0] * len(keys)
        return [2 if key not in previous else
                1 if day_start is not None and key not in day_start else 0 for key in keys]

    rows = {b.name: levels([row_key(r) for r in roadmap.rows[b.name]],
                           rows_of(past.previous, b), rows_of(past.day_start, b)) for b in BLOCKS}
    before, start = ({tuple(row) for row in full_text(md)} for md in (past.previous, past.day_start))
    news = News(rows, levels([tuple(row) for row in roadmap.full], before, start),
                f"{past.changed.astimezone(BRT):%d/%m}")
    return replace(roadmap, news=news)


def news_line(news):
    """Em quais abas olhar."""
    counts = {}
    for block in BLOCKS:
        tab = legacy_name(block.tab)
        counts[tab] = counts.get(tab, 0) + news.rows[block.name].count(2)
    counts = {tab: n for tab, n in counts.items() if n} or {FULL: news.full.count(2)}
    where = " · ".join(f"{tab} ({n})" for tab, n in counts.items() if n)
    return f"🟣 Mudou na última atualização: {where or 'nenhum item'}"


def sync_line(now, changed):
    def stamp(when):
        return f"{when.astimezone(BRT):%d/%m/%Y às %H:%M}"

    updated = f"Roadmap atualizado em {stamp(changed)} · " if changed else ""
    return f"{updated}Último sync em {stamp(now)} (horário de Brasília)"


def parse_roadmap(md, now, changed=None):
    warnings = []
    rows = {b.name: b.rows(md, warnings) if b.prose else b.rows(md) for b in BLOCKS}
    history(md, warnings)
    for row in rows["Quadro por estado"]:
        if split_icon(row[1])[0] not in LABELS:
            warnings.append(f'Estado sem ícone conhecido, fora dos KPIs: "{row[1]}"')
    where = re.search(r"(O detalhe técnico fica.+)$", md, re.M)
    if not where:
        raise SyncError("Cabeçalho do roadmap sem os arquivos de detalhe.")
    synced = sync_line(now, changed)
    cells = {
        (PANEL, "B3"): synced,
        (PANEL, "B4"): brief(where[1], 330),  # cabem duas linhas
        (PANEL, "B11"): paragraph(md, "O que está rodando hoje"),
        (PANEL, "H11"): paragraph(md, "O que ainda não se sabe"),
        (BOARD, "B3"): synced,
        (STAGE, "B3"): synced,
        (HISTORY, "B3"): synced,
    }
    notes = [soft(warnings, note.text, md) for note in NOTES]
    texts_of_cards = cards(md, warnings)
    return Roadmap(rows, cells, list(dict.fromkeys(warnings)), notes, full_text(md),
                   texts_of_cards)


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


def locate_note(grid, note):
    """Linha da nota. O rótulo precisa ser único e a célula não pode ter fórmula."""
    found = [r for r in range(1, len(grid.values) + 1)
             if str(grid.get(r, 1)).startswith(note.label)]
    if len(found) != 1:
        raise SyncError(f'Aba "{note.tab}": rótulo "{note.label}…" '
                        f'{"repetido" if found else "não encontrado"}. A planilha mudou de layout?')
    row = found[0] + note.down
    if str(grid.get(row, ord(note.col) - 65)).startswith("="):
        raise SyncError(f'Aba "{note.tab}", {note.col}{row}: há fórmula no lugar do texto.')
    return row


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


def heading(text):
    """Cabeçalho sem o período entre parênteses: 'Métrica (ed. 250–279)' → 'Métrica'."""
    return re.sub(r"\s*\(ed\. .*\)$", "", str(text))


def locate(grid, block):
    found = [r for r in range(1, len(grid.values) + 1) if all(
        heading(grid.get(r, col)) == text for col, text in zip(block.cols, block.header))]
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


def paint_news(sheet_id, first, col, last_col, levels, total):
    """Volta as linhas ao branco e pinta as que mudaram."""
    def fill(row, count, color):
        return {"repeatCell": {
            "range": {**cell_range(sheet_id, row, col, last_col), "endRowIndex": row - 1 + count},
            "cell": {"userEnteredFormat": {"backgroundColor": rgb(color)}},
            "fields": "userEnteredFormat.backgroundColor"}}

    return [fill(first, total, NEWS_COLORS[0]),
            *(fill(first + i, 1, NEWS_COLORS[n]) for i, n in enumerate(levels) if n)]


def check_formulas(grids, plans, names):
    """Nenhuma fórmula dentro das tabelas, e as que apontam para elas cobrem todas as linhas."""
    for plan in plans:
        block, first, last = plan.block, plan.header_row + 1, plan.header_row + plan.capacity
        for row in range(first, last + 1):
            if any(str(grids[block.tab].get(row, col)).startswith("=") for col in block.cols):
                raise SyncError(f'Aba "{block.tab}", linha {row}: há fórmula na tabela.')
        pattern = re.compile(rf"'{re.escape(names[block.tab])}'!\$?[A-Z]+\$?{first}:\$?[A-Z]+\$?(\d+)")
        for grid in grids.values():
            for line in grid.values:
                for cell in line:
                    if str(cell).startswith("=") and any(
                            int(end) != last for end in pattern.findall(cell)):
                        raise SyncError(f'Fórmula cobre só parte da tabela "{block.name}" '
                                        f"(linhas {first} a {last}): {cell}")


def legacy_name(tab):
    """Nome da aba antes de existir a versão visual: sem o "(detalhe)"."""
    return tab.removesuffix(" (detalhe)")


def build_plan(sheet, roadmap):
    """Lê a planilha, confere se é a esperada e calcula o que muda. Não grava.

    Devolve o plano das tabelas e a linha atual de cada nota."""
    titles = {s["properties"]["title"] for s in sheet.fetch_sheet_metadata()["sheets"]}
    names = {tab: tab if tab in titles else legacy_name(tab) for tab in TABS}
    missing = [name for name in names.values() if name not in titles]
    if missing:
        raise SyncError(f"Abas não encontradas na planilha: {', '.join(missing)}. "
                        "Foram renomeadas, ou o ROADMAP_SHEET_ID é de outra planilha?")
    response = sheet.values_batch_get([f"'{name}'!A1:Q1000" for name in names.values()],
                                      params={"valueRenderOption": "FORMULA"})
    grids = {tab: Grid(r.get("values", [])) for tab, r in zip(TABS, response["valueRanges"])}
    for (tab, cell), text in ANCHORS.items():
        if grids[tab].a1(cell) != text:
            raise SyncError(f'Aba "{tab}", {cell}: esperava "{text}". A planilha mudou de layout?')
    plans = [BlockPlan(b, roadmap.rows[b.name], *locate(grids[b.tab], b)) for b in BLOCKS]
    check_formulas(grids, plans, names)
    return plans, [locate_note(grids[note.tab], note) for note in NOTES]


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


def chip(sheet_id, row, col, state_text):
    background, text = CHIP_COLORS.get(split_icon(str(state_text))[0], NO_CHIP)
    return {"repeatCell": {
        "range": cell_range(sheet_id, row, col, col),
        "cell": {"userEnteredFormat": {
            "backgroundColor": rgb(background),
            "textFormat": {"foregroundColor": rgb(text)}}},
        "fields": "userEnteredFormat.backgroundColor,"
                  "userEnteredFormat.textFormat.foregroundColor"}}


def auto_height(sheet_id, first, count):
    return {"autoResizeDimensions": {"dimensions": {
        "sheetId": sheet_id, "dimension": "ROWS",
        "startIndex": first - 1, "endIndex": first - 1 + count}}}


def note_looks(sheet_id, note, row, text):
    requests = []
    if note.chip:
        requests.append(chip(sheet_id, row, ord(note.col) - 65, text))
    if note.chars:  # célula mesclada não tem altura automática
        height = 18 * -(-len(text) // note.chars) + 18
        requests.append({"updateDimensionProperties": {
            "range": {"sheetId": sheet_id, "dimension": "ROWS",
                      "startIndex": row - 1, "endIndex": row},
            "properties": {"pixelSize": height}, "fields": "pixelSize"}})
    return requests


def looks(sheet_id, block, first, rows):
    requests = []
    for i, row in enumerate(rows):
        if block.chip is not None:
            requests.append(chip(sheet_id, first + i, block.cols[block.chip], row[block.chip]))
        if block.dates and isinstance(row[0], int):
            requests.append({"repeatCell": {
                "range": cell_range(sheet_id, first + i, 1, 1),
                "cell": {"userEnteredFormat": {
                    "numberFormat": {"type": "DATE", "pattern": block.dates}}},
                "fields": "userEnteredFormat.numberFormat"}})
    if not block.spans:  # o ajuste automático ignora células mescladas e cortaria o texto
        requests.append(auto_height(sheet_id, first, len(rows)))
    return requests


GUARD = "sync-roadmap: a planilha é um espelho de data/roadmap.md"
FULL_FIRST, FULL_ROWS, FULL_WIDTHS = 6, 2000, (21, 240, 300, 80, 900)
VISUAL_ROWS = 400
FULL_HEADER = ("Seção", "Assunto", "Tipo", "Texto")


def split_visuals(sheet):
    """Na 1ª vez, a aba com as tabelas vira "… (detalhe)", oculta, e a visual ocupa o lugar.

    Renomear preserva as fórmulas do Painel. Um pedido só por planilha: ou muda tudo, ou nada."""
    sheets = {x["properties"]["title"]: x["properties"]
              for x in sheet.fetch_sheet_metadata()["sheets"]}
    requests, added = [], 0
    for tab in visuals.VISUALS:
        if detail_name(tab) not in sheets:
            requests.append({"updateSheetProperties": {
                "properties": {"sheetId": sheets[tab]["sheetId"], "title": detail_name(tab),
                               "hidden": True}, "fields": "title,hidden"}})
        elif tab in sheets:
            continue
        old = sheets.get(tab) or sheets[detail_name(tab)]
        requests.append({"addSheet": {"properties": {
            "title": tab, "index": old["index"] + added,  # cada aba nova empurra as seguintes
            **({"tabColor": old["tabColor"]} if "tabColor" in old else {}),
            "gridProperties": {"rowCount": VISUAL_ROWS, "columnCount": 14,
                               "frozenRowCount": 3, "hideGridlines": True}}}})
        added += 1
    if requests:
        sheet.batch_update({"requests": requests})


def prepare_sheets(sheet):
    """Cria o que faltar: abas visuais, aba FULL e aviso de edição. Devolve {aba: id}."""
    split_visuals(sheet)
    sheets = sheet.fetch_sheet_metadata()["sheets"]
    ids = {x["properties"]["title"]: x["properties"]["sheetId"] for x in sheets}
    if FULL not in ids:
        reply = sheet.batch_update({"requests": [{"addSheet": {"properties": {
            "title": FULL, "gridProperties": {
                "rowCount": FULL_ROWS, "columnCount": len(FULL_WIDTHS),
                "frozenRowCount": FULL_FIRST - 1, "hideGridlines": True}}}}]})
        ids[FULL] = reply["replies"][0]["addSheet"]["properties"]["sheetId"]
        sheet.batch_update({"requests": full_format(ids[FULL])})
    guarded = {x["properties"]["title"] for x in sheets
               if any(p.get("description") == GUARD for p in x.get("protectedRanges", []))}
    requests = [{"addProtectedRange": {"protectedRange": {
        "range": {"sheetId": ids[tab]}, "description": GUARD, "warningOnly": True}}}
        for tab in (*TABS, *visuals.VISUALS, FULL) if tab not in guarded]
    if requests:
        sheet.batch_update({"requests": requests})
    return ids


def full_format(sheet_id):
    """Mesmo visual das outras abas."""
    def paint(first, last, background, color, size, bold):
        return {"repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": first - 1, "endRowIndex": last,
                      "startColumnIndex": 1, "endColumnIndex": len(FULL_WIDTHS)},
            "cell": {"userEnteredFormat": {
                "backgroundColor": rgb(background), "wrapStrategy": "WRAP",
                "verticalAlignment": "MIDDLE",
                "padding": {"top": 6, "bottom": 6, "left": 8, "right": 8},
                "textFormat": {"foregroundColor": rgb(color), "fontFamily": "Inter",
                               "fontSize": size, "bold": bold}}},
            "fields": "userEnteredFormat(backgroundColor,wrapStrategy,verticalAlignment,"
                      "padding,textFormat)"}}

    merges = [{"mergeCells": {"range": cell_range(sheet_id, row, 1, len(FULL_WIDTHS) - 1),
                              "mergeType": "MERGE_ALL"}} for row in (2, 3)]
    widths = [{"updateDimensionProperties": {
        "range": {"sheetId": sheet_id, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
        "properties": {"pixelSize": width}, "fields": "pixelSize"}}
        for i, width in enumerate(FULL_WIDTHS)]
    return [*merges, *widths,
            paint(2, 2, "#0f172a", "#f8fafc", 16, True),
            paint(3, 3, "#0f172a", "#ccd4e0", 10, False),
            paint(FULL_FIRST - 1, FULL_FIRST - 1, "#0f172a", "#f8fafc", 10, True),
            paint(FULL_FIRST, FULL_ROWS, "#ffffff", "#0f172a", 10, False)]


def write(sheet, plan, roadmap):
    plans, note_rows = plan
    capacity = FULL_ROWS - FULL_FIRST + 1
    if len(roadmap.full) > capacity:
        raise SyncError(f"O roadmap tem mais de {capacity} linhas de texto. Aumente FULL_ROWS.")
    news, synced = roadmap.news, roadmap.cells[PANEL, "B3"]
    canvases = visuals.draw(roadmap.rows, roadmap.cards, synced, news and news.rows,
                            news.day if news else "")
    for tab, canvas in canvases.items():
        if canvas.row > VISUAL_ROWS:
            raise SyncError(f'Aba "{tab}" passou de {VISUAL_ROWS} linhas. Aumente VISUAL_ROWS.')
    ids = prepare_sheets(sheet)
    insert_rows(sheet, ids, plans)

    def shift(tab, row):
        return row + sum(p.insert for p in plans if p.block.tab == tab and p.header_row < row)

    # Uma chamada só, com as linhas que sobraram em branco: ou grava tudo, ou nada.
    data = [{"range": f"'{tab}'!{cell}", "values": [[text]]}
            for (tab, cell), text in roadmap.cells.items()]
    requests = []
    if news:
        data[0]["values"] = [[f"{synced}\n{news_line(news)}"]]  # data[0] é a B3 do Painel
        requests.append({"updateDimensionProperties": {
            "range": {"sheetId": ids[PANEL], "dimension": "ROWS", "startIndex": 2, "endIndex": 3},
            "properties": {"pixelSize": 44}, "fields": "pixelSize"}})
        requests += paint_news(ids[FULL], FULL_FIRST, 4, 4, news.full, capacity)
    for note, row, text in zip(NOTES, note_rows, roadmap.notes):
        row = shift(note.tab, row)
        data.append({"range": f"'{note.tab}'!{note.col}{row}", "values": [[text]]})
        requests += note_looks(ids[note.tab], note, row, text)
    for item in plans:
        block, cols = item.block, item.block.cols
        first = shift(block.tab, item.header_row) + 1
        total = item.capacity + item.insert
        rows = item.rows + [[""] * len(cols)] * (total - len(item.rows))
        # None = não mexer: são as células escondidas pela mesclagem.
        values = [[row[cols.index(c)] if c in cols else None for c in range(cols[0], cols[-1] + 1)]
                  for row in rows]
        data.append({"range": f"'{block.tab}'!{chr(65 + cols[0])}{first}:"
                              f"{chr(65 + cols[-1])}{first + total - 1}", "values": values})
        requests += looks(ids[block.tab], block, first, item.rows)
        if news and block.mark is not None:
            col = cols[block.mark]
            requests += paint_news(ids[block.tab], first, col, col, news.rows[block.name], total)
    full = roadmap.full + [[""] * 4] * (capacity - len(roadmap.full))
    data += [{"range": f"'{FULL}'!B2", "values": [["Roadmap completo — AYA"]]},
             {"range": f"'{FULL}'!B3", "values": [[roadmap.cells[PANEL, "B3"]]]},
             {"range": f"'{FULL}'!B{FULL_FIRST - 1}:E{FULL_ROWS}",
              "values": [list(FULL_HEADER), *full]}]
    requests.append(auto_height(ids[FULL], FULL_FIRST, len(roadmap.full)))
    sheet.values_batch_update({"valueInputOption": "RAW", "data": data})
    sheet.batch_update({"requests": requests})
    sheet.batch_update({"requests": [
        request for tab, canvas in canvases.items() for request in canvas.requests(ids[tab])]})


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
    print(roadmap.cells[PANEL, "B3"])
    if roadmap.news:
        print(news_line(roadmap.news))
    for block in BLOCKS:
        rows = roadmap.rows[block.name]
        print(f"\n{block.tab} · {block.name}: {len(rows)} linhas")
        for row in rows:
            print("  - " + " | ".join(str(c)[:60] for c in row[:3]))
    print(f"\nTextos fora das tabelas: {len(roadmap.notes)}")
    print(f"{FULL}: {len(roadmap.full)} linhas")
    for warning in roadmap.warnings:
        print(f"\nAviso: {warning}")


def print_plan(plans):
    print(f"\nAbas visuais, redesenhadas a cada sync: {', '.join(visuals.VISUALS)}")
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
        plan = build_plan(sheet, roadmap)
        print_plan(plan[0])
        if dry_run:
            print("\nDry run: nada foi gravado.")
            return
        write(sheet, plan, roadmap)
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
        past = versions()
        roadmap = parse_roadmap(ROADMAP.read_text(encoding="utf-8"), datetime.now(BRT),
                                past and past.changed)
        if past:
            roadmap = compare(roadmap, past)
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
