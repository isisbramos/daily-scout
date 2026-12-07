"""Uso de tokens e latência de cada chamada de LLM da edição (passo 0 do marco agente).

Por quê: o código não registrava quanto cada edição gasta. Sem esse número, o teto de
buscas do deep dive (ver `data/roadmap.md`, marco agente) seria um chute. Este módulo
só mede: não muda prompt, não muda a edição.

Como funciona:
- `track(stage, fn)` cronometra a chamada e guarda o `usage` que a API devolve
  (prompt, completion, cache hit/miss da DeepSeek, quando vierem).
- Cada chamada vira uma linha `[USAGE]` no log do Actions.
- No fim da edição, `save()` grava `debug/edition_N_usage.json` (artifact do run) e
  acrescenta um resumo em `memory/llm_usage.jsonl` (commitado pelo workflow) para
  acompanhar a série.

Sem preço em dólar de propósito: a tabela de preço muda e não deve ficar escondida no
código. Custo = tokens daqui × preço vigente, conferido na hora da análise.

Falha aberta: qualquer erro aqui vira warning. Medir nunca derruba a edição.
"""

from __future__ import annotations

import json
import logging
import os
import time
from datetime import datetime, timezone

logger = logging.getLogger("daily-scout")

ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_JSONL = os.path.join(ROOT, "memory", "llm_usage.jsonl")

_USAGE_FIELDS = (
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "prompt_cache_hit_tokens",
    "prompt_cache_miss_tokens",
)

_calls: list[dict] = []


def reset() -> None:
    """Zera o registro (início de cada edição e nos testes)."""
    _calls.clear()


def calls() -> list[dict]:
    return list(_calls)


def _usage_dict(response) -> dict:
    usage = getattr(response, "usage", None)
    if usage is None:
        return {}
    out = {}
    for field in _USAGE_FIELDS:
        value = getattr(usage, field, None)
        if value is None and isinstance(usage, dict):
            value = usage.get(field)
        if isinstance(value, int):
            out[field] = value
    return out


def record(stage: str, response, elapsed_s: float, *, ok: bool = True, **extra) -> None:
    """Registra uma chamada. Nunca levanta exceção."""
    try:
        entry = {
            "stage": stage,
            "ok": ok,
            "latency_ms": int(round(elapsed_s * 1000)),
            **_usage_dict(response),
            **{k: v for k, v in extra.items() if v is not None},
        }
        _calls.append(entry)
        tokens = (
            f"prompt={entry.get('prompt_tokens', '?')} "
            f"completion={entry.get('completion_tokens', '?')} "
            f"cache_hit={entry.get('prompt_cache_hit_tokens', '?')}"
        )
        logger.info(f"[USAGE] stage={stage} ok={ok} {tokens} latency={entry['latency_ms']}ms")
    except Exception as err:  # pragma: no cover - defensivo
        logger.warning(f"[USAGE] falha ao registrar (não-bloqueante): {err}")


def track(stage: str, fn, **extra):
    """Executa `fn()` (a chamada à API), mede e devolve a resposta.

    Se a chamada levantar exceção, registra a tentativa como `ok=False` (sem tokens)
    e relança: o tratamento de erro do chamador continua igual.
    """
    start = time.perf_counter()
    try:
        response = fn()
    except Exception:
        record(stage, None, time.perf_counter() - start, ok=False, **extra)
        raise
    record(stage, response, time.perf_counter() - start, **extra)
    return response


def summary() -> dict:
    """Totais da edição, no geral e por etapa."""
    by_stage: dict[str, dict] = {}
    totals = {"calls": 0, "failed_calls": 0, "latency_ms": 0}
    for field in _USAGE_FIELDS:
        totals[field] = 0
    for c in _calls:
        s = by_stage.setdefault(
            c["stage"], {"calls": 0, "failed_calls": 0, "latency_ms": 0, **{f: 0 for f in _USAGE_FIELDS}}
        )
        for bucket in (s, totals):
            bucket["calls"] += 1
            bucket["failed_calls"] += 0 if c.get("ok", True) else 1
            bucket["latency_ms"] += c.get("latency_ms", 0)
            for field in _USAGE_FIELDS:
                bucket[field] += c.get(field, 0)
    return {"totals": totals, "by_stage": by_stage}


def save(edition: str, model: str, *, debug_dir: str | None = None,
         jsonl_path: str | None = DEFAULT_JSONL, pipeline_seconds: float | None = None) -> dict | None:
    """Grava o detalhe (debug) e o resumo (jsonl). Falha aberta."""
    try:
        snap = summary()
        record_ = {
            "edition": str(edition),
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "model": model,
            **({"pipeline_seconds": round(pipeline_seconds, 1)} if pipeline_seconds is not None else {}),
            **snap,
        }
        if debug_dir:
            os.makedirs(debug_dir, exist_ok=True)
            path = os.path.join(debug_dir, f"edition_{edition}_usage.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({**record_, "calls": calls()}, f, ensure_ascii=False, indent=2)
            logger.info(f"[USAGE] detalhe salvo: {path}")
        if jsonl_path:
            os.makedirs(os.path.dirname(jsonl_path), exist_ok=True)
            with open(jsonl_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record_, ensure_ascii=False) + "\n")
        t = snap["totals"]
        logger.info(
            f"[USAGE] edição {edition}: {t['calls']} chamadas, prompt={t['prompt_tokens']} "
            f"completion={t['completion_tokens']} latency={t['latency_ms']}ms"
        )
        return record_
    except Exception as err:
        logger.warning(f"[USAGE] falha ao salvar (não-bloqueante): {err}")
        return None
