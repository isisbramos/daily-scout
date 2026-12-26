"""Reconstrução dos totais da T2.3. Recebe artefatos locais, não consulta a rede."""
import json
from pathlib import Path
import re
import sys
import zipfile

from article_fetch import _should_skip

RUNS = {273: 50615989481, 274: 50784935881, 275: 51039411887, 276: 51314641818,
        277: 51570051661, 278: 51773786029, 279: 51937577549}


def single(pattern, log):
    hits = re.findall(pattern, log)
    if len(hits) != 1:
        raise ValueError(f"Log insuficiente ou ambíguo: {pattern}")
    return hits[0]


def measure(n, log, items, main_url):
    # Protocolo de 20–26/12: os dez primeiros antes do embaralhamento.
    offered = {i for i, row in enumerate(items[:10]) if not _should_skip(row["url"])}
    ok, tried, failed, skipped = map(int, single(
        r"Article excerpts: (\d+)/(\d+) ok, (\d+) sem texto, (\d+) pulados", log))
    if (len(offered) != tried or tried + skipped != 10 or ok + failed != tried
            or len(items) != int(single(r"→ Filtered: (\d+)", log))):
        raise ValueError("Totais não reconciliados")
    failures = re.findall(r"\[EXCERPT\] sem trecho: '(.{1,60}?)'(?: |$)", log, re.M)
    if len(failures) != failed:
        raise ValueError("Falhas sem identificação")
    for title in failures:
        indices = [i for i in offered if items[i]["title"][:60] == title]
        if len(indices) != 1:
            raise ValueError("Falha ambígua")
        offered.remove(indices[0])
    summaries = {i for i, row in enumerate(items) if (row.get("summary") or "").strip()}
    main, = [i for i, row in enumerate(items) if row["url"] == main_url]
    return dict(edition=n, run=RUNS[n], raw=int(single(r"Total raw items: (\d+)", log)),
                reddit=int(single(r" reddit: (\d+)", log)),
                url=int(single(r"After URL dedup: (\d+)", log)),
                title=int(single(r"After title dedup .+?: (\d+)", log)),
                recent=int(single(r"After recency filter: (\d+)", log)),
                diverse=int(single(r"After diversity enforcement: (\d+)", log)),
                candidates=len(items), summaries=len(summaries), excerpts=ok,
                failed=failed, skipped=skipped, both=len(summaries & offered),
                context=len(summaries | offered), missing=len(items)-len(summaries | offered),
                main_position=main+1, main_summary=main in summaries, main_excerpt=main in offered,
                grouped=sum(row["cross_source_count"] > 1 for row in items),
                distinct=sum(len(set(row["cross_source_ids"])) > 1 for row in items))


def reconstruct(folder):
    for n in RUNS:
        log = (folder / f"log{n}").read_text(encoding="utf-8")
        with zipfile.ZipFile(folder / f"debug{n}.zip") as archive:
            items = json.loads(archive.read(f"edition_{n}_items.json"))
            main = json.loads(archive.read(f"edition_{n}_curation.json"))["main_find"]
        yield measure(n, log, items, main["url"])


if __name__ == "__main__":
    print(json.dumps(list(reconstruct(Path(sys.argv[1]))), indent=2))
