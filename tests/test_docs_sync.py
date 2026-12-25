"""
Guarda contra drift entre sources_config.json e a contagem de fontes citada em
README.md. Sem isso, o número em prosa fica desatualizado silenciosamente
sempre que uma fonte é ligada/desligada/adicionada — foi exatamente o que já
aconteceu: o README dizia "31 fontes config-driven, 22 habilitadas" quando a
config real tinha 22 fontes, todas habilitadas (o 31 vinha de contar por
engano as chaves `_comment_*` do JSON como se fossem fontes).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.source_stats import real_sources

REPO_ROOT = Path(__file__).resolve().parent.parent


def _enabled_source_count() -> int:
    config = json.loads((REPO_ROOT / "sources_config.json").read_text(encoding="utf-8"))
    sources = real_sources(config)
    return sum(1 for v in sources.values() if v.get("enabled", True))


def test_readme_source_count_matches_config():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    match = re.search(r"sources/ \((\d+) fontes", readme)
    assert match, (
        "README.md não tem mais a linha 'sources/ (N fontes ...)' — "
        "atualize o regex deste teste para o novo formato"
    )

    readme_count = int(match.group(1))
    real_count = _enabled_source_count()
    assert readme_count == real_count, (
        f"README.md diz {readme_count} fontes mas sources_config.json tem "
        f"{real_count} habilitadas — rode `python scripts/source_stats.py` "
        f"e atualize o número no README"
    )


# ── [2026-12-07] Todos os lugares vivos que citam o número de fontes ──────────
# Em 07/12 o README dizia 27 (travado pelo teste acima), mas o site, o about,
# data/estado-atual.md e data/roadmap.md ainda diziam 23. Este teste cobre todos.
# Snapshot datado (ex.: "FIELD REPORT #241 · 18/11/2026 · 23 fontes") é histórico
# e fica de fora: a linha precisa ter um dos marcadores de SNAPSHOT_MARKERS.
# Processo completo para mexer em fonte: ops/fontes.md.

LIVE_FILES = [
    "README.md",
    "CLAUDE.md",
    "index.html",
    "about/index.html",
    "data/estado-atual.md",
    "data/roadmap.md",
]
SNAPSHOT_MARKERS = ("FIELD REPORT #",)
COUNT_PATTERNS = [
    # Subconjuntos ("4 fontes de lançamento") não são o total: ficam de fora.
    re.compile(r"\b(\d{1,3}) fontes\b(?! de lançamento| novas| de pesquisa| regionais| geográficas)"),
    re.compile(r"Fontes:\*\* (\d{1,3}) habilitadas"),
    re.compile(r"\b1 de (\d{1,3}) fontes\b"),
]
OFF_AXIS_PATTERNS = [
    re.compile(r"(\d+) estão fora do eixo"),
    re.compile(r"(\d+) intencionalmente (?:<em>)?fora"),
]


def _region_source_count() -> int:
    config = json.loads((REPO_ROOT / "sources_config.json").read_text(encoding="utf-8"))
    return sum(
        1 for v in real_sources(config).values()
        if v.get("enabled", True) and v.get("region")
    )


def _mentions(patterns):
    for rel in LIVE_FILES:
        for lineno, line in enumerate((REPO_ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
            if any(m in line for m in SNAPSHOT_MARKERS):
                continue
            for pat in patterns:
                for m in pat.finditer(line):
                    yield rel, lineno, int(m.group(1))


def test_every_live_source_count_matches_config():
    real = _enabled_source_count()
    wrong = [f"{rel}:{ln} diz {n}" for rel, ln, n in _mentions(COUNT_PATTERNS) if n != real]
    assert not wrong, (
        f"sources_config.json tem {real} fontes habilitadas, mas: {wrong}. "
        "Siga o checklist de ops/fontes.md."
    )


def test_off_axis_count_matches_sources_with_region():
    real = _region_source_count()
    wrong = [f"{rel}:{ln} diz {n}" for rel, ln, n in _mentions(OFF_AXIS_PATTERNS) if n != real]
    assert not wrong, (
        f"{real} fontes habilitadas têm `region` (fora do eixo US-EU), mas: {wrong}. "
        "Atualize o texto e a lista de nomes ao lado (index.html, about/index.html)."
    )


# ── [2026-12-25] Número sozinho em bloco de estatística ───────────────────────
# Em index.html o número ("23") e a palavra "Fontes" ficam em linhas separadas,
# então os padrões por linha acima não viam o bloco. Ficou em 23 de 18/11 a 25/12.
STAT_BLOCK = re.compile(
    r'class="stat-value">\s*(\d+)\s*</div>\s*<div class="stat-label">\s*Fontes', re.IGNORECASE
)


def test_stat_blocks_match_config():
    real = _enabled_source_count()
    wrong = []
    for rel in ("index.html", "about/index.html"):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        wrong += [f"{rel} bloco de estatística diz {m.group(1)}" for m in STAT_BLOCK.finditer(text)
                  if int(m.group(1)) != real]
    assert not wrong, f"sources_config.json tem {real} fontes habilitadas, mas: {wrong}."
