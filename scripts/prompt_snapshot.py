"""T1. Conferir a primeira solicitação de curadoria, sem SDK, rede ou envio.

Na raiz do projeto: python -m scripts.prompt_snapshot
Use --manifest para inspecionar impressões digitais, sem alterar a referência.
"""
from collections import Counter
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock, patch

import pipeline

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ROOT / "context/identidade/referencia/v1_items.json"
BASE = ROOT / "tests/fixtures/curation_v1.json"
CASES = ("direta", "inversa", "memoria_simulada")


class Captured(BaseException):
    """Interrompe a chamada antes da resposta, fora das retentativas do pipeline."""


class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        fixed = cls(2026, 11, 17, 11, tzinfo=timezone.utc)
        return fixed.astimezone(tz) if tz else fixed.replace(tzinfo=None)


def capture(case):
    if case not in CASES:
        raise ValueError(case)
    rows = json.loads(ITEMS.read_text(encoding="utf-8"))
    if len(rows) != 8:
        raise ValueError("Esperados oito objetos do conjunto v1")
    ordered = list(enumerate(rows, start=1))
    if case == "inversa":
        ordered.reverse()
    items = [
        pipeline.SourceItem(
            title=r["title"], url=r["url"], source_label=r["source"],
            source_id=r["source_id"], raw_score=r["score"], num_comments=r["comments"],
            cross_source_count=r["cross_source_count"], cross_source_ids=r["cross_source_ids"],
        ) for _, r in ordered
    ]
    history, headlines, context = [], [], {}
    if case == "memoria_simulada":
        history = [{"date": "2026-11-16", "edition": "T1",
                    "main_find": {"title": "Caso sintético de memória"}}]
        headlines = [{"edition": "T1", "headline": "Chamada sintética T1"}]
        context = {"raw_count": 12, "source_breakdown": dict(
            Counter(i.source_id for i in items + items[:4]))}

    config = json.loads((ROOT / "sources_config.json").read_text(encoding="utf-8"))
    sdk = Mock()
    create = sdk.OpenAI.return_value.chat.completions.create
    create.side_effect = Captured
    # O SDK é substituído antes do import local. Nenhuma credencial real é lida aqui.
    with (
        patch.dict(sys.modules, {"openai": sdk}),
        patch.object(pipeline, "DEEPSEEK_API_KEY", "offline"),
        patch.object(pipeline, "datetime", Clock),
        patch.object(pipeline, "load_config", return_value=config),
        patch.object(pipeline, "load_recent_editions", return_value=history),
        patch.object(pipeline, "load_recent_headlines", return_value=headlines),
        patch.object(pipeline.random, "shuffle", return_value=None),
        patch.object(pipeline.llm_usage, "track", lambda stage, fn, **kw: fn()),
    ):
        try:
            pipeline.curate_and_write(items, max_retries=1, **context)
        except Captured:
            pass
        else:
            raise RuntimeError("Curadoria terminou sem interceptação")
    create.assert_called_once()
    sdk.OpenAI.assert_called_once()
    return {
        "endpoint": sdk.OpenAI.call_args.kwargs["base_url"],
        "ordem": [f"{index:02}" for index, _ in ordered],
        "request": create.call_args.kwargs,
    }


def digest(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def manifest():
    result = {"itens": digest(json.loads(ITEMS.read_text(encoding="utf-8"))),
              "lancamentos": digest(json.loads((ROOT / "sources_config.json").read_text(
                  encoding="utf-8")).get("launches"))}
    for case in CASES:
        first = capture(case)
        if first != capture(case):
            raise RuntimeError(f"Montagem instável em {case}")
        request = first["request"]
        result[case] = {
            "ordem": first["ordem"], "modelo": request["model"],
            "mensagens": [digest(m) for m in request["messages"]],
            "solicitacao": digest(first),
        }
    return result


def main():
    current = manifest()
    if sys.argv[1:] == ["--manifest"]:
        print(json.dumps(current, indent=2))
        return
    expected = json.loads(BASE.read_text(encoding="utf-8"))["manifest"]
    if current != expected:
        changes = sorted(k for k in current.keys() | expected.keys()
                         if current.get(k) != expected.get(k))
        raise SystemExit("Revisar diferenças em " + ", ".join(changes))
    print("T1 OK · três cenários reproduzidos duas vezes.")


if __name__ == "__main__":
    main()
