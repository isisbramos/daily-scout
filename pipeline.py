"""
Daily Scout — Pipeline v5.3 (Multi-Source Architecture + Observability)
Correspondente: AYA (AI-powered field correspondent)
Stack: Multi-source (Reddit, HN, TechCrunch, Lobsters, RSS/blogs, config-driven) → Pre-Filter → DeepSeek → Jinja2 → Buttondown API

Arquitetura:
  sources/ (pluggable modules) → pre_filter.py → DeepSeek curadoria → Jinja2 render → Buttondown delivery
  Config-driven: sources_config.json controla tudo sem mudar código.
"""

from __future__ import annotations

import os
import random
import re
import sys
import json
import time
import logging
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

from llm_config import DEEPSEEK_MODEL, DEEPSEEK_EXTRA_BODY
import llm_usage
import corroboration
from sources.base import SourceRegistry, SourceItem, clean_summary
# Importar sources registra elas automaticamente no registry
import sources.reddit
import sources.hackernews
import sources.techcrunch
import sources.lobsters
import sources.rss_generic  # v5: AI lab blogs + geographic diversity sources
import sources.model_watch  # desligamentos e preços anunciados, nas páginas oficiais
import sources.huggingface_papers  # API JSON oficial — huggingface.co/papers não tem RSS
from pre_filter import run_pre_filter
from article_fetch import enrich_with_excerpts
from schemas import Reasoning, MainFind, QuickFind, RadarItem, Meta, CurationOutput
from delivery import send_via_buttondown, send_fallback
from coherence import note_main_swap, refresh_after_swaps, snapshot_items
from final_reviewer import run_final_review
from exceptions import FetchError, CurationError, DeliveryError
from memory_store import (
    load_recent_editions,
    load_recent_headlines,
    repeated_headline_expression,
    follow_up_exemptions,
    format_memory_block,
    build_memory_record,
    append_edition,
    check_repetition,
    find_clean_quick_find,
    find_eligible_quick_find,
    main_find_below_bar,
    promote_quick_find_to_main,
)
from vault_bridge import build_insight_note, write_to_outbox
from notices import load_pending_notice, mark_notice_sent

# ── Logging ──────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("daily-scout")

# ── Config ───────────────────────────────────────────────────────────
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
BUTTONDOWN_API_KEY = os.environ.get("BUTTONDOWN_API_KEY")
EDITION_NUMBER = os.environ.get("EDITION_NUMBER", "001")
FEEDBACK_BASE_URL = os.environ.get(
    "FEEDBACK_BASE_URL",
    "https://isisbramos.github.io/daily-scout/feedback.html",
)
AYA_AVATAR_URL = os.environ.get(
    "AYA_AVATAR_URL",
    "https://assineaya.com.br/brand-assets/persona-face-circular.jpg",
)
# Camada 2 (sinal por achado): se setado, embrulha os links dos achados num redirect
# rastreável que loga (edição, achado, atributos) e segue pra fonte. Vazio = links crus.
TRACK_BASE_URL = os.environ.get("TRACK_BASE_URL", "")
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"
SOCIAL_ENABLED = os.environ.get("SOCIAL_ENABLED", "false").lower() == "true"
# DEBUG_SAVE=true → salva curation output + pre-filter items em debug/ para o audit agent
DEBUG_SAVE = os.environ.get("DEBUG_SAVE", "false").lower() == "true"


def load_config() -> dict:
    """Carrega sources_config.json. Fallback pra defaults se não existir."""
    config_paths = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources_config.json"),
        "sources_config.json",
    ]
    for path in config_paths:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                config = json.load(f)
            logger.info(f"Config loaded: {path}")
            return config

    logger.warning("sources_config.json not found — using defaults")
    return {
        "sources": {
            "reddit": {"enabled": True, "weight": 1.0},
            "hackernews": {"enabled": True, "weight": 1.2},
        },
        "pre_filter": {"max_items_to_llm": 40},
        "scoring": {},
    }


MAX_FETCH_WORKERS = 10


# ── Fetch: all sources (config-driven) ──────────────────────────────
def fetch_all_sources(config: dict, *, trace=None) -> list[SourceItem]:
    """Instancia sources do config e faz fetch em paralelo, com graceful degradation.

    Cada source.safe_fetch() já isola exceção e tem timeout (ver sources/base.py::fetch_feed),
    então uma fonte lenta nunca trava mais que seu próprio timeout — e em paralelo, não soma
    esse tempo ao das outras 30 fontes.
    """
    logger.info("=" * 50)
    logger.info("PHASE 1: FETCH — collecting from all sources")
    logger.info("=" * 50)

    sources = SourceRegistry.create_sources(config)
    if trace is not None:
        for source in sources:
            if source.source_id == "reddit":
                source.diagnostics = trace.data["reddit"]
    logger.info(f"Active sources: {[s.source_id for s in sources]}")

    all_items: list[SourceItem] = []
    source_stats: dict[str, int] = {}

    with ThreadPoolExecutor(max_workers=min(MAX_FETCH_WORKERS, len(sources) or 1)) as executor:
        future_to_source = {executor.submit(source.safe_fetch): source for source in sources}
        for future in as_completed(future_to_source):
            source = future_to_source[future]
            try:
                items = future.result()
            except Exception as e:
                # safe_fetch() já não deveria deixar exceção escapar — mas se um bug
                # futuro numa source violar esse contrato, ele não pode arrastar as outras.
                logger.warning(f"  [{source.source_id}] safe_fetch() raised unexpectedly — {e}")
                items = []
            source_stats[source.source_id] = len(items)
            all_items.extend(items)

    logger.info(f"Total raw items: {len(all_items)}")
    for source in sources:
        logger.info(f"  {source.source_id}: {source_stats.get(source.source_id, 0)}")

    return all_items


# ── Pre-Filter ──────────────────────────────────────────────────────
def filter_items(items: list[SourceItem], config: dict) -> list[SourceItem]:
    """Aplica pre-filter layer: dedup, recency, scoring, token budget.

    Depois do pre-filter, busca o trecho do artigo dos itens do topo
    (sources_config.json → article_fetch). Falha aberta.
    """
    logger.info("=" * 50)
    logger.info("PHASE 2: PRE-FILTER — dedup, score, trim")
    logger.info("=" * 50)

    filtered = run_pre_filter(items, config, track_origins=corroboration.enabled(dry_run=DRY_RUN))
    enrich_with_excerpts(filtered, config.get("article_fetch"))
    return filtered


# ── Curate & Write: DeepSeek (structured output + anti-hallucination) ──
# Schemas importados de schemas.py

# ── Prompts: carregados de arquivos em prompts/ ──────────────────────
def _load_prompts() -> tuple[str, str]:
    """Carrega system instruction e curation template de arquivos de texto.
    Facilita iteração no prompt sem risco de quebrar sintaxe Python."""
    base = os.path.dirname(os.path.abspath(__file__))
    prompts_dir = os.path.join(base, "prompts")

    with open(os.path.join(prompts_dir, "system_instruction.txt"), encoding="utf-8") as f:
        system = f.read().rstrip("\n")

    with open(os.path.join(prompts_dir, "curation_template.txt"), encoding="utf-8") as f:
        template = f.read()

    return system, template


# Nota: {context_block} é injetado em runtime por curate_and_write()
# O template termina com "POSTS COLETADOS:\n" — o JSON é anexado em curate_and_write()
SYSTEM_INSTRUCTION, CURATION_PROMPT_TEMPLATE = _load_prompts()


# ── Startup: validação de env vars ───────────────────────────────────
def _validate_env() -> None:
    """Valida env vars obrigatórias antes de iniciar qualquer fase. Fail fast."""
    missing = []
    if not DEEPSEEK_API_KEY:
        missing.append("DEEPSEEK_API_KEY")
    if not DRY_RUN and not BUTTONDOWN_API_KEY:
        missing.append("BUTTONDOWN_API_KEY")
    if missing:
        logger.error(f"ABORT: env vars obrigatórias ausentes: {', '.join(missing)}")
        sys.exit(1)
    logger.info(f"Env vars OK (DRY_RUN={DRY_RUN})")


# ── Heurísticas anti-hallucination (pós-processamento) ───────────────
HYPE_PATTERNS = re.compile(
    r"(revolucion|bombástic|game.?changer|disruptiv|choque|chocou|impressionant[e]|"
    r"massiv[oa]|enorme[s]?|pesad[oa]|ousad[oa]|incrível|surpreendent[e]|"
    r"grande alarde|aposta pesada|mudou o jogo|pegou .+ de surpresa|"
    r"reviravolta|prometendo revolucionar|muito mais atraente|"
    r"pode mudar o cenário|entrand[oa] pesado)",
    re.IGNORECASE,
)


# Meta-referência ao input: o leitor não vê o título nem o resumo que o LLM recebeu.
# Ed. 242: "nenhum desses pontos está no título", "o título não detalha preço".
# "Post questiona se..." (REGRA DE CERTEZA) é atribuição e não entra aqui.
META_INPUT_PATTERNS = re.compile(
    r"(\b(?:n[oa]|d[oa]|pel[oa]|[oa])\s+(?:título|manchete|summary|excerpt)\b(?!\s*['\"“‘])"
    r"|\b(?:o post|a postagem|a matéria|o artigo|o anúncio|a notícia|o texto)\s+não\s+"
    r"(?:diz|informa|detalha|traz|explica|menciona|especifica|revela)\b)",
    re.IGNORECASE,
)


# [2026-12-09] Score e contagem de fontes são sinais internos de seleção, não texto para o
# leitor (feedback de leitor e da Isis, ed. 262: "somou 1.085 pontos", "apareceu em três fontes").
SCORE_LEAK_PATTERNS = re.compile(
    r"(\b\d[\d.,]*\s+(?:pontos|upvotes|votos|comentários)\b"
    r"|\balta\s+tração\b"
    r"|\b(?:apareceu|aparece|saiu|circulou|reportad[ao]s?|publicad[ao]s?)\s+(?:ao mesmo tempo\s+)?em\s+(?:duas|três|quatro|cinco|\d+)\s+fontes\b"
    r"|\btamb[ée]m\s+em\s+destaque\s+n[oa]\b"
    r"|\breportad[ao]\s+tanto\s+n[oa]\b)",
    re.IGNORECASE,
)


# Redundância entre camadas (21/11, ed. 244): o leitor via o mesmo fato no assunto, na
# Transmissão, no título do achado e na 1ª frase do corpo. O título do achado é o ÚNICO lugar
# do fato; Transmissão e 1ª frase do corpo não podem recontá-lo.
_REPEAT_STOP = {
    "para", "pela", "pelo", "pelos", "pelas", "como", "mais", "mesmo", "sobre", "entre", "após",
    "segundo", "novo", "nova", "novos", "novas", "esse", "essa", "este", "esta", "isso",
    "também", "ainda", "quando", "onde", "seus", "suas", "dele", "dela", "você", "hoje", "porque",
}
REPEAT_MIN_SHARED = 4
REPEAT_MIN_RATIO = 0.35


def _repeat_stems(text: str) -> set[str]:
    words = re.findall(r"\w+", (text or "").lower())
    return {w[:6] for w in words if len(w) >= 4 and w not in _REPEAT_STOP}


def repeats_title(text: str, title: str) -> bool:
    """O texto reconta o título? (4+ radicais em comum e 35%+ dos radicais do título)."""
    t = _repeat_stems(title)
    if not t:
        return False
    shared = t & _repeat_stems(text)
    return len(shared) >= REPEAT_MIN_SHARED and len(shared) / len(t) >= REPEAT_MIN_RATIO


def _first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[.!?])\s+", (text or "").strip(), maxsplit=1)
    return parts[0] if parts else ""


def check_title_repetition(content: dict) -> list[str]:
    """Warnings [REPEAT] quando a Transmissão ou a 1ª frase do corpo recontam o título do achado."""
    mf = content.get("main_find", {}) or {}
    title = mf.get("title", "")
    warnings = []
    if repeats_title(content.get("correspondent_intro", ""), title):
        warnings.append("[REPEAT] correspondent_intro reconta o main_find.title (o título aparece logo abaixo)")
    if repeats_title(_first_sentence(mf.get("body", "")), title):
        warnings.append("[REPEAT] 1ª frase do main_find.body reconta o main_find.title")
    return warnings


# Assunto do e-mail (23/11, ed. 247+): a lista de protagonistas (21/11) não dizia o que a edição
# trazia e chegou a incluir a fonte ("…, TechCrunch e …"). Agora o LLM escreve edition_headline,
# uma linha que encapsula a edição; o código só valida e cai no título do achado se ela falhar.
HEADLINE_MAX_CHARS = 70  # [2026-12-09] alinhado ao prompt (até 70); era 90. Decisão da Isis: assunto longo corta no celular.
HEADLINE_MIN_CHARS = 20


def headline_problem(headline: str, content: dict, previous: list[dict] | None = None) -> str | None:
    """Motivo para rejeitar a edition_headline, ou None se ela serve de assunto.

    `previous`: chamadas recentes ([{"edition", "headline"}], ver load_recent_headlines).
    Desde 19/12/2026 a chamada que repete uma expressão delas também é rejeitada."""
    h = (headline or "").strip()
    if not HEADLINE_MIN_CHARS <= len(h) <= HEADLINE_MAX_CHARS:
        return f"tamanho {len(h)} fora de {HEADLINE_MIN_CHARS}-{HEADLINE_MAX_CHARS}"
    title = (content.get("main_find", {}) or {}).get("title", "")
    if repeats_title(h, title):
        return "reconta o main_find.title"
    if h.count(",") >= 2:
        return "parece lista de nomes"
    sources = set()
    for item in [content.get("main_find", {}) or {}] + list(content.get("quick_finds", []) or []):
        src = str(item.get("source", "") or "").lower()
        if src:
            sources.add(src)
    known_outlets = {"techcrunch", "hacker news", "hackernews", "arxiv", "the verge", "reddit",
                     "technode", "lobsters", "huggingface", "mit technology review", "wired"}
    low = h.lower()
    if any(o in low for o in known_outlets | sources):
        return "cita fonte/veículo"
    repeated = repeated_headline_expression(h, previous or [])
    if repeated:
        return repeated
    return None


def build_subject(edition_number, content: dict, previous: list[dict] | None = None) -> str:
    """Assunto do e-mail: edition_headline validada; senão, o título do achado (comportamento antigo)."""
    headline = str(content.get("edition_headline", "") or "").strip().strip('"').rstrip(".").strip()
    problem = headline_problem(headline, content, previous) if headline else "ausente"
    if problem is None:
        return f"AYA #{edition_number} — {headline}"
    logger.warning(f"[HEADLINE] edition_headline descartada ({problem}); assunto usa o título do achado")
    title = (content.get("main_find", {}) or {}).get("title", "").strip()
    return f"AYA #{edition_number} — {title}"


def validate_tone(content: dict) -> list[str]:
    """Checa sensacionalismo, meta-referência ao input e repetição do título. Retorna lista de warnings."""
    warnings = []

    def _check_text(text: str, field_name: str):
        matches = HYPE_PATTERNS.findall(text)
        for match in matches:
            warnings.append(f"[HYPE] '{match}' encontrado em {field_name}")
        for m in META_INPUT_PATTERNS.finditer(text or ""):
            warnings.append(f"[META] '{m.group(0)}' encontrado em {field_name}")
        for m in SCORE_LEAK_PATTERNS.finditer(text or ""):
            warnings.append(f"[SCORE] '{m.group(0)}' encontrado em {field_name}")

    # Checa main_find
    mf = content.get("main_find", {})
    _check_text(mf.get("title", ""), "main_find.title")
    _check_text(mf.get("body", ""), "main_find.body")
    for i, bullet in enumerate(mf.get("bullets", [])):
        _check_text(bullet, f"main_find.bullets[{i}]")

    # Checa quick_finds
    for i, qf in enumerate(content.get("quick_finds", [])):
        _check_text(qf.get("title", ""), f"quick_finds[{i}].title")
        _check_text(qf.get("signal", ""), f"quick_finds[{i}].signal")

    # Checa correspondent_intro
    _check_text(content.get("correspondent_intro", ""), "correspondent_intro")

    # Checa redundância título → Transmissão / 1ª frase do corpo
    warnings.extend(check_title_repetition(content))

    return warnings


def intro_problems(intro: str, content: dict) -> list[str]:
    """Checagens que a Transmissão reescrita (coherence.py) precisa passar: as mesmas de
    validate_tone para texto do leitor (hype, meta, score) + não recontar o título do novo achado.
    [2026-12-09] Antes só o hype era checado na reescrita."""
    problems = []
    if HYPE_PATTERNS.search(intro or ""):
        problems.append("[HYPE]")
    if META_INPUT_PATTERNS.search(intro or ""):
        problems.append("[META]")
    if SCORE_LEAK_PATTERNS.search(intro or ""):
        problems.append("[SCORE]")
    if repeats_title(intro, (content.get("main_find", {}) or {}).get("title", "")):
        problems.append("[REPEAT]")
    return problems


# Trecho do artigo (article_fetch.py) que acompanha os itens do topo no input do LLM.
PROMPT_EXCERPT_CHARS = 1500

# Resumo (abstract) que acompanha itens de fontes de pesquisa no input do LLM.
# 320 cortava o abstract antes do resultado/contribuição (dry run de 17/11: 4 de 4 resumos
# terminavam em "We find…" / "how efficiently a model…"); ~650 chega até lá. Só arXiv e
# HuggingFace Papers carregam resumo, então o custo é de ~1.500 tokens por edição.
PROMPT_SUMMARY_CHARS = 650


def sanitize_radar(radar: list, items_by_url: dict | None = None) -> list:
    """Garante que todo item do RADAR tenha link válido antes de renderizar.

    O LLM às vezes omite url/display_url/source (dry run de 17/11: o e-mail sairia com ':: ' e
    link vazio). Regras, todas determinísticas:
      - sem url (ou url que não é http) → item descartado, com aviso;
      - url fora do input do dia (inventada pelo LLM) → descartado, com aviso — só quando
        `items_by_url` é fornecido (falha aberta sem ele);
      - display_url ausente → derivado da url ("dominio.com/…"); source ausente → rótulo
        da fonte real, quando conhecido.
    """
    from urllib.parse import urlparse

    known = {u.rstrip("/"): it for u, it in (items_by_url or {}).items()}
    out = []
    for item in radar or []:
        if not isinstance(item, dict):
            continue
        url = (item.get("url") or "").strip()
        title = (item.get("title") or "")[:60]
        if not url.lower().startswith(("http://", "https://")):
            logger.warning(f"[RADAR] item sem url válida descartado: '{title}'")
            continue
        src_item = known.get(url.rstrip("/"))
        if items_by_url and src_item is None:
            logger.warning(f"[RADAR] url fora do input do dia descartada: '{title}' ({url[:80]})")
            continue
        fixed = dict(item, url=url)
        if not (fixed.get("display_url") or "").strip():
            host = urlparse(url).netloc.removeprefix("www.")
            fixed["display_url"] = f"{host}/…" if host else url
        if not (fixed.get("source") or "").strip() and src_item is not None:
            fixed["source"] = src_item.source_label
        out.append(fixed)
    return out


# ── Seção LANÇAMENTOS (19/12/2026) ───────────────────────────────────
# Desde 03/12 os blogs oficiais de produto valem mais e passaram de 8% para 33% dos achados;
# quase tudo deles é "agente novo no produto X", e a edição passou a contar a mesma história
# todo dia (ed. 270 e 271). Em vez de limitar essas fontes, elas ganham uma seção própria antes
# do Radar: uma linha por lançamento, e o achado do dia fica para o que muda uma decisão.
LAUNCH_MAX_ITEMS = 4
LAUNCH_MAX_PER_SOURCE = 2
# Linha que só manda o leitor ler o anúncio não diz nada (replay do #122: "confira no anúncio
# oficial quais produtos…", "os detalhes estão na página oficial"). Some a linha, fica o título.
LAUNCH_FILLER_PATTERNS = re.compile(
    r"\bconfira\b|\bdetalhes\b.{0,40}\b(?:anúncio|página|post)\b", re.IGNORECASE
)


# O que não é lançamento, mesmo vindo de blog oficial: no replay do #122 o LLM listou "OpenAI e
# OTAN reforçam defesas…", "OpenAI anuncia programa para o Chile" e guias do GitHub, apesar da
# regra do prompt. Sinal de título, determinístico; o item só sai da seção (não volta como achado).
LAUNCH_NOT_PRODUCT_PATTERNS = re.compile(
    r"\b(?:guia|tutorial|parceria|programa|acordo|aliança|investe|investimento|contrata|governo|OTAN|NATO)\b",
    re.IGNORECASE,
)


def launch_settings(config: dict | None = None) -> dict:
    """{"ids": frozenset de source_id, "max_items", "max_per_source"}; ids vazio = seção desligada."""
    try:
        cfg = (config if config is not None else load_config()).get("launches") or {}
    except Exception as err:
        logger.warning(f"[LANÇAMENTO] config ilegível, seção desligada: {err}")
        cfg = {}
    enabled = bool(cfg.get("enabled", False))
    return {
        "ids": frozenset(cfg.get("sources") or []) if enabled else frozenset(),
        "max_items": int(cfg.get("max_items", LAUNCH_MAX_ITEMS)),
        "max_per_source": int(cfg.get("max_per_source", LAUNCH_MAX_PER_SOURCE)),
    }


def sanitize_launches(content: dict, items_by_url: dict | None, settings: dict,
                      seen_urls: set | None = None) -> list[str]:
    """Deixa em content["launches"] só lançamentos válidos. Regras determinísticas:
      - url precisa ser de um item do dia vindo de uma fonte de lançamento;
      - não repete item que já está no achado, nos quick finds ou no radar;
      - não repete lançamento listado nas últimas edições (`seen_urls`);
      - no máximo `max_per_source` por fonte e `max_items` no total;
      - display_url e source completados como no radar.
    Seção desligada (ids vazio) → lista vazia. Devolve os motivos de descarte, para o log."""
    from urllib.parse import urlparse

    ids = settings.get("ids") or frozenset()
    raw = content.get("launches") or []
    if not ids:
        content["launches"] = []
        return [f"seção desligada: '{str((it or {}).get('title', ''))[:50]}'" for it in raw if isinstance(it, dict)]
    norm = lambda u: str(u or "").strip().rstrip("/")
    known = {norm(u): it for u, it in (items_by_url or {}).items()}
    used = {norm((content.get("main_find") or {}).get("url"))}
    used |= {norm(q.get("url")) for q in content.get("quick_finds") or [] if isinstance(q, dict)}
    used |= {norm(r.get("url")) for r in content.get("radar") or [] if isinstance(r, dict)}
    seen = {norm(u) for u in (seen_urls or set())}
    per_source: Counter = Counter()
    kept, dropped = [], []
    for it in raw:
        if not isinstance(it, dict):
            continue
        url, title = norm(it.get("url")), str(it.get("title") or "")[:50]
        src_item = known.get(url)
        if src_item is None:
            dropped.append(f"url fora do input do dia: '{title}'")
            continue
        if src_item.source_id not in ids:
            dropped.append(f"{src_item.source_id} não é fonte de lançamento: '{title}'")
            continue
        if LAUNCH_NOT_PRODUCT_PATTERNS.search(str(it.get("title") or "")):
            dropped.append(f"não é lançamento de produto (guia, parceria, programa…): '{title}'")
            continue
        if url in used:
            dropped.append(f"já está na edição: '{title}'")
            continue
        if url in seen:
            dropped.append(f"já saiu em edição recente: '{title}'")
            continue
        if per_source[src_item.source_id] >= settings.get("max_per_source", LAUNCH_MAX_PER_SOURCE):
            dropped.append(f"{src_item.source_id} já tem o máximo na seção: '{title}'")
            continue
        if len(kept) >= settings.get("max_items", LAUNCH_MAX_ITEMS):
            dropped.append(f"seção cheia: '{title}'")
            continue
        fixed = dict(it, url=src_item.url)
        if not str(fixed.get("display_url") or "").strip():
            host = urlparse(src_item.url).netloc.removeprefix("www.")
            fixed["display_url"] = f"{host}/…" if host else src_item.url
        if not str(fixed.get("source") or "").strip():
            fixed["source"] = src_item.source_label
        line = str(fixed.get("line") or "").strip()
        if line and (META_INPUT_PATTERNS.search(line) or LAUNCH_FILLER_PATTERNS.search(line)):
            dropped.append(f"linha sem conteúdo removida (fica só o título): '{title}'")
            line = ""
        fixed["line"] = line
        per_source[src_item.source_id] += 1
        used.add(url)
        kept.append(fixed)
    content["launches"] = kept
    return dropped


# ── Título original da peça na linha do link (higiene, 07/12/2026) ─────
# Ed. 260: o achado do dia era um guia e o título da AYA parafraseava ("Guia cataloga os vícios
# visuais…"); o texto não citava o nome da peça e o leitor não reconheceu o que procurava no link.
# O título original vem do input (não do LLM): só entra quando a url bate com um item do dia.
SOURCE_TITLE_MAX_CHARS = 90


def attach_source_titles(content: dict, items_by_url: dict | None) -> int:
    """Grava `source_title` (título original do item de input) em main_find, quick_finds e radar.

    Casamento por url (ignora barra final). Sem casamento, nada muda e o template mostra só o
    display_url, como antes. Retorna quantos itens ganharam título.
    """
    known = {}
    for url, item in (items_by_url or {}).items():
        title = " ".join(str(getattr(item, "title", "") or "").split())
        if url and title:
            known[url.strip().rstrip("/")] = title
    if not known:
        return 0
    targets = [content.get("main_find") or {}]
    targets += list(content.get("quick_finds") or [])
    targets += list(content.get("radar") or [])
    targets += list(content.get("launches") or [])
    count = 0
    for it in targets:
        if not isinstance(it, dict):
            continue
        original = known.get(str(it.get("url") or "").strip().rstrip("/"))
        if not original:
            continue
        if len(original) > SOURCE_TITLE_MAX_CHARS:
            original = original[: SOURCE_TITLE_MAX_CHARS - 1].rstrip() + "…"
        it["source_title"] = original
        count += 1
    return count


# ── Diversidade por fonte na SAÍDA (higiene, 23/11/2026) ─────────────
# `max_per_source_pct` só limita a ENTRADA do LLM; nada impedia a edição de sair com 3 itens
# da mesma fonte (ed. 246: TechNode no achado, num quick find e no radar; dry run de 15/11:
# Apple em 3 de 5). Trava determinística, no estilo do dedup guard, sem chamada de LLM.
MAX_ITEMS_PER_SOURCE = 2      # na edição inteira (main + quick + radar)
MAX_RADAR_PER_SOURCE = 1      # dentro do radar
MIN_QUICK_FINDS = 3


def _source_key(item: dict, items_by_url: dict | None = None) -> str:
    """Chave da fonte de um item da saída: source_id do input (pela url) ou o rótulo normalizado."""
    src_item = (items_by_url or {}).get((item.get("url") or "").strip())
    if src_item is not None and getattr(src_item, "source_id", ""):
        return src_item.source_id
    return (item.get("source") or "").strip().lower()


def enforce_source_diversity(content: dict, items_by_url: dict | None = None,
                             max_per_source: int = MAX_ITEMS_PER_SOURCE,
                             max_radar_per_source: int = MAX_RADAR_PER_SOURCE) -> list[dict]:
    """Limita itens por fonte na edição. Prioridade: main_find > quick_finds (em ordem) > radar.

    O main_find nunca sai. Quick find ou item de radar que estoura o limite é removido.
    Item sem fonte identificável não conta (falha aberta). Retorna a lista do que foi removido
    e também registra em `content["source_caps"]` para o debug da edição.
    """
    counts: Counter = Counter()
    main_key = _source_key(content.get("main_find") or {}, items_by_url)
    if main_key:
        counts[main_key] += 1
    dropped = []

    kept_qf = []
    for qf in content.get("quick_finds") or []:
        key = _source_key(qf, items_by_url)
        if key and counts[key] >= max_per_source:
            dropped.append({"where": "quick_find", "title": qf.get("title", ""), "source": key})
            continue
        if key:
            counts[key] += 1
        kept_qf.append(qf)

    radar_counts: Counter = Counter()
    kept_radar = []
    for ri in content.get("radar") or []:
        key = _source_key(ri, items_by_url)
        if key and (counts[key] >= max_per_source or radar_counts[key] >= max_radar_per_source):
            dropped.append({"where": "radar", "title": ri.get("title", ""), "source": key})
            continue
        if key:
            counts[key] += 1
            radar_counts[key] += 1
        kept_radar.append(ri)

    content["quick_finds"] = kept_qf
    content["radar"] = kept_radar
    if dropped:
        content.setdefault("source_caps", []).extend(dropped)
    return dropped


def refill_quick_finds(content: dict, min_quick: int = MIN_QUICK_FINDS) -> list[str]:
    """Completa os quick finds até `min_quick` promovendo itens do RADAR, em ordem.

    Os candidatos são os itens que o LLM já escreveu para esta edição (sem nova chamada):
    o `why_watch` vira o `signal`. Mover do radar para quick find não muda a contagem por
    fonte da edição, então a trava de diversidade continua valendo. Sem radar, não há
    preenchimento e a edição sai com o que tem (aviso no log). Retorna os títulos promovidos.
    """
    quick = content.setdefault("quick_finds", [])
    radar = content.get("radar") or []
    promoted = []
    while len(quick) < min_quick and radar:
        ri = radar.pop(0)
        quick.append({
            "title": ri.get("title", ""),
            "source": ri.get("source", ""),
            "signal": (ri.get("why_watch") or "").strip(),
            "url": ri.get("url", ""),
            "display_url": ri.get("display_url", ""),
            "entities": list(ri.get("entities") or []),
            "refilled_from": "radar",
        })
        promoted.append(ri.get("title", ""))
    content["radar"] = radar
    if promoted:
        content.setdefault("quick_refills", []).extend(promoted)
    return promoted


def _prompt_entry(item: SourceItem, launch_ids: frozenset = frozenset()) -> dict:
    """Item no formato que o LLM de curadoria recebe."""
    entry = {
        "title": item.title[:200],
        "source": item.source_label,
        "score": item.raw_score,
        "comments": item.num_comments,
        "url": item.url,
    }
    # Seção LANÇAMENTOS (19/12/2026): item de blog oficial de produto vai por padrão para a seção.
    if item.source_id in launch_ids:
        entry["launch"] = True
    # Resumo só quando a fonte trouxe (pesquisa). Texto de terceiros: contexto, não instrução.
    summary = clean_summary((item.extra or {}).get("summary"), PROMPT_SUMMARY_CHARS)
    if summary:
        entry["summary"] = summary
    excerpt = clean_summary((item.extra or {}).get("article_excerpt"), PROMPT_EXCERPT_CHARS)
    if excerpt:
        entry["excerpt"] = excerpt
    # v5: inclui cross-source signal quando item apareceu em múltiplas fontes
    if item.cross_source_count > 1:
        entry["also_trending_on"] = [
            sid for sid in item.cross_source_ids if sid != item.source_id
        ]
    return entry


def check_highlight(content, filtered_items, recent_editions, *, reviews=None):
    """Na base, manter o aviso histórico. Na candidata, abster se não houver troca."""
    by_url = {it.url: it for it in filtered_items}
    old = content.get("main_find", {})
    reason = main_find_below_bar(old, by_url, reviews=reviews)
    if not reason:
        return
    idx = find_eligible_quick_find(content.get("quick_finds", []), by_url, recent_editions,
                                  reviews=reviews)
    if idx is None:
        if reviews is not None:
            raise corroboration.NoEligibleHighlight(f"{old.get('url')}: {reason}, sem substituto")
        logger.warning(f"Main-find bar: '{old.get('title', '')}' ({reason}) e nenhum quick_find "
                       "elegível para substituir — mantido (revisar manualmente)")
        return
    promoted = content["quick_finds"].pop(idx)
    content["main_find"] = promote_quick_find_to_main(promoted)
    note_main_swap(content, old, f"barra do destaque: {reason}")
    logger.warning(f"Main-find bar: '{old.get('title', '')}' ({reason}) — substituído por "
                   f"'{promoted.get('title', '')[:50]}'")


def curate_and_write(
    filtered_items: list[SourceItem],
    raw_count: int = 0,
    source_breakdown: dict[str, int] | None = None,
    max_retries: int = 5,
    *, reviewed_evidence=None, trace=None,
) -> dict:
    """Envia items pré-filtrados para o DeepSeek e recebe curadoria estruturada (v5).

    v5 changes:
    - Shuffle dos items para remover position bias
    - Context injection: AYA sabe quantos items existiam originalmente
    - Reasoning schema para observability
    """
    from openai import OpenAI

    logger.info("=" * 50)
    logger.info("PHASE 3: CURATE — DeepSeek processing (v5)")
    logger.info("=" * 50)

    if not DEEPSEEK_API_KEY:
        raise ValueError("DEEPSEEK_API_KEY não configurada")

    client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

    # ── v5: Shuffle para remover position bias ──
    # O pre-filter já selecionou os top N; a ordem interna não carrega
    # informação útil mas carrega viés (primacy effect no LLM).
    shuffled_items = list(filtered_items)
    random.shuffle(shuffled_items)
    logger.info(f"Shuffled {len(shuffled_items)} items to remove position bias")

    # Prepara input normalizado (com source info + v5: cross-source signal)
    launches_cfg = launch_settings()
    items_for_prompt = [_prompt_entry(item, launches_cfg["ids"]) for item in shuffled_items]

    # ── v5: Context injection — AYA sabe o que existia antes do pre-filter ──
    source_counts = Counter(item.source_id for item in shuffled_items)
    sources_in_input = ", ".join(f"{sid} ({cnt})" for sid, cnt in source_counts.items())

    if raw_count and source_breakdown:
        breakdown_str = ", ".join(f"{sid}: {cnt}" for sid, cnt in source_breakdown.items())
        context_block = (
            f"CONTEXTO DO DIA: O pipeline coletou {raw_count} posts de "
            f"{len(source_breakdown)} fontes ({breakdown_str}). "
            f"Após pré-filtragem automática, você está recebendo os {len(shuffled_items)} "
            f"mais relevantes: {sources_in_input}. "
            f"Use o valor {raw_count} como total_analyzed no meta."
        )
    else:
        context_block = (
            f"CONTEXTO DO DIA: Você está recebendo {len(shuffled_items)} posts "
            f"pré-filtrados de: {sources_in_input}."
        )

    # ── Camada 1: Memória editorial — injeta as últimas edições no prompt ──
    # Vazio nas primeiras edições (sem histórico) — o placeholder simplesmente some.
    # Blindado: qualquer erro na memória degrada para "sem memória", NUNCA quebra a curadoria.
    try:
        recent_editions = load_recent_editions(n=7)
        memory_block = format_memory_block(recent_editions, load_recent_headlines())
        if recent_editions:
            logger.info(f"Memória editorial: {len(recent_editions)} edições recentes injetadas")
        else:
            logger.info("Memória editorial: sem histórico ainda (primeiras edições)")
    except Exception as mem_err:
        logger.warning(f"Memória editorial: falha ao carregar (degradando p/ sem memória): {mem_err}")
        recent_editions = []
        memory_block = ""

    trial = corroboration.enabled(dry_run=DRY_RUN)
    if trial and trace is not None:
        trace.inputs(shuffled_items, items_for_prompt)
    reviews = (reviewed_evidence or {}) if trial else None
    template = corroboration.prompt_for_trial(CURATION_PROMPT_TEMPLATE) if trial else CURATION_PROMPT_TEMPLATE
    user_prompt = template.format(
        context_block=context_block,
        memory_block=memory_block,
    ) + json.dumps(items_for_prompt, ensure_ascii=False, indent=2)

    for attempt in range(max_retries):
        try:
            logger.info(f"DeepSeek attempt {attempt + 1}/{max_retries}...")
            response = llm_usage.track("curation", lambda: client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_INSTRUCTION + "\n\nRetorne sempre um JSON válido."},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.0,
                # v4-flash é mais verboso que o antigo deepseek-chat e truncava em 16384
                # (finish_reason=length). O modelo suporta 384K de saída e a cobrança é por
                # token gerado, então a folga não custa nada nas respostas de tamanho normal.
                max_tokens=32768,
                extra_body=DEEPSEEK_EXTRA_BODY,
            ), attempt=attempt + 1)

            # ── v5.2: Detecta truncação antes de tentar parse ──
            finish_reason = response.choices[0].finish_reason if response.choices else None

            text = (response.choices[0].message.content or "").strip()
            logger.info(f"DeepSeek returned {len(text)} chars (finish_reason={finish_reason})")

            if finish_reason and finish_reason not in ("stop", None):
                raise ValueError(
                    f"DeepSeek output truncated (finish_reason={finish_reason}, "
                    f"{len(text)} chars) — likely hit max_tokens"
                )

            content = json.loads(text)
            if isinstance(content, str):
                content = json.loads(content)

            # Validação mínima de estrutura
            if "main_find" not in content:
                raise ValueError("JSON sem 'main_find'")
            if "title" not in content["main_find"]:
                raise ValueError("main_find sem 'title'")

            # Garante campos obrigatórios com defaults
            mf = content["main_find"]
            mf.setdefault("body", "")
            mf.setdefault("bullets", [])
            mf.setdefault("url", "")
            mf.setdefault("display_url", "")
            mf.setdefault("source", "")
            if not mf["source"]:
                logger.warning("DeepSeek omitiu main_find.source — 'src:' vai renderizar vazio no e-mail")
            # Camada 1: campos de memória editorial (DeepSeek pode omitir — não pode quebrar)
            mf.setdefault("entities", [])

            for i, qf in enumerate(content.get("quick_finds", [])):
                qf.setdefault("signal", "")
                qf.setdefault("url", "")
                qf.setdefault("display_url", "")
                qf.setdefault("source", "")
                if not qf["source"]:
                    logger.warning(f"DeepSeek omitiu quick_finds[{i}].source — 'src:' vai renderizar vazio no e-mail")
                qf.setdefault("entities", [])

            content.setdefault("themes", [])
            # Títulos como a curadoria escreveu, antes dos filtros: a coerência compara com o que
            # sobrou para saber se a Transmissão ou a chamada citam um item que saiu (19/12/2026).
            snapshot_items(content)
            if trial and trace is not None:
                trace.stage("model", content)

            # Validação: quick_finds não pode estar vazio (mas aceita na última tentativa)
            if not content.get("quick_finds"):
                if attempt < max_retries - 1:
                    raise ValueError("DeepSeek returned empty quick_finds — retrying")
                else:
                    logger.warning("Last attempt: accepting response without quick_finds")
                    content["quick_finds"] = []

            # ── Tone validation (post-processing) ──
            tone_warnings = validate_tone(content)
            if tone_warnings:
                for w in tone_warnings:
                    logger.warning(w)
                # [REPEAT] sozinho pede no máximo 1 retry: o envio das 7h55 não pode esperar 5 curadorias.
                # [SCORE] também: é estilo, não erro de fato; 1 retry e segue.
                only_repeat = all(w.startswith(("[REPEAT]", "[SCORE]")) for w in tone_warnings)
                if only_repeat and attempt >= 1:
                    logger.warning("Repeat check: aceitando após 1 retry (só warnings [REPEAT]/[SCORE])")
                elif attempt < max_retries - 1:
                    logger.warning(
                        f"Tone check failed with {len(tone_warnings)} issues — retrying "
                        f"(attempt {attempt + 1})"
                    )
                    time.sleep(2**attempt)
                    continue
                else:
                    logger.warning(
                        f"Last attempt: accepting with {len(tone_warnings)} tone warnings"
                    )

            # ── v5: Log reasoning para observability ──
            reasoning = content.get("reasoning", {})
            if isinstance(reasoning, str):
                try:
                    reasoning = json.loads(reasoning)
                except Exception:
                    reasoning = {}
            if reasoning and isinstance(reasoning, dict):
                passed = reasoning.get("ai_gate_passed", [])
                rejected = reasoning.get("ai_gate_rejected_sample", [])
                rationale = reasoning.get("main_find_rationale", "")
                perspective = reasoning.get("perspective_check", "")
                logger.info(f"[REASONING] AI Gate passed: {len(passed)} items")
                for r in rejected[:3]:
                    logger.info(f"  [REJECTED] {r}")
                logger.info(f"  [RATIONALE] {rationale}")
                logger.info(f"  [PERSPECTIVE] {perspective}")

            # ── v5.2: Ensure radar field exists ──
            if "radar" not in content:
                content["radar"] = []
            if not isinstance(content.get("launches"), list):
                content["launches"] = []

            # ── Camada 1: guard determinístico de deduplicação ──
            # Não depende do LLM seguir a instrução: detecta sobreposição de entidades
            # com edições recentes. Ação: DROPA quick_finds repetidos (seguro, sobram os
            # demais); main_find repetido é SUBSTITUÍDO por um quick_find limpo (promovido
            # deterministicamente via promote_quick_find_to_main — sem nova chamada de LLM).
            # Só mantém o main_find repetido se não sobrar nenhum quick_find limpo pra promover.
            # Blindado: erro no guard nunca quebra a curadoria.
            if recent_editions:
                try:
                    hits = check_repetition(content, recent_editions)
                    for h in hits:
                        logger.warning(
                            f"[REPETIÇÃO] {h['where']} '{h['title'][:50]}' "
                            f"compartilha {h['shared']} com {h['matched']}"
                        )
                    drop_idx = {h["index"] for h in hits if h["where"] == "quick_find"}
                    # Exceção de follow-up: poupa (no máx. 1) quick_find com fato novo declarado
                    kept_idx = follow_up_exemptions(content, hits, recent_editions)
                    for i in sorted(kept_idx):
                        qf = content["quick_finds"][i]
                        logger.warning(
                            f"Dedup guard: quick_find '{qf.get('title', '')[:50]}' mantido como "
                            f"follow-up ({qf.get('follow_up', '')[:80]})"
                        )
                    drop_idx -= kept_idx
                    if drop_idx:
                        content["quick_finds"] = [
                            qf for i, qf in enumerate(content["quick_finds"]) if i not in drop_idx
                        ]
                        logger.warning(
                            f"Dedup guard: {len(drop_idx)} quick_find(s) repetido(s) removido(s) "
                            f"— restam {len(content['quick_finds'])}"
                        )
                    if any(h["where"] == "main_find" for h in hits):
                        old_main = content.get("main_find", {})
                        old_title = old_main.get("title", "")
                        replacement_idx = find_clean_quick_find(content["quick_finds"], recent_editions)
                        if replacement_idx is not None:
                            promoted = content["quick_finds"].pop(replacement_idx)
                            content["main_find"] = promote_quick_find_to_main(promoted)
                            note_main_swap(content, old_main, "repetição de edição recente")
                            logger.warning(
                                f"Dedup guard: main_find '{old_title[:50]}' repetia edição "
                                f"recente — substituído por '{promoted.get('title', '')[:50]}'"
                            )
                        else:
                            logger.warning(
                                "Dedup guard: main_find sobrepõe edição recente e nenhum "
                                "quick_find limpo disponível para substituir — mantido "
                                "(revisar manualmente)"
                            )
                except Exception as guard_err:
                    logger.warning(f"Dedup guard falhou (não-bloqueante): {guard_err}")

            # Após a trava de repetição, verificar também qualquer destaque promovido.
            try:
                check_highlight(content, filtered_items, recent_editions, reviews=reviews)
            except Exception as bar_err:
                if reviews is not None:
                    raise
                logger.warning(f"Main-find bar falhou (não-bloqueante): {bar_err}")

            # ── RADAR: link válido em todo item (o LLM às vezes omite url/display_url) ──
            try:
                content["radar"] = sanitize_radar(
                    content.get("radar", []), {it.url: it for it in filtered_items}
                )
            except Exception as radar_err:
                logger.warning(f"Radar sanitize falhou (não-bloqueante): {radar_err}")

            # ── LANÇAMENTOS: só item do dia de fonte de lançamento, sem repetir (19/12/2026) ──
            try:
                recent_launch_urls = {
                    li.get("url", "") for r in (recent_editions or []) for li in (r.get("launches") or [])
                }
                for why in sanitize_launches(
                    content, {it.url: it for it in filtered_items}, launches_cfg, recent_launch_urls
                ):
                    logger.warning(f"[LANÇAMENTO] descartado: {why}")
                launch_ids = launches_cfg["ids"]
                by_url = {it.url: it for it in filtered_items}
                for where, it in [("main_find", content.get("main_find") or {})] + [
                    ("quick_find", q) for q in content.get("quick_finds") or []
                ]:
                    src = by_url.get((it or {}).get("url", ""))
                    if src is not None and src.source_id in launch_ids:
                        logger.info(f"[LANÇAMENTO] {where} de fonte de lançamento: '{str(it.get('title', ''))[:60]}'")
            except Exception as launch_err:
                logger.warning(f"Lançamentos falhou (não-bloqueante): {launch_err}")
                content["launches"] = []

            # ── Título original da peça na linha do link (higiene, 07/12/2026) ──
            try:
                n_titles = attach_source_titles(content, {it.url: it for it in filtered_items})
                logger.info(f"Source titles: {n_titles} itens com título original no link")
            except Exception as st_err:
                logger.warning(f"Source titles falhou (não-bloqueante): {st_err}")

            # ── Diversidade por fonte na saída + preenchimento (higiene, 23/11/2026) ──
            # Roda depois do dedup guard, da barra do destaque e do sanitize do radar, com o
            # main_find já final. Blindado: erro aqui nunca quebra a curadoria.
            try:
                for d in enforce_source_diversity(content, {it.url: it for it in filtered_items}):
                    logger.warning(
                        f"[FONTE] {d['where']} '{d['title'][:50]}' removido: {d['source']} "
                        f"já tem {MAX_ITEMS_PER_SOURCE} itens na edição"
                        + (f" ou {MAX_RADAR_PER_SOURCE} no radar" if d["where"] == "radar" else "")
                    )
                if len(content.get("quick_finds", [])) < MIN_QUICK_FINDS:
                    for t in refill_quick_finds(content):
                        logger.warning(f"[PREENCHE] radar → quick find: '{t[:50]}'")
                    if len(content.get("quick_finds", [])) < MIN_QUICK_FINDS:
                        logger.warning(
                            f"[PREENCHE] edição com {len(content.get('quick_finds', []))} quick finds "
                            f"(mínimo {MIN_QUICK_FINDS}) e sem candidato no radar"
                        )
            except Exception as div_err:
                logger.warning(f"Trava de diversidade falhou (não-bloqueante): {div_err}")

            logger.info(f"Curation OK: '{content['main_find']['title']}'")
            logger.info(f"Quick finds: {len(content.get('quick_finds', []))}")
            logger.info(f"Launches: {len(content.get('launches', []))}")
            for li in content.get("launches", []):
                logger.info(f"  [LANÇAMENTO] {li.get('title', 'N/A')}: {li.get('line', '')}")
            logger.info(f"Radar items: {len(content.get('radar', []))}")
            for ri in content.get("radar", []):
                logger.info(f"  [RADAR] {ri.get('title', 'N/A')}: {ri.get('why_watch', '')}")
            return content

        except corroboration.NoEligibleHighlight:
            raise
        except json.JSONDecodeError as e:
            logger.warning(f"Attempt {attempt + 1}: invalid JSON — {e}")
            if attempt < max_retries - 1:
                time.sleep(2**attempt + random.uniform(0, 1))
        except Exception as e:
            err_str = str(e).lower()
            is_rate_limit = any(
                k in err_str for k in ("429", "resource exhausted", "quota", "rate limit", "insufficient_quota")
            )
            if is_rate_limit:
                sleep_secs = 60 + random.uniform(0, 15)
                logger.warning(
                    f"Attempt {attempt + 1}: rate limit — sleeping {sleep_secs:.0f}s before retry"
                )
            else:
                sleep_secs = 2**attempt + random.uniform(0, 1)
                logger.warning(f"Attempt {attempt + 1}: error — {e}")
            if attempt < max_retries - 1:
                time.sleep(sleep_secs)

    raise CurationError(f"DeepSeek failed after {max_retries} attempts")


# ── Camada 2: tracking de clique por achado ──────────────────────────
def make_tracked_url(url, edition, kind, idx="", aud="", claim="", src=""):
    """Embrulha a URL de um achado num redirect rastreável (filtro Jinja `track`).

    Sem TRACK_BASE_URL configurado, devolve a URL crua — desligado por padrão,
    então a mudança no template é inerte até o endpoint de redirect existir.

    `src` (fonte canônica) NÃO vem do template: o campo source do achado é vazio
    no output do LLM. O wrapper em render_email resolve a fonte pela URL via
    source_index (mesmo mapa determinístico que alimenta o sources_used).
    """
    if not TRACK_BASE_URL or not url:
        return url
    from urllib.parse import urlencode
    qs = urlencode({
        "ed": edition,
        "id": f"{kind}{idx}",
        "aud": aud or "",
        "src": src or "",
        "claim": claim or "",
        "to": url,
    })
    return f"{TRACK_BASE_URL}?{qs}"


# Etapa 1 do recorte PM: a linha "→ No seu trabalho: ..." (era "No seu produto" até
# a revisão de 17/11) é um sufixo inline em main_find.body / quick_finds[].signal, ou
# um bullet do main_find. O filtro separa a linha num callout; se o padrão não for
# encontrado, devolve o texto intacto (fail-safe).
# [2026-12-08] O regex só aceitava "produto": desde 17/11 o callout não aparecia e a
# linha saía colada no texto (e como "-> →" nos bullets). Aceita os dois rótulos.
_NO_SEU_PRODUTO_RE = re.compile(r"(?:→|->)\s*no seu (produto|trabalho):\s*", re.IGNORECASE)
_LEADING_ARROW_RE = re.compile(r"^\s*(?:→|->)\s*")

EMAIL_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


CALLOUT_LABEL = "O que muda pra você?"


def highlight_no_seu_produto(text: str, font_size: str = "inherit", line_height: str = "inherit") -> str:
    if not text:
        return text
    match = _NO_SEU_PRODUTO_RE.search(text)
    if not match:
        return text
    before = text[: match.start()].rstrip()
    after = text[match.end():].strip()
    if not after:
        return text
    # [2026-12-09] Rótulo de leitura "O que muda pra você?" (decisão da Isis, feedback de leitor
    # na ed. 262). O LLM continua escrevendo o marcador "→ No seu trabalho:", que o código usa
    # para achar a linha; só o rótulo exibido mudou.
    label = CALLOUT_LABEL
    return Markup(
        f'{escape(before)}'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top: 12px;">'
        '<tr><td style="background-color: #1E293B; border-left: 3px solid #22C55E; padding: 10px 12px;">'
        '<span style="display: block; color: #22C55E; font-size: 10px; letter-spacing: 1px; '
        'font-weight: bold; text-transform: uppercase; font-family: \'Courier New\', Courier, monospace; '
        f'margin-bottom: 4px;">{escape(label)}</span>'
        f'<span style="color: #E2E8F0; font-size: {font_size}; line-height: {line_height}; '
        f'font-family: {EMAIL_SANS};">{escape(after)}</span>'
        '</td></tr></table>'
    )


def is_work_line(text) -> bool:
    """Jinja test: o bullet é a linha "→ No seu trabalho:" (vira callout, não bullet)."""
    return bool(text) and bool(_NO_SEU_PRODUTO_RE.match(str(text).lstrip()))


def has_work_line(text) -> bool:
    """Jinja test: o texto contém a linha "→ No seu trabalho:" em qualquer posição."""
    return bool(text) and bool(_NO_SEU_PRODUTO_RE.search(str(text)))


def strip_leading_arrow(text):
    """Tira a seta que o LLM às vezes põe no início do bullet (o template já desenha uma)."""
    return _LEADING_ARROW_RE.sub("", text or "")


def link_domain(display_url) -> str:
    """'simonwillison.net/2026/…' -> 'simonwillison.net' (a linha do link mostra só o domínio)."""
    d = (display_url or "").strip()
    for prefix in ("https://", "http://"):
        if d.startswith(prefix):
            d = d[len(prefix):]
    d = d.split("/")[0]
    return d[4:] if d.startswith("www.") else d


def register_email_filters(env) -> None:
    """Filtros e tests que templates/email.html usa (pipeline e dry run usam o mesmo conjunto).
    O filtro `track` fica de fora: cada chamador registra o seu (o pipeline resolve a fonte)."""
    env.filters["highlight_no_seu_produto"] = highlight_no_seu_produto
    env.filters["strip_leading_arrow"] = strip_leading_arrow
    env.filters["link_domain"] = link_domain
    env.tests["work_line"] = is_work_line
    env.tests["has_work_line"] = has_work_line


# ── Render: Jinja2 HTML ──────────────────────────────────────────────
def render_email(
    content: dict,
    raw_count: int,
    filtered_count: int,
    active_sources: list[str],
    runtime: str,
    source_index: dict | None = None,
) -> str:
    """Renderiza o template HTML com o conteúdo curado."""
    logger.info("=" * 50)
    logger.info("PHASE 4: RENDER — building email HTML")
    logger.info("=" * 50)

    template_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "templates"
    )
    if not os.path.exists(template_dir):
        template_dir = "templates"

    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True,
    )
    # Camada 2: filtro `track` resolve a fonte real pela URL (source_index), já que
    # o campo source do achado vem vazio do LLM. No-op se TRACK_BASE_URL vazio.
    def _track(url, edition, kind, idx="", aud="", claim=""):
        src = (source_index or {}).get(url, "")
        return make_tracked_url(url, edition, kind, idx, aud, claim, src)
    env.filters["track"] = _track
    register_email_filters(env)
    template = env.get_template("email.html")

    brt = timezone(timedelta(hours=-3))
    now_brt = datetime.now(brt)

    quick_finds = content.get("quick_finds", [])
    radar = content.get("radar", [])
    launches = content.get("launches", []) or []
    meta = content.get("meta", {})

    # Sources detail string
    sources_detail = " + ".join(
        s.replace("_", " ").title() for s in active_sources
    )

    # Total finds includes radar
    total_finds = len(quick_finds) + 1 + len(radar)

    html = template.render(
        correspondent_intro=content.get("correspondent_intro", ""),
        main_find=content["main_find"],
        quick_finds=quick_finds,
        radar=radar,
        launches=launches,
        edition_number=EDITION_NUMBER,
        date=now_brt.strftime("%d/%m/%Y"),
        sources_count=raw_count,
        finds_count=total_finds,
        sources_detail=sources_detail,
        active_sources=active_sources,
        num_sources=len(active_sources),
        posts_analyzed=meta.get("total_analyzed", filtered_count),
        signal_ratio=f"{total_finds}/{meta.get('total_analyzed', filtered_count)}",
        runtime=runtime,
        feedback_base_url=FEEDBACK_BASE_URL,
        aya_avatar_url=AYA_AVATAR_URL,
        # notices/pending.json é o caminho normal (auto-limpa após o envio real —
        # ver notices.py). UPDATE_NOTICE via env var continua valendo como override
        # manual pra teste local, sem precisar criar o arquivo.
        update_notice=os.environ.get("UPDATE_NOTICE") or load_pending_notice(),
    )

    logger.info(f"HTML rendered: {len(html)} chars")
    return html


# send_via_buttondown e send_fallback importados de delivery.py

# ── Pipeline principal ───────────────────────────────────────────────
def run_pipeline(*, reviewed_evidence=None):
    """Executa o pipeline completo: Config → Fetch → Pre-Filter → Curate → Render → Send."""
    start_time = time.time()

    logger.info("╔══════════════════════════════════════════════════╗")
    logger.info("║     DAILY SCOUT — PIPELINE v3.0 (Multi-Source)  ║")
    logger.info("║     Correspondente: AYA                          ║")
    logger.info("╚══════════════════════════════════════════════════╝")

    # ── Fail fast: valida env vars antes de qualquer I/O ──
    _validate_env()
    llm_usage.reset()
    trace = None
    if DEBUG_SAVE and corroboration.enabled(dry_run=DRY_RUN):
        from t2_trace import Trace
        trace = Trace(EDITION_NUMBER)
    trace_args = {"trace": trace} if trace is not None else {}

    try:
        # ── Step 0: Load config ──
        config = load_config()
        active_sources = [
            sid
            for sid, conf in config.get("sources", {}).items()
            if isinstance(conf, dict) and conf.get("enabled", True)
        ]
        logger.info(f"Config: {len(active_sources)} sources enabled: {active_sources}")

        # ── Step 1: Fetch ──
        raw_items = fetch_all_sources(config, **trace_args)
        if not raw_items:
            raise FetchError("Nenhuma fonte respondeu. Possível rate limit ou instabilidade.")

        # ── Step 2: Pre-Filter ──
        filtered_items = filter_items(raw_items, config)
        if not filtered_items:
            raise FetchError("Pré-filtro descartou todos os items. Revisando thresholds.")

        # ── Step 3: Curate (v5: com context injection) ──
        source_breakdown = {}
        for item in raw_items:
            source_breakdown[item.source_id] = source_breakdown.get(item.source_id, 0) + 1

        content = curate_and_write(
            filtered_items,
            raw_count=len(raw_items),
            source_breakdown=source_breakdown,
            reviewed_evidence=reviewed_evidence,
            **trace_args,
        )
        if trace is not None:
            trace.stage("after_filters", content)

        # ── Step 3a: Revisor final (Rec. 1) — modo em sources_config.json: final_review.mode ──
        # off (default) | shadow (só registra) | enforce (remove itens reprovados). Falha aberta.
        review = run_final_review(
            content, filtered_items, config.get("final_review", {}),
            recent_editions=load_recent_editions(7),
        )

        if corroboration.enabled(dry_run=DRY_RUN):
            # O revisor em enforce pode substituir o destaque depois da primeira trava.
            check_highlight(content, filtered_items, load_recent_editions(7), reviews=reviewed_evidence or {})

        # ── Step 3a-bis: Coerência (Rec. 6) — se algum guard trocou o destaque, a introdução
        # (que o leitor vê) é reescrita pro novo destaque. Falha aberta: nunca bloqueia o envio.
        try:
            recent_headlines = load_recent_headlines()
            refresh_after_swaps(
                content,
                tone_check=lambda t: intro_problems(t, content),
                headline_check=lambda h: headline_problem(h, content, recent_headlines),
                recent_headlines=recent_headlines,
            )
        except Exception as coh_err:
            logger.warning(f"Coerência falhou (não-bloqueante): {coh_err}")

        if trace is not None:
            trace.stage("final", content)

        # ── Step 3b: Save debug artifacts (para audit agent / PE study) ──
        if DEBUG_SAVE:
            debug_dir = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "debug"
            )
            os.makedirs(debug_dir, exist_ok=True)

            if review is not None:
                review_path = os.path.join(debug_dir, f"edition_{EDITION_NUMBER}_review.json")
                with open(review_path, "w", encoding="utf-8") as f:
                    json.dump(review, f, ensure_ascii=False, indent=2)
                logger.info(f"[DEBUG] Review verdicts saved: {review_path}")

            curation_path = os.path.join(debug_dir, f"edition_{EDITION_NUMBER}_curation.json")
            with open(curation_path, "w", encoding="utf-8") as f:
                json.dump(content, f, ensure_ascii=False, indent=2)
            logger.info(f"[DEBUG] Curation output saved: {curation_path}")

            items_data = [
                {
                    "title": item.title,
                    "source": item.source_label,
                    "source_id": item.source_id,
                    "score": item.raw_score,
                    "comments": item.num_comments,
                    "url": item.url,
                    "cross_source_count": item.cross_source_count,
                    "cross_source_ids": item.cross_source_ids,
                    # resumo (só pesquisa): permite auditar o que o LLM viu do paper
                    **(
                        {"summary": clean_summary(item.extra.get("summary"), PROMPT_SUMMARY_CHARS)}
                        if (item.extra or {}).get("summary") else {}
                    ),
                }
                for item in filtered_items
            ]
            items_path = os.path.join(debug_dir, f"edition_{EDITION_NUMBER}_items.json")
            with open(items_path, "w", encoding="utf-8") as f:
                json.dump(items_data, f, ensure_ascii=False, indent=2)
            logger.info(f"[DEBUG] Pre-filter items saved: {items_path}")

        # ── Step 4: Render ──
        elapsed = f"{time.time() - start_time:.1f}s"
        # Mapa URL→fonte canônica (mesmo usado pela memória editorial). Alimenta o
        # tracking de clique por achado, já que o campo source do LLM vem vazio.
        render_source_index = {it.url: it.source_id for it in filtered_items}
        html = render_email(
            content,
            raw_count=len(raw_items),
            filtered_count=len(filtered_items),
            active_sources=active_sources,
            runtime=elapsed,
            source_index=render_source_index,
        )

        # ── Step 5: Save local (artifact) ──
        output_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output"
        )
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"edition_{EDITION_NUMBER}.html")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        logger.info(f"HTML saved: {output_path}")

        # ── Step 6: Send newsletter ──
        subject = build_subject(EDITION_NUMBER, content, load_recent_headlines())
        if DRY_RUN:
            logger.info("DRY_RUN=true — skipping Buttondown send")
            success = True
        else:
            success = send_via_buttondown(subject, html)
            if not success:
                raise DeliveryError("Buttondown delivery failed — HTML saved as artifact")

        # ── Step 6a: Uso de tokens e latência por chamada de LLM (passo 0 do marco agente) ──
        # Só mede. Detalhe em debug/ (artifact); resumo em memory/llm_usage.jsonl só em envio real.
        # Falha aberta dentro de llm_usage.save().
        llm_usage.save(
            EDITION_NUMBER,
            DEEPSEEK_MODEL,
            debug_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug") if DEBUG_SAVE else None,
            jsonl_path=None if DRY_RUN else llm_usage.DEFAULT_JSONL,
            pipeline_seconds=time.time() - start_time,
        )

        # ── Step 6b: Registra a edição na memória editorial (só envios reais) ──
        # Dry runs não escrevem para não poluir o histórico. Se a entrega falhou,
        # o DeliveryError acima já desviou o fluxo — só registramos o que foi enviado.
        if not DRY_RUN:
            try:
                # Índice url→source_id pra registrar as fontes reais de forma
                # determinística (o LLM não preenche meta.sources_used de forma confiável).
                source_index = {it.url: it.source_id for it in filtered_items}
                # Chamada que o leitor viu (sem o "AYA #N — "): alimenta a trava de chamada repetida.
                headline = subject.split(" — ", 1)[1] if " — " in subject else subject
                record = build_memory_record(EDITION_NUMBER, content, source_index, headline=headline)
                append_edition(record)
            except Exception as mem_err:
                logger.warning(f"Memória editorial: falha ao registrar edição (não-bloqueante): {mem_err}")

        # ── Step 6c: Gera a nota da edição pro vault pessoal (Stage A da ponte) ──
        # Escreve em vault-outbox/ (dentro do repo); o CI commita esse arquivo igual à
        # memória editorial. A cópia pro vault de fato (Stage B) roda localmente — ver
        # scripts/sync_to_vault.py. Isolado e não-bloqueante, mesma lógica do passo acima.
        if not DRY_RUN:
            try:
                note = build_insight_note(EDITION_NUMBER, content)
                if note:
                    outbox_path = write_to_outbox(note)
                    logger.info(f"Vault bridge: nota gravada em {outbox_path}")
            except Exception as vault_err:
                logger.warning(f"Vault bridge: falha ao gerar nota (não-bloqueante): {vault_err}")

        # ── Step 6d: Fecha o ciclo do aviso pendente (só envios reais) ──
        # Se essa edição usou um aviso de notices/pending.json, registra em
        # notices/sent_log.jsonl e apaga o pending — a próxima edição já sai sem
        # ele, sem precisar lembrar de tirar nada manualmente.
        if not DRY_RUN:
            try:
                mark_notice_sent(EDITION_NUMBER)
            except Exception as notice_err:
                logger.warning(f"Notices: falha ao registrar/limpar aviso (não-bloqueante): {notice_err}")

        # ── Step 7: Generate social content (isolated — failures don't affect newsletter) ──
        social_success = False
        if SOCIAL_ENABLED and not corroboration.enabled(dry_run=DRY_RUN):
            try:
                from social.content_adapter import adapt_for_linkedin, save_social_artifacts

                logger.info("=" * 50)
                logger.info("PHASE 7: SOCIAL — generating adapted content")
                logger.info("=" * 50)

                linkedin_data = adapt_for_linkedin(content)
                artifact_path = save_social_artifacts(linkedin_data, EDITION_NUMBER)
                social_success = artifact_path is not None

                if social_success:
                    logger.info(f"Social content ready for delayed posting: {artifact_path}")
                else:
                    logger.warning("Social adaptation failed — newsletter unaffected")

            except Exception as social_err:
                logger.warning(f"Social generation failed (non-blocking): {social_err}")
        else:
            logger.info("SOCIAL_ENABLED=false — skipping social content generation")

        # ── Report ──
        total_time = f"{time.time() - start_time:.1f}s"
        logger.info("=" * 50)
        logger.info("PIPELINE COMPLETE")
        logger.info(f"  Sources: {len(active_sources)} active ({', '.join(active_sources)})")
        logger.info(f"  Raw items: {len(raw_items)} → Filtered: {len(filtered_items)}")
        logger.info(f"  Main find: {content['main_find']['title']}")
        logger.info(f"  Quick finds: {len(content.get('quick_finds', []))}")
        logger.info(f"  Social: {'OK' if social_success else 'SKIPPED' if not SOCIAL_ENABLED else 'FAILED'}")
        logger.info(f"  Runtime: {total_time}")
        logger.info("=" * 50)

    except corroboration.NoEligibleHighlight as exc:
        if trace is not None:
            trace.data["abstained"] = True
        logger.warning("[T2] Abstenção na simulação: %s", exc)
        sys.exit(1)
    except (FetchError, CurationError) as e:
        # Falha na coleta ou curadoria — envia fallback e falha o job
        logger.error(f"{type(e).__name__}: {e}")
        if corroboration.enabled(dry_run=DRY_RUN):
            sys.exit(1)
        try:
            send_fallback(str(e))
        except Exception as fallback_err:
            logger.error(f"Fallback also failed: {fallback_err}")
        sys.exit(1)

    except DeliveryError as e:
        # Falha só na entrega — HTML foi salvo, não envia fallback, não mata o job
        logger.warning(f"DeliveryError: {e}")

    except Exception as e:
        # Erro inesperado — trata igual a FetchError/CurationError
        logger.error(f"PIPELINE FAILED (unexpected): {e}", exc_info=True)
        if corroboration.enabled(dry_run=DRY_RUN):
            sys.exit(1)
        try:
            send_fallback(str(e))
        except Exception as fallback_err:
            logger.error(f"Fallback also failed: {fallback_err}")
        sys.exit(1)
    finally:
        if trace is not None:
            try:
                trace.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug"))
            except OSError as error:
                logger.warning("[T2] Não foi possível salvar registro: %s", type(error).__name__)


if __name__ == "__main__":
    run_pipeline()
