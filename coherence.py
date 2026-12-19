"""
Daily Scout — Coerência após troca do destaque (Rec. 6).

Problema: o modelo escreve o main_find, o reasoning e a correspondent_intro JUNTOS. Depois,
guards determinísticos podem TROCAR o main_find (repetição de edição recente, barra do Reddit,
revisor final em enforce). O destaque muda, mas a introdução — que o leitor vê no e-mail — e o
reasoning continuam falando do destaque antigo. O audit da ed.197 apontou exatamente isso.

Este módulo:
  1. registra cada troca em `content["main_swaps"]` e anota o reasoning (determinístico);
  2. reescreve a introdução UMA vez, com uma chamada curta de LLM, validada e com fallback
     determinístico — qualquer falha deixa a edição coerente do mesmo jeito, nunca bloqueia.
"""

from __future__ import annotations

import json
import logging
import os
import re

import llm_usage
from llm_config import DEEPSEEK_BASE_URL, DEEPSEEK_EXTRA_BODY, DEEPSEEK_MODEL

logger = logging.getLogger("daily-scout")

ROOT = os.path.dirname(os.path.abspath(__file__))
PROMPT_PATH = os.path.join(ROOT, "prompts", "intro_rewrite_prompt.txt")
MAX_INTRO_CHARS = 420
MIN_INTRO_CHARS = 20


# ── 1. Registro da troca + reasoning ──────────────────────────────────
def note_main_swap(content: dict, old_main: dict, reason: str) -> None:
    """Registra que o main_find foi trocado e anota a justificativa da curadoria.

    Deve ser chamada logo APÓS `content["main_find"]` receber o novo destaque. Idempotente
    o bastante: cada chamada empilha uma troca (o reasoning ganha uma nota por troca).
    """
    old_title = (old_main or {}).get("title", "")
    new_title = content.get("main_find", {}).get("title", "")
    content.setdefault("main_swaps", []).append(
        {"from": old_title, "to": new_title, "reason": reason, "intro_refreshed": False}
    )
    reasoning = content.get("reasoning")
    if isinstance(reasoning, dict):
        original = str(reasoning.get("main_find_rationale") or "").strip()
        reasoning["main_find_rationale"] = (
            f"[AJUSTE AUTOMÁTICO — {reason}] O destaque escolhido pelo modelo ('{old_title}') foi "
            f"substituído por '{new_title}'. Justificativa original, que se refere ao destaque "
            f"anterior: {original}"
        ).strip()


# ── 2. Reescrita da introdução ────────────────────────────────────────
_STOP = {"para", "mais", "como", "pelo", "pela", "isso", "essa", "esse", "este", "esta", "sobre",
         "entre", "agora", "ainda", "cada", "todo", "toda", "seus", "suas", "dela", "dele", "onde",
         "quem", "qual", "quando", "muda", "mudam", "hoje", "with", "from", "that", "this", "your"}


def _tokens(title: str) -> set[str]:
    """Palavras significativas (4+ letras, sem as vazias), no singular simples: robôs ≈ robô."""
    out = set()
    for w in re.findall(r"\w+", title.lower()):
        if len(w) < 4 or w in _STOP:
            continue
        out.add(w[:-1] if len(w) > 4 and w.endswith("s") else w)
    return out


def _mentions_old(text: str, old_title: str) -> bool:
    """A frase compartilha 2+ palavras significativas com o título do destaque antigo?"""
    return len(_tokens(text) & _tokens(old_title)) >= 2


def _mentions_any(text: str, titles: list[str]) -> bool:
    return any(_mentions_old(text, t) for t in titles if t)


# ── 1b. Itens que saíram da edição depois da curadoria (19/12/2026) ──────
# A Transmissão e a chamada são escritas junto com os achados; os filtros que vêm depois (trava
# de repetição, barra do destaque, diversidade por fonte, revisor final) podem tirar um quick find
# ou trocar o destaque. A troca do destaque já reescrevia a Transmissão; o quick find removido e a
# chamada ficavam de fora (dry run de 19/12: chamada sobre criptografia, destaque já trocado).
def snapshot_items(content: dict) -> None:
    """Guarda os títulos que a curadoria escreveu, antes de qualquer filtro."""
    items = [content.get("main_find") or {}] + list(content.get("quick_finds") or [])
    content["_curated_titles"] = [str(it.get("title") or "") for it in items if isinstance(it, dict) and it.get("title")]


def removed_titles(content: dict) -> list[str]:
    """Títulos que a curadoria escreveu e que não estão mais em nenhuma seção da edição."""
    current = set()
    for key in ("quick_finds", "radar", "launches"):
        current |= {str(it.get("title") or "") for it in content.get(key) or [] if isinstance(it, dict)}
    current.add(str((content.get("main_find") or {}).get("title") or ""))
    removed = [t for t in content.get("_curated_titles") or [] if t not in current]
    for s in content.get("main_swaps") or []:
        if s.get("from") and s["from"] not in current and s["from"] not in removed:
            removed.append(s["from"])
    return removed


def _fallback_intro(content: dict, old_intro: str, old_titles) -> str:
    """Introdução determinística: destaque novo + a última frase da antiga, se não falar do que saiu."""
    if isinstance(old_titles, str):
        old_titles = [old_titles]
    # Não repete o título do destaque (ele aparece logo abaixo da introdução): nomeia as
    # entidades da edição. Sem entidades, uma frase neutra.
    names: list[str] = []
    for item in [content.get("main_find", {})] + list(content.get("quick_finds", [])):
        ents = [e.strip() for e in (item.get("entities") or []) if isinstance(e, str) and e.strip()]
        if ents and ents[0].lower() not in {n.lower() for n in names}:
            names.append(ents[0])
    if len(names) >= 2:
        first = f"Hoje a edição passa por {', '.join(names[:-1])} e {names[-1]}."
    elif names:
        first = f"Hoje a edição começa por {names[0]}."
    else:
        first = "Separei os achados de hoje abaixo."
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", (old_intro or "").strip()) if s]
    tail = sentences[-1] if len(sentences) > 1 and not _mentions_any(sentences[-1], old_titles) else ""
    return f"{first} {tail}".strip()


def _build_prompt(content: dict, old_intro: str, removed: list[str], recent_headlines=None) -> str:
    with open(PROMPT_PATH, encoding="utf-8") as f:
        template = f.read()
    main = content.get("main_find", {})
    summary = (main.get("body") or main.get("signal") or "")[:400].replace("\n", " ")
    others = "\n".join(f"- {qf.get('title', '')}" for qf in content.get("quick_finds", [])) or "(nenhum)"
    recent = "\n".join(f"- {h.get('headline', '')}" for h in (recent_headlines or [])) or "(nenhuma)"
    return (
        template.replace("{{NEW_TITLE}}", main.get("title", ""))
        .replace("{{NEW_SUMMARY}}", summary or "(sem resumo)")
        .replace("{{OTHERS}}", others)
        .replace("{{OLD_INTRO}}", old_intro or "(vazia)")
        .replace("{{OLD_HEADLINE}}", str(content.get("edition_headline") or "(vazia)"))
        .replace("{{REMOVED}}", "\n".join(f"- {t}" for t in removed) or "(nenhum)")
        .replace("{{RECENT_HEADLINES}}", recent)
    )


def _call_llm(prompt: str, client=None) -> str:
    if client is None:
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url=DEEPSEEK_BASE_URL)
    resp = llm_usage.track("coherence", lambda: client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": "Você é a AYA. Retorne sempre um JSON válido."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
        max_tokens=600,
        extra_body=DEEPSEEK_EXTRA_BODY,
    ))
    return resp.choices[0].message.content


def _valid_intro(intro, old_intro: str, old_titles, tone_check=None) -> str | None:
    """Devolve o texto limpo se a nova introdução passar nas validações, senão None."""
    if isinstance(old_titles, str):
        old_titles = [old_titles]
    if not isinstance(intro, str):
        return None
    intro = intro.strip()
    if not MIN_INTRO_CHARS <= len(intro) <= MAX_INTRO_CHARS:
        return None
    if intro == (old_intro or "").strip() or _mentions_any(intro, old_titles):
        return None
    if tone_check is not None and tone_check(intro):
        return None
    return intro


def _valid_headline(headline, removed: list[str], headline_check=None) -> str | None:
    if not isinstance(headline, str):
        return None
    h = headline.strip().strip('"').rstrip(".").strip()
    if not h or _mentions_any(h, removed):
        return None
    if headline_check is not None and headline_check(h):
        return None
    return h


def refresh_after_swaps(content: dict, tone_check=None, client=None,
                        headline_check=None, recent_headlines=None) -> dict | None:
    """Deixa a Transmissão e a chamada coerentes com o que ficou na edição. Retorna um resumo (ou None).

    Roda quando o destaque foi trocado, ou quando a Transmissão ou a chamada citam um item que um
    filtro tirou depois da curadoria. Uma chamada curta de LLM reescreve as duas; cada uma só é
    trocada se precisava e se a nova passa na validação.

    `tone_check(texto) -> bool` e `headline_check(chamada) -> motivo|None` são injetados pelo
    pipeline (sem import circular). Nunca levanta exceção: falha do LLM → introdução determinística
    e chamada descartada se ainda fala do que saiu (o assunto cai no título do achado).
    """
    swaps = content.get("main_swaps") or []
    pending = [s for s in swaps if not s.get("intro_refreshed")]
    removed = removed_titles(content)
    old_intro = str(content.get("correspondent_intro") or "")
    old_headline = str(content.get("edition_headline") or "")
    fix_intro = bool(pending) or _mentions_any(old_intro, removed)
    fix_headline = bool(old_headline) and (bool(pending) or _mentions_any(old_headline, removed))
    if not (fix_intro or fix_headline):
        return None

    reason = "troca do destaque" if pending else "item removido depois da curadoria"
    result = {"swaps": len(pending), "reason": reason, "removed": removed, "method": "fallback",
              "old_intro": old_intro}
    new_intro = new_headline = None
    try:
        raw = _call_llm(_build_prompt(content, old_intro, removed, recent_headlines), client)
        data = json.loads(raw)
        data = data if isinstance(data, dict) else {}
        if fix_intro:
            new_intro = _valid_intro(data.get("correspondent_intro"), old_intro, removed, tone_check)
        if fix_headline:
            new_headline = _valid_headline(data.get("edition_headline"), removed, headline_check)
        if (not fix_intro or new_intro) and (not fix_headline or new_headline):
            result["method"] = "llm"
        else:
            result["note"] = "resposta do LLM reprovada na validação"
    except Exception as err:  # falha aberta
        result["note"] = f"LLM falhou: {str(err)[:200]}"
        logger.warning(f"Coerência: reescrita falhou, usando fallback: {err}")

    if fix_intro:
        content["correspondent_intro"] = new_intro or _fallback_intro(content, old_intro, removed)
        result["new_intro"] = content["correspondent_intro"]
    if fix_headline:
        if new_headline:
            content["edition_headline"] = new_headline
            result["new_headline"] = new_headline
        elif _mentions_any(old_headline, removed):
            # Sem chamada nova válida: a antiga só fica se não fala do que saiu.
            content["edition_headline"] = ""
            result["headline_dropped"] = old_headline
    for s in pending:
        s["intro_refreshed"] = True
    logger.info(
        f"Coerência ({reason}, {result['method']}): "
        f"Transmissão {'reescrita' if fix_intro else 'mantida'}; "
        f"chamada {'nova: ' + new_headline if new_headline else ('descartada' if 'headline_dropped' in result else 'mantida')}"
    )
    return result
