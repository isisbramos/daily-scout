"""Diagnóstico manual de RSS. Não inicia o pipeline e não envia e-mails."""
import json
import os
from pathlib import Path

from corroboration import enabled
from sources.reddit import RedditSource


def diagnose():
    if not enabled(dry_run=os.getenv("DRY_RUN", "").lower() == "true"):
        raise SystemExit("Exige DRY_RUN=true e AYA_T2_CORROBORATION=true.")
    config = json.loads((Path(__file__).resolve().parents[1] / "sources_config.json")
                        .read_text(encoding="utf-8"))["sources"]["reddit"]
    source = RedditSource(config)
    if not source.enabled or not source.subreddits:
        raise SystemExit("Reddit inativo ou nenhuma comunidade configurada.")
    source.diagnostics = []
    source.fetch()
    return source.diagnostics


if __name__ == "__main__":
    print(json.dumps(diagnose(), ensure_ascii=False, indent=2))
