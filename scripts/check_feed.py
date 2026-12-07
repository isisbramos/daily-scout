"""Confere se um feed RSS/Atom está vivo antes de virar fonte da AYA.

Uso:
    python scripts/check_feed.py https://tecnoblog.net/feed/
    python scripts/check_feed.py https://exemplo.com/feed --max-age-days 14

O que olha:
- se o feed responde e tem itens;
- data do item mais novo e do mais antigo;
- quantos itens caíram nas últimas 24h, 72h e 7 dias (para escolher `recency_hours`);
- 3 títulos de exemplo.

Reprova (exit 1) se não houver itens, se nenhum item tiver data ou se o mais novo tiver
mais de --max-age-days (padrão 30). Este é o caso do `meta_ai_blog` antigo: feed parado
desde mai/2023 e injetado no pool como se fosse novo (corrigido em 06/12/2026, PR #92).

Usa o mesmo `fetch_feed` do pipeline (mesmo User-Agent e timeout). Checklist completo
para mexer em fonte: ops/fontes.md.
"""

from __future__ import annotations

import argparse
import calendar
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sources.base import fetch_feed  # noqa: E402


def _entry_ts(entry) -> float | None:
    for key in ("published_parsed", "updated_parsed"):
        value = getattr(entry, key, None) or (entry.get(key) if hasattr(entry, "get") else None)
        if value:
            return float(calendar.timegm(value))
    return None


def summarize(entries, now: float | None = None) -> dict:
    now = now if now is not None else time.time()
    stamps = [t for t in (_entry_ts(e) for e in entries) if t is not None]
    def within(hours: int) -> int:
        return sum(1 for t in stamps if now - t <= hours * 3600)
    return {
        "items": len(entries),
        "dated": len(stamps),
        "newest_age_days": round((now - max(stamps)) / 86400, 1) if stamps else None,
        "oldest_age_days": round((now - min(stamps)) / 86400, 1) if stamps else None,
        "last_24h": within(24),
        "last_72h": within(72),
        "last_7d": within(168),
        "sample_titles": [getattr(e, "title", None) or e.get("title", "") for e in entries[:3]],
    }


def verdict(summary: dict, max_age_days: float) -> list[str]:
    problems = []
    if summary["items"] == 0:
        problems.append("feed sem itens")
    elif summary["dated"] == 0:
        problems.append("nenhum item tem data: o filtro de recência não funciona")
    elif summary["newest_age_days"] > max_age_days:
        problems.append(
            f"item mais novo tem {summary['newest_age_days']} dias (limite {max_age_days}): feed parado?"
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url")
    parser.add_argument("--max-age-days", type=float, default=30)
    args = parser.parse_args(argv)

    try:
        feed = fetch_feed(args.url)
    except Exception as err:
        print(f"REPROVADO: feed não respondeu ({err})")
        return 1

    s = summarize(feed.entries)
    print(f"Feed: {args.url}")
    print(f"Itens: {s['items']} (com data: {s['dated']})")
    print(f"Mais novo: {s['newest_age_days']} dias · mais antigo: {s['oldest_age_days']} dias")
    print(f"Nas últimas 24h: {s['last_24h']} · 72h: {s['last_72h']} · 7 dias: {s['last_7d']}")
    for title in s["sample_titles"]:
        print(f"  - {title}")

    problems = verdict(s, args.max_age_days)
    if problems:
        print("REPROVADO: " + "; ".join(problems))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
