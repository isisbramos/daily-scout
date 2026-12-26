"""Dimensiona o JSON da T2.4 com arquivos locais. Não reconstrói julgamentos passados."""
import json
from pathlib import Path
import statistics
import sys
from timeit import repeat
from zipfile import ZipFile

from scripts.t2_coverage import RUNS
from sources.base import SourceItem
from t2_trace import Trace


def estimate(folder):
    config = json.loads((Path(__file__).resolve().parents[1] / "sources_config.json")
                        .read_text(encoding="utf-8"))
    communities = config["sources"]["reddit"]["subreddits"]
    sizes, times = [], []
    for n in RUNS:
        with ZipFile(folder / f"debug{n}.zip") as archive:
            rows = json.loads(archive.read(f"edition_{n}_items.json"))
            content = json.loads(archive.read(f"edition_{n}_curation.json"))
        items = [SourceItem("", r["url"], r["source_id"], "") for r in rows]

        def simulate():
            trace = Trace(str(n))
            trace.data["reddit"] = [{"community": name, "status": "unknown", "items": 0}
                                    for name in communities]
            trace.inputs(items, rows)
            # Somente a saída final foi arquivada. Repetir para estimar volume.
            for stage in ("model", "after_filters", "final"):
                trace.stage(stage, content)
            return trace.encode()

        sizes.append(len(simulate()))
        times.append(statistics.median(repeat(simulate, number=100, repeat=5)) * 10)
    return {"editions": len(sizes), "bytes_min": min(sizes), "bytes_max": max(sizes),
            "bytes_median": statistics.median(sizes),
            "bytes_365": round(statistics.median(sizes) * 365),
            "elapsed_ms_median": round(statistics.median(times), 3)}


if __name__ == "__main__":
    print(json.dumps(estimate(Path(sys.argv[1])), indent=2))
