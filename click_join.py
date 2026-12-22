"""
AYA — Click Joiner

Traz os cliques por notícia (aba `clicks` da planilha de feedback) para o repo, como o
feedback_join.py faz com os votos.

O repo é público. Por isso a saída é dividida em duas:
  - memory/editions.jsonl (público) recebe só a ORDEM das notícias clicadas, sem números:
      "clicks_rank": [["r2"], ["main", "q4"]]
    Cada grupo empata entre si; o primeiro é o mais clicado. Edição sem clique não ganha o campo.
  - --private-out (arquivo temporário do Actions, fora do git) recebe os totais, que vão só
    no painel por e-mail da Isis (report_email.py).
Horário, user agent, público e URL da planilha não saem daqui. O log do Actions também é
público: não imprima totais.

Id da notícia (vem do filtro `track` em templates/email.html): main, q1.. (quick finds),
l1.. (Lançamentos), r1.. (Radar), numerados a partir de 1.

O que é descartado:
  - linha de teste, edição fora da memória ou id que não existe naquela edição;
  - user agent de robô declarado;
  - rajada: 3 ou mais notícias da mesma edição em até 10 s (scanner de e-mail abrindo tudo);
  - repetição: a mesma notícia aberta de novo com o mesmo user agent conta uma vez.

Caveats: a planilha mistura cliques da Isis e de leitores; um scanner que abre um link só
passa pelo filtro; duas pessoas com o mesmo user agent contam como uma.

Uso:
  python click_join.py                          # lê a planilha
  python click_join.py --csv-file clicks.csv    # CSV baixado manualmente
  python click_join.py --dry-run                # não grava nada
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import logging
import os
import re
from collections import Counter
from datetime import datetime

from feedback_join import EDITIONS_PATH, ROOT, SHEET_ID, fetch_csv, load_editions, write_editions

logger = logging.getLogger("click-join")

# headers=0: a aba não tem cabeçalho; sem isso o gviz pode tratar a 1ª linha como um.
CLICKS_CSV_URL = (
    f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet=clicks&headers=0"
)
LABELS_DIR = os.path.join(ROOT, "debug")

ITEM_ID = re.compile(r"main|([qlr])([1-9])")
BOT_UA = re.compile(r"bot\b|crawl|spider|headless|python|curl|wget|preview|scanner", re.I)
BURST_SECONDS = 10
BURST_ITEMS = 3
MAX_RADAR = 9  # o Radar não fica no editions.jsonl; aceita r1 a r9


def parse_clicks(raw: str) -> list[dict]:
    """CSV da aba → [{at, edition, item, ua}]. Colunas do Apps Script (logClick_):
    timestamp, edição, id, público, fonte, claim_status, url, user agent."""
    clicks = []
    for row in csv.reader(io.StringIO(raw)):
        if len(row) < 3 or not ITEM_ID.fullmatch(row[2].strip()):
            continue
        try:
            at = datetime.fromisoformat(row[0].strip().replace("Z", "+00:00")).timestamp()
            edition = int(float(row[1]))
        except (ValueError, OverflowError):
            continue
        clicks.append({"at": at, "edition": edition, "item": row[2].strip(),
                       "ua": row[7].strip() if len(row) > 7 else ""})
    return clicks


def drop_noise(clicks: list[dict]) -> list[dict]:
    """Tira robôs declarados, rajadas e repetições."""
    clicks = sorted((c for c in clicks if not BOT_UA.search(c["ua"])), key=lambda c: c["at"])
    burst: set[int] = set()
    for i, first in enumerate(clicks):
        window = [j for j in range(i, len(clicks))
                  if clicks[j]["at"] - first["at"] <= BURST_SECONDS
                  and clicks[j]["edition"] == first["edition"]]
        if len({clicks[j]["item"] for j in window}) >= BURST_ITEMS:
            burst.update(window)
    seen, kept = set(), []
    for i, c in enumerate(clicks):
        key = (c["edition"], c["item"], c["ua"])
        if i not in burst and key not in seen:
            seen.add(key)
            kept.append(c)
    return kept


def edition_number(record: dict) -> int | None:
    digits = re.sub(r"\D", "", str(record.get("edition", "")))
    return int(digits) if digits else None


def item_exists(record: dict, item: str) -> bool:
    match = ITEM_ID.fullmatch(item)
    if not match:
        return False
    if item == "main":
        return bool(record.get("main_find"))
    kind, index = match.group(1), int(match.group(2))
    limit = {"q": len(record.get("quick_finds") or []),
             "l": len(record.get("launches") or []), "r": MAX_RADAR}[kind]
    return index <= limit


def count_clicks(records: list[dict], clicks: list[dict]) -> dict[int, Counter]:
    """edição → Counter(item → cliques), só com notícias que existem na edição."""
    by_edition = {edition_number(r): r for r in records}
    totals: dict[int, Counter] = {}
    for c in clicks:
        record = by_edition.get(c["edition"])
        if record and item_exists(record, c["item"]):
            totals.setdefault(c["edition"], Counter())[c["item"]] += 1
    return totals


def rank(counts: Counter) -> list[list[str]]:
    """Ordem sem números: grupos do mais para o menos clicado; empate no mesmo grupo."""
    return [sorted(i for i, n in counts.items() if n == level)
            for level in sorted(set(counts.values()), reverse=True)]


def join_clicks(records: list[dict], totals: dict[int, Counter]) -> int:
    """Grava clicks_rank nos registros. Retorna quantos mudaram."""
    updated = 0
    for r in records:
        counts = totals.get(edition_number(r))
        if counts and r.get("clicks_rank") != rank(counts):
            r["clicks_rank"] = rank(counts)
            updated += 1
    return updated


def item_title(record: dict, item: str, labels_dir: str = LABELS_DIR) -> str:
    if item == "main":
        return (record.get("main_find") or {}).get("title") or "Achado do dia"
    kind, index = item[0], int(item[1:])
    if kind != "r":
        return record["quick_finds" if kind == "q" else "launches"][index - 1].get("title") or item
    # O título do Radar só existe nos rótulos P/T/C da edição.
    try:
        path = os.path.join(labels_dir, f"edition_{record['edition']}_labels.json")
        with open(path, encoding="utf-8") as f:
            for entry in json.load(f).get("items", []):
                if entry.get("field") == f"radar[{index - 1}]" and entry.get("title"):
                    return entry["title"]
    except (OSError, ValueError):
        pass
    return f"Radar, item {index}"


def private_rows(records: list[dict], totals: dict[int, Counter]) -> list[dict]:
    """Totais por notícia para o painel privado, do mais para o menos clicado."""
    rows = [{"clicks": n, "edition": r["edition"], "date": r.get("date", ""),
             "item": item, "title": item_title(r, item)}
            for r in records for item, n in totals.get(edition_number(r), {}).items()]
    return sorted(rows, key=lambda x: (-x["clicks"], -int(edition_number(x)), x["item"]))


def main() -> None:
    p = argparse.ArgumentParser(description="Traz os cliques por notícia para a memória da AYA.")
    p.add_argument("--csv-url", default=CLICKS_CSV_URL)
    p.add_argument("--csv-file", help="CSV da aba clicks baixado manualmente")
    p.add_argument("--editions-file", default=EDITIONS_PATH)
    p.add_argument("--private-out", help="Onde gravar os totais (fora do repo)")
    p.add_argument("--dry-run", action="store_true", help="Não grava nada")
    args = p.parse_args()

    records = load_editions(args.editions_file)
    clicks = drop_noise(parse_clicks(fetch_csv(args.csv_url, args.csv_file)))
    totals = count_clicks(records, clicks)
    updated = join_clicks(records, totals)

    if args.dry_run:
        logger.info("[dry-run] cliques lidos; nada gravado.")
        return
    if args.private_out:
        with open(args.private_out, "w", encoding="utf-8") as f:
            json.dump(private_rows(records, totals), f, ensure_ascii=False)
    if updated:
        write_editions(args.editions_file, records)
    logger.info("Cliques lidos e ordem por edição em dia.")


if __name__ == "__main__":
    main()
