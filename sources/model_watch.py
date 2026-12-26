"""
Vigia de modelos (26/12/2026): desligamentos e aumentos de preço já anunciados.

Estes avisos quase nunca viram post de blog: a empresa só atualiza uma tabela. Por isso a
fonte lê as páginas oficiais da OpenAI, da Anthropic e do Google, e devolve um item quando:
  - o aviso é novo (saiu ontem; o Google não publica a data do aviso); ou
  - faltam exatamente 30, 14 ou 3 dias para a data (configurável em `milestones`).

Não guarda estado: tudo sai da data que está na página. Falha aberta: uma página fora do ar
ou com outro formato gera WARNING e não derruba as outras nem a edição.

Não cobre: preço que muda sem aviso prévio e recursos de produto fora destas páginas
(ex.: o fim dos GPTs personalizados, avisado só na central de ajuda).
"""

from __future__ import annotations

import html
import logging
import re
import time
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser

import requests

from sources.base import DEFAULT_FEED_TIMEOUT, BaseSource, SourceItem, SourceRegistry

logger = logging.getLogger("daily-scout")

BRT = timezone(timedelta(hours=-3))

SHUTDOWN_PAGES = {
    "OpenAI": "https://developers.openai.com/api/docs/deprecations",
    "Anthropic": "https://platform.claude.com/docs/en/about-claude/model-deprecations",
    "Google": "https://aistudio.google.com/docs/deprecations",
}
PRICE_PAGES = {"Google": "https://aistudio.google.com/docs/pricing"}
DEFAULT_MILESTONES = (30, 14, 3)
MAX_NAMES_IN_TITLE = 4

_SNAPSHOT_RE = re.compile(r"-(?:\d{4}-\d{2}-\d{2}|\d{8}|\d{2}-\d{2}|\d{2}-\d{4})$")
_PRICE_CHANGE_RE = re.compile(
    r"\$([\d.]+)[^$]*? through ([A-Z][a-z]+ \d{1,2}, \d{4})\.?[^$]*\$([\d.]+)[^$]*? starting ([A-Z][a-z]+ \d{1,2}, \d{4})"
)


class _TableParser(HTMLParser):
    """Linhas de todas as tabelas da página, cada célula em texto puro."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            self._row.append(" ".join(" ".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def _fetch_page(url: str) -> str:
    resp = requests.get(url, timeout=DEFAULT_FEED_TIMEOUT,
                        headers={"User-Agent": "Mozilla/5.0 (compatible; DailyScoutBot/1.0)"})
    resp.raise_for_status()
    # As páginas do Google servem o conteúdo como markdown escapado (&lt;table&gt;).
    return html.unescape(resp.text) if "&lt;tr&gt;" in resp.text else resp.text


def _table_rows(page: str) -> list[list[str]]:
    parser = _TableParser()
    parser.feed(page)
    return parser.rows


def _parse_date(text: str) -> date | None:
    """Só data exata: "Not sooner than ..." e "To be announced" devolvem None."""
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text.strip().replace("Sept ", "Sep "), fmt).date()
        except ValueError:
            continue
    return None


def _split_names(cell: str) -> list[str]:
    names = [n.strip(" `") for n in cell.split(" , ")]
    base = [n for n in names if n and not _SNAPSHOT_RE.search(n)]
    # Só existe a versão datada (caso da Anthropic): fica o nome sem a data.
    return base or [_SNAPSHOT_RE.sub("", n) for n in names if n][:1]


def parse_shutdowns(page: str) -> dict[str, dict]:
    """{nome: {date, notice, replacement}} das tabelas de desligamento de uma página."""
    found: dict[str, dict] = {}
    cols: dict[str, int] | None = None
    for row in _table_rows(page):
        low = [c.lower() for c in row]
        # Igualdade no fim, não "contém": o Google escreve "No shutdown date announced" nas linhas.
        when = next((i for i, c in enumerate(low) if c.endswith(("shutdown date", "retirement date"))), None)
        if when is not None:
            name = next((i for i, c in enumerate(low) if i != when and ("model" in c or "affected" in c)), None)
            cols = None if name is None else {
                "date": when, "name": name, "size": len(row),
                "replacement": next((i for i, c in enumerate(low) if "replacement" in c), -1),
                "notice": next((i for i, c in enumerate(low) if c in ("notice date", "deprecated")), -1),
            }
            continue
        if not cols or len(row) != cols["size"]:
            continue
        day = _parse_date(row[cols["date"]])
        if day is None:
            continue
        for name in _split_names(row[cols["name"]]):
            entry = found.setdefault(name, {"date": day, "notice": None, "replacement": ""})
            if cols["notice"] >= 0:
                entry["notice"] = entry["notice"] or _parse_date(row[cols["notice"]])
            if cols["replacement"] >= 0:
                entry["replacement"] = entry["replacement"] or row[cols["replacement"]].replace("`", "")
    return found


def parse_price_changes(page: str) -> list[dict]:
    """Aumentos ou cortes com data marcada na página do Google ("$X through ... $Y starting ...").

    Cada seção "## Modelo" tem várias tabelas (padrão, lote, prioridade); vale a primeira."""
    changes = []
    for section in re.split(r"\n#{2,3} ", page)[1:]:
        name = section.split("\n", 1)[0].split("{", 1)[0].strip()
        prices: dict[str, tuple[str, str]] = {}
        day = None
        for row in _table_rows(section):
            kind = next((k for k in ("input", "output") if row and row[0].lower().startswith(f"{k} price")), None)
            match = _PRICE_CHANGE_RE.search(row[-1]) if kind and kind not in prices else None
            if match:
                prices[kind] = (match[1], match[3])
                day = _parse_date(match[4])
        if day and prices:
            changes.append({"name": name, "date": day, "prices": prices})
    return changes


def _join(names: list[str]) -> str:
    extra = len(names) - MAX_NAMES_IN_TITLE
    if extra > 0:
        return ", ".join(names[:MAX_NAMES_IN_TITLE]) + f" e mais {extra}"
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " e " + names[-1]


def _usd(value: str) -> str:
    return "US$ " + value.replace(".", ",")


@SourceRegistry.register
class ModelWatchSource(BaseSource):
    source_id = "model_watch"
    source_name = "Vigia de modelos (páginas oficiais)"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.milestones = set(self.config.get("milestones", DEFAULT_MILESTONES))

    def fetch(self) -> list[SourceItem]:
        today = datetime.now(BRT).date()
        items: list[SourceItem] = []
        for vendor, url in SHUTDOWN_PAGES.items():
            items += self._guarded(vendor, url, parse_shutdowns, self._shutdown_items, today)
        for vendor, url in PRICE_PAGES.items():
            items += self._guarded(vendor, url, parse_price_changes, self._price_items, today)
        return items

    def _guarded(self, vendor, url, parse, build, today) -> list[SourceItem]:
        try:
            page = _fetch_page(url)
            parsed = parse(page)
            # Página de preço sem mudança marcada é o normal; página sem nenhuma tabela, não.
            if not parsed and (parse is parse_shutdowns or not _table_rows(page)):
                logger.warning(f"  [{self.source_id}] {vendor}: página sem tabela reconhecida, confira {url}")
            return build(vendor, url, parsed, today)
        except Exception as e:
            logger.warning(f"  [{self.source_id}] {vendor}: falha em {url} — {e}")
            return []

    def _shutdown_items(self, vendor, url, parsed, today) -> list[SourceItem]:
        by_date: dict[date, list[tuple[str, dict]]] = {}
        for name, info in parsed.items():
            left = (info["date"] - today).days
            is_new = info["notice"] is not None and (today - info["notice"]).days == 1
            if left >= 0 and (left in self.milestones or is_new):
                by_date.setdefault(info["date"], []).append((name, info))
        items = []
        for day, group in sorted(by_date.items()):
            by_swap: dict[str, list[str]] = {}
            for name, info in group:
                if info["replacement"]:
                    by_swap.setdefault(info["replacement"][:160], []).append(name)
            swaps = "; ".join(f"{swap} (para {', '.join(names)})" for swap, names in by_swap.items())
            # Nome com espaço é recurso ou plano ("Self-serve fine-tuning API"), não modelo da API.
            names = [n if len(n) <= 70 else n[:70].rsplit(" ", 1)[0] + "…" for n, _ in group]
            where = "" if any(" " in n for n in names) else " da API"
            summary = f"Aviso da página oficial de desligamentos: {', '.join(n for n, _ in group)}. Data: {day:%d/%m/%Y}."
            if swaps:
                summary += f" Substituto recomendado: {swaps}."
            items.append(self._item(
                f"{vendor} desliga {_join(names)}{where} em {day:%d/%m/%Y}"
                f" ({self._left(day, today)})", summary, f"{url}?shutdown={day.isoformat()}"))
        return items

    def _price_items(self, vendor, url, parsed, today) -> list[SourceItem]:
        by_date: dict[date, list[dict]] = {}
        for change in parsed:
            if (change["date"] - today).days in self.milestones:
                by_date.setdefault(change["date"], []).append(change)
        items = []
        for day, group in sorted(by_date.items()):
            labels = {"input": "entrada", "output": "saída"}
            detail = "; ".join(
                f"{c['name']}: " + ", ".join(
                    f"{labels[k]} de {_usd(a)} para {_usd(b)}" for k, (a, b) in c["prices"].items())
                for c in group)
            items.append(self._item(
                f"{vendor} muda o preço de {_join([c['name'] for c in group])} em {day:%d/%m/%Y}"
                f" ({self._left(day, today)})",
                f"Página oficial de preços da API, por milhão de tokens, plano pago padrão. {detail}.",
                f"{url}?starting={day.isoformat()}"))
        return items

    @staticmethod
    def _left(day: date, today: date) -> str:
        n = (day - today).days
        return "hoje" if n == 0 else "falta 1 dia" if n == 1 else f"faltam {n} dias"

    def _item(self, title: str, summary: str, url: str) -> SourceItem:
        # no_excerpt: a página é uma tabela enorme; o trecho genérico só atrapalharia o resumo.
        return SourceItem(title=title, url=url, source_id=self.source_id, source_label=self.source_name,
                          timestamp=time.time(), category="ai", content_type="produto",
                          extra={"summary": summary, "no_excerpt": True})
