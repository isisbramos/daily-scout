"""Comparação offline com exemplos sintéticos. python -m scripts.t2_report DESTINO.html"""
from dataclasses import dataclass
from pathlib import Path
import os
import sys
from unittest.mock import patch

from jinja2 import Environment, FileSystemLoader
import corroboration as t2
from pipeline import check_highlight
from pre_filter import _dedup_by_url, _dedup_by_title_with_cross_source
from sources.base import SourceItem

# canal, origem revisada, alegação. "?" não oferece evidência verificável.
R = ("reddit", "A", "preço")
S = ("rss", "A", "preço")
B = ("rss", "B", "preço")
UNKNOWN = ("rss", "?", "preço")
KEEP, SWAP, STOP = "Manter", "Substituir", "Abster"


@dataclass(frozen=True)
class Case:
    name: str
    rows: tuple
    expected: str
    why: str
    alternatives: tuple = ("oficial",)
    duplicate: bool = False
    reverse: bool = False


CASES = (
    Case("Mesmo canal", (R, R), SWAP, "Dois posts do Reddit repetem a origem A."),
    Case("Comunicado reproduzido", (R, S), SWAP, "Reddit e RSS citam o mesmo comunicado A."),
    Case("Independência desconhecida", (R, UNKNOWN), SWAP, "O segundo canal não identifica a origem."),
    Case("Alegações diferentes", (R, ("rss", "B", "latência")), SWAP,
         "B verificou latência. O destaque trata de preço."),
    Case("Apuração independente", (R, B), KEEP, "A e B verificaram o preço de forma independente."),
    Case("Vencedor mudou", (B, R), KEEP, "O Reddit venceu por pontuação. A evidência de B deve sobreviver.", reverse=True),
    Case("URL repetida", (R, S), SWAP, "A mesma URL com rastreamento conta uma vez.", duplicate=True),
    Case("Fonte única", (R,), SWAP, "Reddit sozinho exige outra apuração."),
    Case("Fonte oficial", (("oficial", "A", "preço"),), KEEP,
         "A barreira especial não se aplica. A alegação continua atribuída a A."),
    Case("Substituto frágil", (R,), "Usar 2ª opção", "A primeira alternativa repete uma origem. Só a segunda passa.",
         ("reddit", "oficial")),
    Case("Sem alternativa", (R,), STOP, "A base mantém o item com aviso. A simulação deve parar.", ()),
    Case("Todas as alternativas falham", (R,), STOP, "A única alternativa também repete uma origem.", ("reddit",)),
)


def run(case, active):
    with patch.dict(os.environ, {t2.FLAG: str(active)}):
        trial = t2.enabled(dry_run=True)
        reviews = {} if trial else None
        items = []

        def group(title, rows, reverse=False, duplicate=False):
            raw = []
            for i, (channel, origin, claim) in enumerate(rows):
                url = f"https://{title}.example/{i}"
                if duplicate and i:
                    url = raw[0].url + "?utm_source=teste"
                raw.append(SourceItem(title, url, channel, channel, raw_score=i if reverse else 5-i))
                if trial and origin != "?":
                    reviews[url] = t2.Evidence(claim, origin, f"registro-{origin}", True)
            winner, = _dedup_by_title_with_cross_source(_dedup_by_url(raw), track_origins=trial)
            items.append(winner)
            return {"url": winner.url, "title": title, "source": winner.source_id}

        main = group("preco", case.rows, case.reverse, case.duplicate)
        quick = [group(f"alternativa{i}", (R, S) if channel == "reddit" else ((channel, "C", "oferta"),))
                 for i, channel in enumerate(case.alternatives)]
        urls = [q["url"] for q in quick]
        content = {"main_find": main, "quick_finds": quick}
        try:
            check_highlight(content, items, [], reviews=reviews)
        except t2.NoEligibleHighlight:
            result = STOP
        else:
            final = content["main_find"]["url"]
            result = KEEP if final == main["url"] else (SWAP if final == urls[0] else "Usar 2ª opção")
        item = items[0]
        return result, (item.cross_source_count, tuple(item.cross_source_ids)), t2.origins(item, reviews or {})


def compare():
    rows = []
    for case in CASES:
        before, circulation, _ = run(case, False)
        after, current, origins = run(case, True)
        ok = after == case.expected and circulation == current
        status = ("Ganho" if before != after else "Estável") if ok else (
            "Regressão" if before == case.expected or circulation != current else "Falha")
        rows.append(dict(case=case, before=before, after=after, count=current[0],
                         channels=current[1], origins=origins, status=status, ok=ok))
    return rows


def render(rows):
    env = Environment(loader=FileSystemLoader(Path(__file__).parent), autoescape=True)
    return env.get_template("t2_report.html.j2").render(
        rows=rows, passed=sum(r["ok"] for r in rows),
        baseline=sum(r["before"] == r["case"].expected for r in rows),
        gains=sum(r["status"] == "Ganho" for r in rows),
        losses=sum(r["status"] == "Regressão" for r in rows))


if __name__ == "__main__":
    rows = compare()
    Path(sys.argv[1]).write_text(render(rows), encoding="utf-8")
    if not all(row["ok"] for row in rows):
        sys.exit("T2: revisar falhas no relatório")
