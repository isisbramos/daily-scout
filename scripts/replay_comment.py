#!/usr/bin/env python3
"""Monta o comentário do replay de prompt para o PR (usado por .github/workflows/prompt-replay.yml).

Lê o JSON da rodada da main (base) e o do PR e escreve um Markdown curto: veredito em 1 linha,
tabela com as médias por execução e ⚠ nas métricas "mais alto é pior" que subiram.
Não chama LLM. Não cita o modelo (o comentário é público).

    python scripts/replay_comment.py base.json pr.json RUN_URL > comment.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.prompt_lint import HIGHER_IS_WORSE, METRICS  # noqa: E402

MARKER = "<!-- prompt-replay -->"


def _runs(result: dict) -> tuple[int, int]:
    fixtures = (result or {}).get("fixtures", {}).values()
    return sum(len(f.get("runs", [])) for f in fixtures), sum(f.get("failures", 0) for f in fixtures)


def build_comment(base: dict | None, pr: dict | None, run_url: str = "") -> str:
    lines = [MARKER, "## Replay do prompt (revisor, não bloqueia o merge)", ""]
    if not pr or not pr.get("mean"):
        lines.append("❌ O replay do PR não produziu resultado. Veja o log do run.")
        if run_url:
            lines.append(f"\n[Log do run]({run_url})")
        return "\n".join(lines) + "\n"

    base_mean = (base or {}).get("mean", {})
    worse, better = [], []
    rows = ["| Métrica (média por execução) | main | PR | Δ |", "| --- | ---: | ---: | ---: |"]
    for key, label in METRICS:
        now = pr["mean"].get(key, 0)
        before = base_mean.get(key, 0)
        delta = round(now - before, 2)
        flag = ""
        if key in HIGHER_IS_WORSE and delta > 0:
            flag = " ⚠"
            worse.append(label)
        elif key in HIGHER_IS_WORSE and delta < 0:
            better.append(label)
        rows.append(f"| {label} | {before} | {now} | {delta:+}{flag} |")

    if not base_mean:
        verdict = "⚪ Sem base para comparar (o replay da main falhou). Os números abaixo são só do PR."
    elif worse:
        verdict = f"⚠ Piorou em: {', '.join(worse)}. Leia as saídas antes de mergear; pode ser ruído do LLM."
    else:
        verdict = "✅ Sem regressão nas métricas do lint" + (f" (melhorou em: {', '.join(better)})." if better else ".")

    n_pr, f_pr = _runs(pr)
    n_base, f_base = _runs(base)
    lines += [verdict, "", *rows, "",
              f"Execuções: main {n_base} ({f_base} falhas) · PR {n_pr} ({f_pr} falhas). "
              "Entradas fixas em `tests/fixtures/replay/`. O lint mede regras conhecidas, não a qualidade editorial."]
    if run_url:
        lines.append(f"\nEdições geradas (antes e depois) no artifact `prompt-replay` do [run]({run_url}).")
    return "\n".join(lines) + "\n"


def _load(path: str) -> dict | None:
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.stdout.write(build_comment(_load(sys.argv[1]), _load(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else ""))
