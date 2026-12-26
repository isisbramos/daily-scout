"""Abas visuais da planilha do roadmap: board de cards e trilhas por etapa.

Usado por sync_roadmap_sheets.py. Cada aba é redesenhada inteira a cada sync, a partir das
mesmas linhas que preenchem as tabelas de detalhe. Este módulo só monta os pedidos da API.
"""

import re
from datetime import date, timedelta

LABELS = {
    "📋": "Planejado", "🔨": "Em andamento", "🚢": "Mergeado, aguardando publicação",
    "📏": "Em produção, em medição", "🎯": "Avaliado", "✅": "Concluído",
    "⏳": "Aguardando decisão", "💤": "Pausado", "❌": "Descartado",
}
# Cores que a planilha já usava em cada estado: (fundo, texto).
CHIP_COLORS = {
    "📋": ("#f1f5f9", "#475569"), "🔨": ("#e0e7ff", "#3730a3"), "🚢": ("#cffafe", "#155e75"),
    "📏": ("#dbeafe", "#1e40af"), "🎯": ("#dcfce7", "#166534"), "✅": ("#dcfce7", "#166534"),
    "⏳": ("#fef3c7", "#92400e"), "💤": ("#fee2e2", "#991b1b"), "❌": ("#fee2e2", "#991b1b"),
}
NO_CHIP = ("#ffffff", "#0f172a")
DARK, LIGHT, MUTED, LINE = "#0f172a", "#f8fafc", "#64748b", "#e2e8f0"
DONE, TODO, WAITING, GREEN, WHITE = "#bbf7d0", "#f1f5f9", "#f59e0b", "#21c45e", "#ffffff"

# Destaque do que mudou no roadmap: 2 = na última atualização; 1 = antes, no mesmo dia.
# Lilás porque nenhum estado usa.
NEWS_COLORS = {0: WHITE, 1: "#fae8ff", 2: "#f0abfc"}

STAGES = (("📋", "Planejado"), ("🔨", "Fazendo"), ("🚢", "Mergeado"), ("📏", "Medindo"),
          ("🎯", "Avaliado"))
STAGE_OF = {icon: i for i, (icon, _) in enumerate(STAGES)} | {"⏳": 0, "✅": 4}
COLUMNS = (("⏳", "Aguardando"), ("📋", "Planejado"), ("🔨", "Em andamento"),
           ("🚢", "Mergeado"), ("📏", "Medindo"), ("🎯", "Avaliado"))


def split_icon(text):
    match = re.match(r"([^\w\s(]+)\s*(.*)", text)
    return (match.group(1).replace("\ufe0f", ""), match.group(2)) if match else ("", text)


def rgb(color):
    return {k: int(color[i:i + 2], 16) / 255 for k, i in (("red", 1), ("green", 3), ("blue", 5))}


def short(text, limit=62):
    """Título curto: corta no primeiro separador que deixe ao menos 10 caracteres."""
    # "#108, 09/12; falta…" → "falta…". Ponto de "v5.5" e de "ed. 242" não encerra a referência.
    text = re.sub(r"^#\d+(?:[^;.]|\.(?!\s)|(?<=ed)\.)*[;.]\s+", "", str(text))
    for match in re.finditer(r": | \(|\. | · |; ", text):
        head = text[:match.start()]
        whole = head.count("(") == head.count(")") and not re.search(r"\b(ed|art)$", head, re.I)
        if len(head) >= 10 and whole:
            text = head
            break
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    if re.match(r"\w*[._]\w", text):  # nome de arquivo ou de fonte
        return text
    return text[:1].upper() + text[1:]


def day(value):
    """Data serial da planilha → dd/mm/aaaa. Texto passa direto."""
    if isinstance(value, int):
        return f"{date(1899, 12, 30) + timedelta(days=value):%d/%m/%Y}"
    return value


def current_stage(state):
    """(etapa, ícone) do estado. Com mais de um ícone, vale o menos avançado."""
    found = [(STAGE_OF[icon], icon) for icon in STAGE_OF if icon in state]
    return min(found) if found else (None, split_icon(state)[0])


# ── Desenho ───────────────────────────────────────────────────────────────────


def style(background=WHITE, color=DARK, size=10, bold=False, align="LEFT", borders=None):
    return {
        "backgroundColor": rgb(background), "horizontalAlignment": align,
        "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP",
        "padding": {"top": 6, "bottom": 6, "left": 8, "right": 8},
        "textFormat": {"foregroundColor": rgb(color), "fontFamily": "Inter",
                       "fontSize": size, "bold": bold},
        **({"borders": borders} if borders else {})}


def edge(color, kind="SOLID"):
    return {"style": kind, "color": rgb(color)}


UNDERLINE = {"bottom": edge(LINE)}
GAPS = {side: edge(WHITE, "SOLID_THICK") for side in ("top", "bottom", "left", "right")}


class Canvas:
    """Grade em memória. Linhas e colunas em base 0; a coluna A é margem."""

    def __init__(self, title, subtitle, widths):
        self.widths = (21, *widths)
        self.cells, self.merges, self.heights = {}, [], {}
        self.notes = {}  # texto que aparece ao passar o mouse
        self.row = 1
        for text, size, color, bold, height in (
                (title, 16, LIGHT, True, 40),
                (subtitle, 10, "#ccd4e0", False, 26 + 18 * subtitle.count("\n"))):
            line = {"bottom": edge(GREEN, "SOLID_MEDIUM")} if text == subtitle else None
            self.span(1, len(self.widths) - 1, text, style(DARK, color, size, bold, borders=line))
            self.next(height)
        self.next(12)

    def put(self, col, text, fmt, runs=None, note=None):
        self.cells[self.row, col] = (str(text), fmt, runs)
        if note:
            self.notes[self.row, col] = note

    def span(self, first, last, text, fmt):
        for col in range(first, last + 1):
            self.put(col, text if col == first else "", fmt)
        if last > first:
            self.merges.append((self.row, first, last))

    def next(self, height=None):
        """Fecha a linha. Sem `height`, a altura se ajusta ao texto."""
        self.heights[self.row] = height
        self.row += 1

    def heading(self, text):
        self.next(14)
        self.span(1, len(self.widths) - 1, text, style(size=12, bold=True))
        self.next(32)

    def requests(self, sheet_id):
        """Limpa a aba e redesenha. Os textos vão como texto, nunca como fórmula."""
        whole = {"sheetId": sheet_id}
        fields = "userEnteredValue,userEnteredFormat,textFormatRuns,note"
        rows = []
        for r in range(self.row):
            line = []
            for c in range(len(self.widths)):
                text, fmt, runs = self.cells.get((r, c), ("", None, None))
                line.append({**({"userEnteredValue": {"stringValue": text}} if text else {}),
                             **({"userEnteredFormat": fmt} if fmt else {}),
                             **({"textFormatRuns": runs} if runs else {}),
                             **({"note": self.notes[r, c]} if (r, c) in self.notes else {})})
            rows.append({"values": line})

        def size(dimension, start, pixels):
            return {"updateDimensionProperties": {
                "range": {**whole, "dimension": dimension, "startIndex": start,
                          "endIndex": start + 1},
                "properties": {"pixelSize": pixels}, "fields": "pixelSize"}}

        return [
            {"unmergeCells": {"range": whole}},
            {"updateCells": {"range": whole, "fields": fields}},
            {"updateCells": {"start": {**whole, "rowIndex": 0, "columnIndex": 0},
                             "rows": rows, "fields": fields}},
            *({"mergeCells": {"range": {**whole, "startRowIndex": r, "endRowIndex": r + 1,
                                        "startColumnIndex": a, "endColumnIndex": b + 1},
                              "mergeType": "MERGE_ALL"}} for r, a, b in self.merges),
            *(size("COLUMNS", i, width) for i, width in enumerate(self.widths)),
            {"autoResizeDimensions": {"dimensions": {
                **whole, "dimension": "ROWS", "startIndex": 0, "endIndex": self.row}}},
            *(size("ROWS", r, height) for r, height in self.heights.items() if height)]


# ── Trilha ────────────────────────────────────────────────────────────────────

TRACK_WIDTHS = (330, 130, *[96] * len(STAGES), 380)
TRACK, NOTE = 3, 3 + len(STAGES)  # colunas da 1ª etapa e da observação


def trail(canvas, title, rows, news, headers=("Item", "Tipo", "Observação")):
    """Uma linha por item (nome, tipo, estado, observação), com a etapa atual acesa.

    `news` traz o nível de destaque de cada linha (ver NEWS_COLORS)."""
    canvas.heading(title)
    head = style(DARK, LIGHT, bold=True)
    canvas.put(1, headers[0], head)
    canvas.put(2, headers[1], head)
    for i, (icon, label) in enumerate(STAGES):
        canvas.put(TRACK + i, f"{icon} {label}", style(DARK, LIGHT, 9, True, "CENTER"))
    canvas.put(NOTE, headers[2], head)
    canvas.next(32)
    for (name, kind, state, note), new in zip(rows, news):
        canvas.put(1, short(name, 80), style(NEWS_COLORS[new], bold=True, borders=UNDERLINE),
                   note=details((headers[0], name), ("Estado", state), (headers[2], note)))
        canvas.put(2, short(kind, 40), style(color=MUTED, size=9, borders=UNDERLINE))
        canvas.put(NOTE, short(note, 110), style(color="#475569", size=9, borders=UNDERLINE))
        stage, icon = current_stage(state)
        if stage is None:  # pausado, descartado ou sem etapa: a faixa inteira diz o estado
            background, color = CHIP_COLORS.get(icon, (TODO, MUTED))
            canvas.span(TRACK, NOTE - 1, state,
                        style(background, color, 9, True, "CENTER", GAPS))
        else:
            for i in range(len(STAGES)):
                text, background, color = "", DONE if i < stage else TODO, DARK
                if i == stage:
                    text, color = f"{icon} aqui", WHITE
                    background = CHIP_COLORS[icon][1]
                    if icon == "⏳":
                        text, background, color = "⏳ decisão", WAITING, DARK
                    elif icon in "🎯✅":
                        text = f"{icon} feito"
                canvas.put(TRACK + i, text, style(background, color, 9, True, "CENTER", GAPS))
        canvas.next()


# ── Cards ─────────────────────────────────────────────────────────────────────


def details(*pairs):
    """Segunda camada: o texto inteiro do roadmap, em blocos "Rótulo: texto"."""
    return "\n\n".join(f"{label}: {text}" for label, text in pairs if text not in ("", "—"))


def card(canvas, col, title, detail, icon, new=0, note=None):
    """Card numa célula só: título em negrito e o detalhe embaixo."""
    text = f"{title}\n{detail}" if detail else title
    color = CHIP_COLORS.get(icon, NO_CHIP)[1]
    line = edge("#cbd5e1")
    fmt = style(NEWS_COLORS[new], bold=True, borders={"left": edge(color, "SOLID_THICK"),
                                                      "top": line,
                                                      "right": line, "bottom": line})
    start = len(title.encode("utf-16-le")) // 2  # a API conta em UTF-16
    runs = [{"startIndex": 0, "format": {"bold": True}},
            {"startIndex": start, "format": {
                "bold": False, "fontSize": 9,
                "foregroundColor": rgb("#334155")}}] if detail else None
    canvas.put(col, text, fmt, runs, note)


def spaced(width, count):
    """Larguras de `count` colunas de cards com um respiro entre elas."""
    return tuple(w for i in range(count) for w in ((12, width) if i else (width,)))


def grid(canvas, title, cards, count):
    """Cards (título, detalhe, ícone, destaque) lado a lado, `count` por linha."""
    canvas.heading(title)
    for i in range(0, len(cards), count):
        for j, (title, detail, icon, new) in enumerate(cards[i:i + count]):
            card(canvas, 1 + 2 * j, short(title, 58),
                 "" if detail in ("", "—") else short(detail, 60), icon, new,
                 details(("Item", title), ("Detalhe", detail)))
        canvas.next(76)
        canvas.next(8)


def board(rows, cards, news, subtitle, changes, changes_news):
    """`cards`: (título, o que é, o que falta) de cada linha, ou None se o roadmap não tiver."""
    columns = {icon: [] for icon, _ in COLUMNS}
    stopped = []
    for (_, state, name, published, step), text, new in zip(rows, cards, news):
        icon = split_icon(state)[0]
        icon = "🎯" if icon == "✅" else icon
        title, what, now = text or (short(name, 58), "", short(step, 60))
        columns.get(icon, stopped).append((
            title, "\n".join(x for x in (what, f"→ Agora: {now}") if x), icon, new,
            details(("Iniciativa", name), ("Estado", state), ("1ª publicação real", published),
                    ("Próximo passo", step))))
    canvas = Canvas("Quadro Geral", subtitle, spaced(215, len(COLUMNS)))
    for i, (icon, label) in enumerate(COLUMNS):
        canvas.put(1 + 2 * i, f"{icon} {label} · {len(columns[icon])}",
                   style(*CHIP_COLORS[icon], 11, True))
    canvas.next(36)
    canvas.next(8)
    for r in range(max(map(len, columns.values()), default=0)):
        for i, (icon, _) in enumerate(COLUMNS):
            if r < len(columns[icon]):
                card(canvas, 1 + 2 * i, *columns[icon][r])
        canvas.next()
        canvas.next(8)
    if stopped:
        canvas.heading("Fora do fluxo")
        for i, item in enumerate(stopped):
            card(canvas, 1 + 2 * (i % len(COLUMNS)), *item)
            if (i + 1) % len(COLUMNS) == 0 or i + 1 == len(stopped):
                canvas.next()
                canvas.next(8)
    canvas.heading("O que mudou recentemente")
    last = 2 * len(COLUMNS) - 1
    for (when, change, state, _), new in zip(changes, changes_news):
        canvas.put(1, day(when), style(color=MUTED, borders=UNDERLINE))
        canvas.span(2, last - 3, short(change, 110),
                    style(NEWS_COLORS[new], bold=True, borders=UNDERLINE))
        canvas.notes[canvas.row, 2] = change
        canvas.span(last - 2, last, state,
                    style(*CHIP_COLORS.get(split_icon(state)[0], NO_CHIP), 9, True,
                          borders=UNDERLINE))
        canvas.next(34)
    return canvas


# ── Abas ──────────────────────────────────────────────────────────────────────

BOARD, STAGE = "Quadro Geral", "Etapa 14 & Fila"
FRONTS, BETS, HISTORY = "Frentes Ativas", "Apostas & Descartados", "Histórico & Balanço"
VISUALS = (BOARD, STAGE, FRONTS, BETS, HISTORY)


def detail_name(tab):
    """Aba com as tabelas completas, que alimenta as fórmulas do Painel."""
    return f"{tab} (detalhe)"


def legend(news, day):
    """Diz quantos itens mudaram e o que a cor significa."""
    latest, earlier = news.count(2), news.count(1)
    parts = ["Nada mudou nesta aba na última atualização"]
    if latest:
        parts = [f"🟣 Em lilás: {latest} {'item mudou' if latest == 1 else 'itens mudaram'} "
                 "na última atualização"]
    if earlier:
        parts.append(f"Lilás claro: {earlier} {'mudou' if earlier == 1 else 'mudaram'} "
                     f"antes, em {day}")
    return " · ".join(parts)


def draw(rows, cards, synced, news=None, since=""):
    """{aba: Canvas} a partir das linhas de cada tabela (nome do bloco → linhas).

    `news`: nome do bloco → nível de destaque de cada linha; None se não há com o que comparar."""
    def sub(*blocks):
        line = f"{synced} · Passe o mouse sobre um item para ver o texto inteiro"
        return line if news is None else (
            f"{line}\n{legend([n for name in blocks for n in news[name]], since)}")

    new = news or {name: [0] * len(lines) for name, lines in rows.items()}

    stage = Canvas(STAGE, sub("Entregas da etapa 14", "T2", "Fila única"), TRACK_WIDTHS)
    trail(stage, "As 10 entregas da etapa 14" if len(rows["Entregas da etapa 14"]) == 10
          else "Entregas da etapa 14",
          [(name, "", state, done) for name, state, _, done in rows["Entregas da etapa 14"]],
          new["Entregas da etapa 14"], ("Entrega", "", "Para concluir"))
    stage.heading("T2 · Corroboração de evidências")
    for (name, *steps), mark in zip(rows["T2"], new["T2"]):
        stage.put(1, name, style(NEWS_COLORS[mark], bold=True, borders=UNDERLINE))
        spans = ((2, 3), (4, 5), (6, 7), (8, 8))
        for (a, b), label, text in zip(spans, ("Implementação", "Merge", "Validação", "Produção"),
                                       steps):
            stage.span(a, b, f"{label}\n{short(text, 60)}", style(TODO, size=9, borders=GAPS))
        stage.next(80)
    stage.heading("Fila única: uma mudança editorial por vez, nesta ordem")
    for (order, change, condition), mark in zip(rows["Fila única"], new["Fila única"]):
        # Ordem 0 é o que já está no ar; 1 é a próxima da fila.
        icon = {"0": "📏", "1": "🔨"}.get(str(order)[:1] if not isinstance(order, int)
                                         else str(order), "📋")
        stage.put(1, f"{order} · {short(change, 80)}" if isinstance(order, int)
                  else short(change, 80), style(*CHIP_COLORS[icon], bold=True, borders=GAPS))
        stage.span(2, NOTE, brief_line(condition),
                   style(NEWS_COLORS[mark], "#475569", 9, borders=UNDERLINE))
        stage.next()

    fronts = Canvas(FRONTS, sub(
        "Ordem de execução", "Frentes em curso", "Feedback da ed. 262", "Planejado",
        "Passos do deep dive", "Passos do LinkedIn"), TRACK_WIDTHS)
    trail(fronts, "Ordem de execução",
          [(what, step, state, then) for step, what, state, then in rows["Ordem de execução"]],
          new["Ordem de execução"],
          ("Frente", "Passo", "Para avançar"))
    trail(fronts, "Frentes em curso",
          [(name, "", state, step) for name, state, _, _, step in rows["Frentes em curso"]],
          new["Frentes em curso"],
          ("Frente", "", "Próximo passo"))
    trail(fronts, "Feedback de leitor da ed. 262", rows["Feedback da ed. 262"],
          new["Feedback da ed. 262"])
    trail(fronts, "Planejado", rows["Planejado"], new["Planejado"], ("Item", "Tipo", "Depende de"))
    trail(fronts, "Deep dive autônomo",
          [(what, step, state, note) for step, what, state, note in rows["Passos do deep dive"]],
          new["Passos do deep dive"],
          ("Entrega", "Passo", "Observação"))
    trail(fronts, "Post pessoal no LinkedIn",
          [(what, f"Etapa {n}", state, note)
           for n, what, state, note in rows["Passos do LinkedIn"]],
          new["Passos do LinkedIn"],
          ("Ação", "Etapa", "Observação"))

    bets = Canvas(BETS, sub("Frentes futuras", "Apostas", "Pausados e descartados",
                            "Propostas técnicas"), spaced(290, 4))
    grid(bets, "Frentes futuras", [(name, re.sub(r"^.*?(?:implementação|#\d+)\. ", "", scope),
                                    split_icon(state)[0], mark)
                                   for (name, state, scope), mark in
                                   zip(rows["Frentes futuras"], new["Frentes futuras"])], 4)
    grid(bets, "Apostas (não decididas)",
         [(name, gate, "⏳", mark) for (name, _, gate), mark in
          zip(rows["Apostas"], new["Apostas"])], 4)
    grid(bets, "Pausados e descartados",
         [(f"{split_icon(state)[0]} {name}", why, split_icon(state)[0], mark)
          for (name, state, why), mark in
          zip(rows["Pausados e descartados"], new["Pausados e descartados"])], 4)
    grid(bets, "Propostas técnicas",
         [(name, benefit, "📋", mark) for (name, benefit, _), mark in
          zip(rows["Propostas técnicas"], new["Propostas técnicas"])], 4)

    past = Canvas(HISTORY, sub("Balanço", "Entregas", "Frente editorial PM",
                               "Feedback das ed. 245–260"), TRACK_WIDTHS)
    past.heading("Balanço editorial")
    for (name, evidence, reading, step), mark in zip(rows["Balanço"], new["Balanço"]):
        past.span(1, 2, name, style(NEWS_COLORS[mark], bold=True, borders=UNDERLINE))
        past.span(3, NOTE, brief_line(evidence or reading or step, 230),
                  style(color="#475569", size=9, borders=UNDERLINE))
        past.next(48)
    trail(past, "Linha do tempo das entregas",
          [(name, day(when), state, note) for when, state, name, note in
           reversed(rows["Entregas"])], new["Entregas"][::-1], ("Entrega", "Data", "Aprendizado"))
    trail(past, "Frente editorial PM",
          [(name, day(when), state, note) for when, name, state, note in
           reversed(rows["Frente editorial PM"])], new["Frente editorial PM"][::-1],
          ("Passo", "Data", "Observação"))
    trail(past, "Feedback das ed. 245–260", rows["Feedback das ed. 245–260"],
          new["Feedback das ed. 245–260"])

    states, recent = "Quadro por estado", "O que mudou recentemente"
    return {BOARD: board(rows[states], cards, new[states], sub(states, recent), rows[recent],
                         new[recent]),
            STAGE: stage, FRONTS: fronts, BETS: bets, HISTORY: past}


def brief_line(text, limit=150):
    """Frases inteiras até o limite; se nem a primeira couber, corta com reticências."""
    out = ""
    for sentence in re.split(r"(?<=[.!?])(?<!\bed\.)\s+(?=[A-ZÀ-Ú0-9])", text):
        if out and len(out) + len(sentence) > limit:
            break
        out = f"{out} {sentence}".strip()
    return out if len(out) <= limit else out[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
