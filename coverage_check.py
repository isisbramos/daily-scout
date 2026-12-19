"""Checagem de cobertura: o que aconteceu na semana e não chegou à curadoria.

O audit (audit_agent.py) só julga o que entrou nos itens pré-filtrados. Um lançamento
que nunca chegou ao pool (caso do Muse da Meta no Brasil, 03/12/2026) nunca aparece
como false negative. Este script olha de fora:

1. Busca manchetes da semana em agregadores (Google News RSS em pt-BR e en-US, por
   empresa, e as histórias mais votadas do HackerNews via Algolia).
2. Fica só com o que parece lançamento de big tech ou de ferramenta que o leitor usa
   (empresa conhecida + verbo de lançamento no título).
3. Cruza com os itens enviados à curadoria nas edições da janela
   (debug/edition_NNN_items.json) e com os itens publicados (memory/editions.jsonl).
4. Grava em debug/coverage_YYYYMMDD.json o que não casou com nada. O content_report.py
   lê esse arquivo e monta a seção "Cobertura".

Tooling: não chama LLM, não muda a edição. Não-fatal no workflow. O casamento é por
palavras do título, então a lista é de candidatos a conferir, não um veredito.

Uso:
    python coverage_check.py --days 7
    python coverage_check.py --days 7 --offline fixtures.json   # testes, sem rede
"""

from __future__ import annotations

import argparse
import glob
import json
import logging
import os
import re
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus

logger = logging.getLogger("coverage_check")

ROOT = os.path.dirname(os.path.abspath(__file__))
DEBUG_DIR = os.path.join(ROOT, "debug")
EDITIONS_PATH = os.path.join(ROOT, "memory", "editions.jsonl")
_BRT = timezone(timedelta(hours=-3))

# Empresas cujo lançamento muda decisão de quem constrói com IA. Chave = nome exibido,
# valor = termos que contam como menção no título (normalizados, sem acento).
COMPANIES: dict[str, list[str]] = {
    "OpenAI": ["openai", "chatgpt", "sora", "codex"],
    "Anthropic": ["anthropic", "claude"],
    "Google": ["google", "gemini", "deepmind", "notebooklm"],
    "Meta": ["meta", "llama", "whatsapp", "instagram"],
    "Microsoft": ["microsoft", "copilot"],
    "Apple": ["apple", "siri"],
    "Amazon": ["amazon", "aws", "alexa"],
    "Nvidia": ["nvidia"],
    "xAI": ["xai", "grok"],
    "Mistral": ["mistral"],
    "GitHub": ["github"],
    "Figma": ["figma"],
    "Notion": ["notion"],
    "Cursor": ["cursor"],
}

# Uma busca por empresa e idioma. Termos de produto entram na busca para pegar
# manchete que não cita a empresa ("Gemini ganha...").
NEWS_QUERIES: dict[str, str] = {
    "OpenAI": "OpenAI OR ChatGPT",
    "Anthropic": "Anthropic OR Claude",
    "Google": "Google Gemini",
    "Meta": "Meta IA OR \"Meta AI\"",
    "Microsoft": "Microsoft Copilot",
    "Apple": "Apple Intelligence OR Siri",
    "Amazon": "Amazon OR AWS AI",
    "Nvidia": "Nvidia",
    "GitHub": "GitHub Copilot",
}
NEWS_LOCALES = [
    # (hl, gl, ceid, verbo de lançamento usado na busca)
    ("pt-BR", "BR", "BR:pt-419", "lança"),
    ("en-US", "US", "US:en", "launches"),
]
GOOGLE_NEWS_URL = "https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={ceid}"
HN_URL = ("https://hn.algolia.com/api/v1/search?tags=story&hitsPerPage=100"
          "&numericFilters=created_at_i>{since},points>{min_points}")
HN_MIN_POINTS = 150

LAUNCH_WORDS = {
    # en
    "launch", "launches", "launched", "launching", "release", "releases", "released",
    "introduce", "introduces", "introduced", "introducing", "unveil", "unveils", "unveiled",
    "debut", "debuts", "announce", "announces", "announced", "rolls", "rolling", "rollout",
    "available", "ships", "adds", "brings", "expands",
    # pt
    "lanca", "lancou", "lancamento", "lancam", "anuncia", "anunciou", "apresenta",
    "apresentou", "libera", "liberou", "chega", "chegou", "disponivel", "estreia",
    "ganha", "ganhou", "traz", "amplia",
}
STOPWORDS = {
    "a", "an", "the", "of", "to", "in", "on", "for", "and", "or", "with", "its", "is",
    "are", "as", "at", "by", "from", "it", "that", "this", "now", "you", "your", "can",
    "o", "os", "as", "um", "uma", "de", "do", "da", "dos", "das", "e", "em", "no", "na",
    "nos", "nas", "para", "pra", "com", "por", "que", "se", "seu", "sua", "ao", "aos",
    "mais", "sobre", "agora", "brasil", "ia", "ai",
}
MATCH_THRESHOLD = 0.4    # sobreposição de palavras de conteúdo para contar como "a mesma notícia"
CLUSTER_THRESHOLD = 0.5  # para juntar manchetes repetidas de veículos diferentes
MAX_REPORTED = 15
# Uma notícia só conta como relevante se apareceu em pelo menos N veículos na semana.
# Na 1ª execução (19/12) sem esse corte, 349 manchetes "fora": a maioria era nota de
# um veículo só (atualização de app, rumor, review), não lançamento que muda decisão.
MIN_OUTLETS = 3
# Título com essas palavras não é lançamento, mesmo com "launches" ("launches probe").
NOT_LAUNCH_WORDS = {
    "probe", "investigation", "investigates", "lawsuit", "sues", "sued", "stock", "shares",
    "earnings", "layoffs", "rumor", "rumored", "leak", "leaked", "review", "hands-on",
    "investiga", "investigacao", "processo", "processa", "acoes", "demissoes", "rumor",
    "vazamento", "analise", "deal", "deals", "discount", "desconto", "oferta", "promocao",
}


# ── Texto ──────────────────────────────────────────────────────────────

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return text.lower()


def strip_publisher(title: str) -> str:
    """Google News termina o título com ' - Veículo'."""
    return re.sub(r"\s+[-–|]\s+[^-–|]{2,60}$", "", title or "").strip()


def tokens(title: str) -> set[str]:
    words = re.findall(r"[a-z0-9][a-z0-9\-\.]*[a-z0-9]|[a-z0-9]", normalize(title))
    return {w for w in words if w not in STOPWORDS}


def content_tokens(title: str) -> set[str]:
    """Palavras que identificam a notícia: sem stopwords e sem verbo de lançamento."""
    return tokens(title) - LAUNCH_WORDS


def companies_in(title: str) -> list[str]:
    toks = tokens(title)
    return [name for name, terms in COMPANIES.items() if toks & set(terms)]


def is_launch(title: str) -> bool:
    toks = tokens(title)
    return bool(companies_in(title)) and bool(toks & LAUNCH_WORDS) and not (toks & NOT_LAUNCH_WORDS)


_COMPANY_TERMS = {t for terms in COMPANIES.values() for t in terms}


def similarity(a: str, b: str) -> float:
    """Sobreposição de palavras de conteúdo (interseção / menor título).

    Interseção sobre o menor, e não Jaccard, porque manchete curta de agregador contra
    título longo do pool derrubava o Jaccard. Para não casar duas notícias diferentes
    da mesma empresa, exige 2 palavras em comum e pelo menos 1 que não seja nome de
    empresa ou produto da lista (ex.: "gpt-6", "muse").
    """
    ta, tb = content_tokens(a), content_tokens(b)
    if not ta or not tb:
        return 0.0
    shared = ta & tb
    if len(shared) < 2 and not (len(shared) == 1 and min(len(ta), len(tb)) == 1):
        return 0.0
    if not shared - _COMPANY_TERMS:
        return 0.0
    return len(shared) / min(len(ta), len(tb))


# ── Coleta (rede) ──────────────────────────────────────────────────────

def fetch_google_news(days: int) -> list[dict]:
    import feedparser  # dependência já do pipeline
    import requests

    out: list[dict] = []
    for company, q in NEWS_QUERIES.items():
        for hl, gl, ceid, verb in NEWS_LOCALES:
            query = f"({q}) {verb} when:{days}d"
            url = GOOGLE_NEWS_URL.format(q=quote_plus(query), hl=hl, gl=gl, ceid=ceid)
            try:
                resp = requests.get(url, timeout=20, headers={"User-Agent": "aya-coverage-check/1.0"})
                resp.raise_for_status()
            except Exception as e:  # noqa: BLE001 — uma busca falhar não derruba as outras
                logger.warning("Google News falhou (%s, %s): %s", company, hl, e)
                continue
            feed = feedparser.parse(resp.content)
            for entry in feed.entries:
                src = getattr(entry, "source", None)
                out.append({
                    "title": strip_publisher(entry.get("title", "")),
                    "url": entry.get("link", ""),
                    "outlet": (src.get("title") if isinstance(src, dict) else None) or "",
                    "published": entry.get("published", ""),
                    "origin": f"google_news:{hl}",
                })
            time.sleep(0.5)
    return out


def fetch_hn(days: int) -> list[dict]:
    import requests

    since = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())
    url = HN_URL.format(since=since, min_points=HN_MIN_POINTS)
    try:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        hits = resp.json().get("hits", [])
    except Exception as e:  # noqa: BLE001
        logger.warning("HN Algolia falhou: %s", e)
        return []
    return [{
        "title": h.get("title") or "",
        "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
        "outlet": "Hacker News",
        "published": h.get("created_at", ""),
        "origin": "hackernews",
        "points": h.get("points"),
    } for h in hits]


# ── Pool (o que a curadoria viu) ───────────────────────────────────────

def load_window(editions_path: str, days: int, now: datetime | None = None) -> list[dict]:
    """Edições cuja data cai nos últimos `days` dias."""
    now = now or datetime.now(_BRT)
    cutoff = (now - timedelta(days=days)).date()
    eds: list[dict] = []
    if not os.path.exists(editions_path):
        return eds
    with open(editions_path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                ed = json.loads(line)
            except json.JSONDecodeError:
                continue
            try:
                d = datetime.strptime(str(ed.get("date", ""))[:10], "%Y-%m-%d").date()
            except ValueError:
                continue
            if d > cutoff:
                eds.append(ed)
    return eds


def load_pool(editions: list[dict], debug_dir: str) -> tuple[list[str], list[str]]:
    """Títulos que a curadoria recebeu na janela + títulos publicados.

    Retorna (títulos, edições sem arquivo de itens). Sem o arquivo de itens só dá para
    comparar com o que foi publicado, e o relatório avisa.
    """
    titles: list[str] = []
    missing: list[str] = []
    for ed in editions:
        n = str(ed.get("edition", ""))
        path = os.path.join(debug_dir, f"edition_{n}_items.json")
        if os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    titles += [it.get("title", "") for it in json.load(f)]
            except (OSError, json.JSONDecodeError):
                missing.append(n)
        else:
            missing.append(n)
        for key in ("main_find",):
            if isinstance(ed.get(key), dict):
                titles.append(ed[key].get("title", ""))
        for key in ("quick_finds", "radar", "launches"):
            for it in ed.get(key) or []:
                if isinstance(it, dict):
                    titles.append(it.get("title", ""))
    return [t for t in titles if t], missing


# ── Cruzamento ─────────────────────────────────────────────────────────

def cluster(refs: list[dict]) -> list[dict]:
    """Junta a mesma notícia contada por veículos diferentes."""
    clusters: list[dict] = []
    for r in refs:
        for c in clusters:
            if similarity(r["title"], c["title"]) >= CLUSTER_THRESHOLD:
                c["outlets"].add(r.get("outlet") or r.get("origin", ""))
                break
        else:
            clusters.append({**r, "outlets": {r.get("outlet") or r.get("origin", "")}})
    for c in clusters:
        c["n_outlets"] = len(c.pop("outlets"))
    return clusters


def check(refs: list[dict], pool_titles: list[str]) -> dict:
    launches = [r for r in refs if r.get("title") and is_launch(r["title"])]
    clustered = cluster(launches)
    missed, covered = [], 0
    for c in clustered:
        best_title, best = "", 0.0
        for t in pool_titles:
            s = similarity(c["title"], t)
            if s > best:
                best_title, best = t, s
        if best >= MATCH_THRESHOLD:
            covered += 1
            continue
        missed.append({
            "title": c["title"],
            "url": c.get("url", ""),
            "companies": companies_in(c["title"]),
            "n_outlets": c["n_outlets"],
            "origin": c.get("origin", ""),
            "closest_in_pool": best_title if best > 0 else None,
            "closest_score": round(best, 2),
        })
    missed.sort(key=lambda m: (-m["n_outlets"], m["title"]))
    relevant = [m for m in missed if m["n_outlets"] >= MIN_OUTLETS]
    n_relevant_launches = sum(1 for c in clustered if c["n_outlets"] >= MIN_OUTLETS)
    return {
        "n_reference": len(refs),
        "n_launches": len(clustered),
        "n_covered": covered,
        "min_outlets": MIN_OUTLETS,
        "n_relevant_launches": n_relevant_launches,
        "n_relevant_covered": n_relevant_launches - len(relevant),
        "missed": relevant,
        "n_missed_single": len(missed) - len(relevant),
    }


def run(days: int, editions_path: str, debug_dir: str, offline: str | None = None) -> dict:
    if offline:
        with open(offline, encoding="utf-8") as f:
            refs = json.load(f)
    else:
        refs = fetch_google_news(days) + fetch_hn(days)
    editions = load_window(editions_path, days)
    pool, missing_items = load_pool(editions, debug_dir)
    result = check(refs, pool)
    result.update({
        "generated_at": datetime.now(_BRT).isoformat(timespec="minutes"),
        "days": days,
        "editions": [str(e.get("edition")) for e in editions],
        "editions_without_items": missing_items,
        "n_pool_titles": len(pool),
    })
    return result


def output_path(debug_dir: str, when: datetime | None = None) -> str:
    when = when or datetime.now(_BRT)
    return os.path.join(debug_dir, f"coverage_{when.strftime('%Y%m%d')}.json")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser(description="Checagem de cobertura da AYA (sem LLM).")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--editions-file", default=EDITIONS_PATH)
    p.add_argument("--debug-dir", default=DEBUG_DIR)
    p.add_argument("--offline", help="JSON com manchetes de referência (testes, sem rede)")
    args = p.parse_args()

    result = run(args.days, args.editions_file, args.debug_dir, args.offline)
    os.makedirs(args.debug_dir, exist_ok=True)
    path = output_path(args.debug_dir)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    logger.info("Cobertura: %d lançamentos na semana, %d cobertos, %d fora. Salvo em %s",
                result["n_launches"], result["n_covered"], len(result["missed"]), path)


if __name__ == "__main__":
    main()
