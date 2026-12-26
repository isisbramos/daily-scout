"""
Daily Scout — Editorial Memory Store

Persistência append-only das edições publicadas, para dar memória à curadoria.
Resolve o gap stateless: antes, cada execução do pipeline rodava sem saber o que
a AYA já publicou — podia repetir o mesmo tema em dias consecutivos e não conseguia
conectar desdobramentos. Agora a curadoria recebe um resumo das últimas edições.

Camada 1 do plano de memória editorial:
  - append_edition()    → ao fim de cada edição enviada, registra um snapshot leve.
  - load_recent_editions() + format_memory_block() → injeta histórico no prompt.

Persistência: o arquivo é commitado de volta ao repo pelo workflow (CI é efêmero).
"""

from __future__ import annotations

import json
import logging
import os
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from difflib import SequenceMatcher

logger = logging.getLogger("daily-scout")

MEMORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory")
EDITIONS_PATH = os.path.join(MEMORY_DIR, "editions.jsonl")
# Lista de edições do site (assunto real de cada e-mail). Fallback para as chamadas das
# edições registradas antes de o editions.jsonl guardar o campo `headline` (19/12/2026).
ARCHIVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "archive", "editions.json")

# Brasília (UTC-3) — mesma referência de fuso usada no render do email.
_BRT = timezone(timedelta(hours=-3))


def load_recent_editions(n: int = 7) -> list[dict]:
    """Lê os últimos n registros do editions.jsonl (ordem de gravação: mais antigo
    primeiro no arquivo, mais recente por último). Retorna [] se não há histórico.

    Tolerante a linhas corrompidas: ignora e segue, nunca quebra o pipeline.
    """
    if not os.path.exists(EDITIONS_PATH):
        return []

    records: list[dict] = []
    with open(EDITIONS_PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                logger.warning("memory: linha inválida ignorada em editions.jsonl")
    return records[-n:]


def _resolve_sources_used(content: dict, source_index: dict | None) -> list:
    """Fontes realmente usadas na edição, como source_id canônico (= chave do
    sources_config), derivadas dos itens SELECIONADOS — não do meta.sources_used,
    que o LLM preenche de forma não confiável (vem vazio ou como contagem).

    Estratégia: mapear a URL de cada achado (main_find + quick_finds) → source_id,
    via `source_index` {url: source_id} passado pelo pipeline a partir dos
    filtered_items. Determinístico e independente do LLM. Mantém a ordem de seleção
    e deduplica. Fallback pro meta.sources_used (só se for lista) quando não há índice
    ou nenhuma URL casou — nunca quebra.
    """
    if source_index:
        used: list[str] = []
        seen: set[str] = set()
        items = [content.get("main_find", {})] + content.get("quick_finds", [])
        for item in items:
            sid = source_index.get((item or {}).get("url", ""))
            if sid and sid not in seen:
                seen.add(sid)
                used.append(sid)
        if used:
            return used

    meta_sources = content.get("meta", {}).get("sources_used", [])
    return meta_sources if isinstance(meta_sources, list) else []


def build_memory_record(edition: str, content: dict, source_index: dict | None = None,
                        headline: str = "") -> dict:
    """Monta o registro leve de uma edição a partir do output de curadoria.

    Mantém só o necessário para detectar repetição e conectar follow-ups —
    títulos, entidades, temas e fontes. Usa .get() em tudo: campos novos
    (entities/themes) podem faltar se o LLM não os emitir, e isso não pode quebrar.

    `source_index` ({url: source_id}) vem do pipeline (filtered_items) e permite
    registrar as fontes reais de forma determinística — ver _resolve_sources_used.

    `headline` é a chamada que o leitor viu no assunto do e-mail (sem o "AYA #N — ").
    Guardada para a curadoria não repetir a mesma expressão em dias seguidos (19/12/2026).
    """
    mf = content.get("main_find", {})

    sources = _resolve_sources_used(content, source_index)

    def _source(d: dict) -> str:
        """source_id canônico do item (via URL), "" se não der pra resolver.

        Registrado POR ITEM (não só a lista dedupada em sources_used) pra permitir
        medir concentração de fonte numa edição — ver content_report.py.
        """
        return (source_index or {}).get((d or {}).get("url", ""), "")

    def _entities(d: dict) -> list:
        ents = d.get("entities") or []
        return ents if isinstance(ents, list) else []

    return {
        "edition": edition,
        "date": datetime.now(_BRT).strftime("%Y-%m-%d"),
        "headline": headline or "",
        "main_find": {
            "title": mf.get("title", ""),
            "entities": _entities(mf),
            "source": _source(mf),
            # claim_status pode vir None/ausente — normaliza pra string.
            "claim_status": mf.get("claim_status") or "",
        },
        "quick_finds": [
            {
                "title": qf.get("title", ""),
                "entities": _entities(qf),
                "source": _source(qf),
            }
            for qf in content.get("quick_finds", [])
        ],
        # Seção LANÇAMENTOS (19/12/2026): url guardada para não listar o mesmo post de novo
        # (os feeds de lançamento têm janela de 72h).
        "launches": [
            {"title": li.get("title", ""), "source": _source(li), "url": li.get("url", "")}
            for li in content.get("launches", []) or []
            if isinstance(li, dict)
        ],
        "themes": content.get("themes", []) or [],
        "sources_used": sources,
        # Preenchido depois pelo loop de feedback (🔥/👍/😐) — gancho de calibração.
        "feedback_score": None,
        # Preenchido depois por social_post.py (~3h após o envio) via record_social_outcome().
        # {"linkedin": {"status", "content" (texto gerado + hook + hashtags), "post_id",
        #  "error", "posted_at"}} — guarda o conteúdo de verdade, não só o status, pra
        # servir de base a uma geração automática de posts a partir do histórico.
        "social": None,
    }


# ── Chamadas recentes (19/12/2026) ──────────────────────────────────────────────
# As edições 263, 264, 268 e 271 abriram com a mesma imagem ("a IA sai do chat"), e a
# 261 repetiu "vira decisão de custo" da 254. Nenhuma trava via a chamada: ela não era
# guardada. Agora a curadoria recebe as últimas chamadas no prompt e o código descarta
# a chamada que repete uma expressão de duas palavras de conteúdo de uma delas.
HEADLINE_HISTORY = 14  # a imagem "sai do chat" voltou 10 edições depois (253 → 263)

_HEADLINE_STOP = set(
    "a o as os e de do da dos das em no na nos nas um uma uns umas que para pra com por "
    "pelo pela pelos pelas ao aos à às se sua seu suas seus mais já ou sem sobre entre até "
    "ate isso".split()
)
# Formas do mesmo verbo contam como a mesma palavra ("sai do chat" = "saem do chat").
_HEADLINE_CANON = {
    "saem": "sai", "sair": "sai", "saindo": "sai", "saiu": "sai",
    "entram": "entra", "entrar": "entra", "entrou": "entra",
    "viram": "vira", "virar": "vira", "virou": "vira",
    "ganham": "ganha", "ganhou": "ganha", "chegam": "chega", "chegou": "chega",
    "passam": "passa", "passou": "passa", "começam": "começa", "começou": "começa",
}
# Palavras do assunto da AYA, não da imagem: "agentes de IA" ou "modelos abertos" podem
# voltar; o que não pode voltar é o jeito de dizer.
_HEADLINE_GENERIC = {"ia", "ai", "agente", "modelo", "ferramenta", "lanca", "anuncia"}


# Fórmula "a IA entra/sai/vira/chega" (21/12/2026): em 9 das 26 chamadas da 249 à 274.
_HEADLINE_SUBJECT = {"ia", "ai", "agente", "ferramenta"}
_HEADLINE_MOVE = {"entra", "sai", "vira", "chega"}
_HEADLINE_FORMULA = ("IA", "entra/sai/vira")


def _plain(word: str) -> str:
    w = unicodedata.normalize("NFKD", word.lower())
    return "".join(c for c in w if not unicodedata.combining(c))


def headline_expressions(headline: str) -> set[tuple[str, str]]:
    """Pares de palavras de conteúdo seguidas da chamada, normalizados (sem acento,
    sem plural simples, verbo na forma canônica, sem artigo e preposição)."""
    toks = []
    for w in re.findall(r"\w+", (headline or "").lower()):
        if w in _HEADLINE_STOP:
            continue
        w = _plain(_HEADLINE_CANON.get(w, w))
        if len(w) > 4 and w.endswith("s"):
            w = w[:-1]
        # Infinitivo e plural do verbo viram a mesma palavra: "cobrar"/"cobram" = "cobra" (21/12).
        if len(w) > 4 and w[-1] in "rm":
            w = w[:-1]
        toks.append(w)
    pairs = {(toks[i], toks[i + 1]) for i in range(len(toks) - 1)}
    out = {p for p in pairs if not (set(p) & _HEADLINE_GENERIC)}
    # Fórmula de movimento (21/12): chamada que ABRE com "IA/agentes/ferramentas" e traz
    # entra/sai/vira/chega nas 3 palavras seguintes conta como a mesma expressão, troque as
    # palavras como trocar. Na ed. 273 ("A IA entra na auditoria…") a trava por pares não viu
    # a 271 ("A IA sai do chat e entra no atendimento…"). Só no começo: em "Confiança no
    # fornecedor de IA vira…" quem vira é a confiança.
    if toks and toks[0] in _HEADLINE_SUBJECT and any(w in _HEADLINE_MOVE for w in toks[1:4]):
        out.add(_HEADLINE_FORMULA)
    return out


def repeated_headline_expression(headline: str, previous: list[dict]) -> str | None:
    """Motivo se a chamada repete uma expressão de uma chamada recente, ou None.

    `previous`: [{"edition", "headline"}] como em load_recent_headlines()."""
    mine = headline_expressions(headline)
    if not mine:
        return None
    for prev in reversed(previous or []):
        shared = mine & headline_expressions(prev.get("headline", ""))
        if shared:
            expr = ", ".join(" ".join(pair) for pair in sorted(shared))
            return f"repete '{expr}' da chamada da ed.{prev.get('edition', '?')}"
    return None


def _archive_titles() -> dict[str, str]:
    try:
        with open(ARCHIVE_PATH, encoding="utf-8") as f:
            data = json.load(f)
        return {str(e.get("num")): e.get("title", "") for e in data.get("editions", [])}
    except Exception:
        return {}


def load_recent_headlines(n: int = HEADLINE_HISTORY) -> list[dict]:
    """Chamadas (assunto do e-mail) das últimas n edições, da mais antiga para a mais
    recente. Usa o campo `headline` do registro; para edições anteriores a ele, o título
    publicado em archive/editions.json. Nunca levanta: sem dado, devolve []."""
    try:
        records = load_recent_editions(n)
        archive = None
        out = []
        for r in records:
            h = (r.get("headline") or "").strip()
            if not h:
                if archive is None:
                    archive = _archive_titles()
                h = (archive.get(str(r.get("edition", ""))) or "").strip()
            if h:
                out.append({"edition": r.get("edition", "?"), "headline": h})
        return out
    except Exception as err:
        logger.warning(f"memory: falha ao ler chamadas recentes (segue sem): {err}")
        return []


def append_edition(record: dict) -> None:
    """Adiciona um registro ao editions.jsonl (cria memory/ e o arquivo se preciso)."""
    os.makedirs(MEMORY_DIR, exist_ok=True)
    with open(EDITIONS_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    logger.info(f"memory: edição {record.get('edition')} registrada em {EDITIONS_PATH}")


def record_social_outcome(edition: str, platform: str, outcome: dict) -> bool:
    """Registra o resultado de um post social (ex.: LinkedIn) na memória editorial
    permanente — patch atômico no editions.jsonl, mesmo padrão de leitura+reescrita
    usado por feedback_join.py::write_editions.

    Necessário porque append_edition() já rodou ~3h antes (no pipeline principal, ao
    enviar a newsletter), sem saber ainda se o post social vai funcionar — esta função
    é chamada depois, por social_post.py, quando o resultado real existe.

    `outcome` é salvo como veio (status, content, post_id, error, posted_at) — inclui
    o texto do post gerado, não só o status, pra sobreviver além dos 30 dias de retenção
    do artifact do GitHub Actions e servir de base a uma geração automática futura.

    Nunca levanta: social posting é best-effort e um problema aqui (I/O, edição não
    encontrada) não pode quebrar o workflow. Retorna True se encontrou e atualizou o
    registro da edição, False caso contrário.
    """
    if not os.path.exists(EDITIONS_PATH):
        logger.warning(f"memory: editions.jsonl não existe — social da edição {edition} não registrado")
        return False

    try:
        records: list[dict] = []
        with open(EDITIONS_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    logger.warning("memory: linha inválida ignorada em editions.jsonl")

        found = False
        for r in records:
            if str(r.get("edition", "")) == str(edition):
                social = r.get("social") or {}
                social[platform] = outcome
                r["social"] = social
                found = True
                break

        if not found:
            logger.warning(f"memory: edição {edition} não encontrada em editions.jsonl — social não registrado")
            return False

        tmp = EDITIONS_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp, EDITIONS_PATH)
        logger.info(f"memory: social[{platform}] registrado para edição {edition}")
        return True
    except Exception as e:
        logger.warning(f"memory: falha ao registrar social da edição {edition} — {e}")
        return False


# Empresa e seu produto principal contam como UM nome no guard de repetição (25/12/2026).
# "Anthropic" + "Claude" sozinhos já davam 2 entidades em comum: nas ed. 262 a 278, 12
# notícias de outro assunto foram barradas assim (ex.: senhas salvas no Claude × restrição de
# pesquisa da Anthropic). Produto só entra aqui se aparece em quase toda notícia da empresa.
_FLAGSHIP_OF = {
    "claude": "anthropic",
    "chatgpt": "openai",
    "gemini": "google",
    "muse": "meta",
    "copilot": "microsoft",
}
# Quando só sobra empresa + produto, o título decide se é a mesma notícia.
SAME_STORY_TITLE_SIMILARITY = 0.6
SAME_STORY_SHARED_WORDS = 2


def _story_words(title: str) -> set[str]:
    """Radicais das palavras do título que identificam a notícia, sem empresa nem produto."""
    names = set(_FLAGSHIP_OF) | set(_FLAGSHIP_OF.values())
    words = re.findall(r"\w+", (title or "").lower())
    return {
        _plain(w)[:6] for w in words
        if len(w) >= 4 and w not in _HEADLINE_STOP and w not in names
    }


def _same_story(title_a: str, title_b: str) -> bool:
    a, b = (title_a or "").lower().strip(), (title_b or "").lower().strip()
    if not a or not b:
        return True  # sem título não dá para distinguir: mantém o bloqueio
    if SequenceMatcher(None, a, b).ratio() >= SAME_STORY_TITLE_SIMILARITY:
        return True
    return len(_story_words(a) & _story_words(b)) >= SAME_STORY_SHARED_WORDS


def _covered_entities(records: list[dict]) -> list[tuple[str, set, str]]:
    """Entidades de todos os achados (main_find + quick_finds) das edições recentes,
    rotuladas pra debug, com o título. Base compartilhada por check_repetition,
    find_clean_quick_find e find_eligible_quick_find."""
    covered: list[tuple[str, set, str]] = []
    for r in records:
        mf = r.get("main_find", {})
        covered.append(
            (f"ed.{r.get('edition', '?')} «{mf.get('title', '')[:40]}»",
             {e.lower() for e in mf.get("entities", [])}, mf.get("title", ""))
        )
        for qf in r.get("quick_finds", []):
            covered.append(
                (f"ed.{r.get('edition', '?')} «{qf.get('title', '')[:40]}»",
                 {e.lower() for e in qf.get("entities", [])}, qf.get("title", ""))
            )
    return covered


def _overlap(item: dict, covered: list[tuple[str, set, str]], min_shared: int) -> tuple[list, str] | None:
    """Primeira notícia recente que o item repete: >= min_shared entidades em comum.

    Se as entidades em comum são só a empresa e seu produto principal, elas valem como uma,
    e o item só conta como repetido quando o título também indica a mesma notícia."""
    entities = {e.lower() for e in item.get("entities", [])}
    if len(entities) < min_shared:
        return None
    for label, cset, title in covered:
        shared = entities & cset
        if len(shared) < min_shared:
            continue
        distinct = {_FLAGSHIP_OF.get(e, e) for e in shared}
        if len(distinct) >= min_shared or _same_story(item.get("title", ""), title):
            return sorted(shared), label
    return None


def check_repetition(content: dict, records: list[dict], min_shared: int = 2) -> list[dict]:
    """Guard determinístico de deduplicação (não depende do LLM seguir instrução).

    Compara as entidades dos achados selecionados hoje com as das edições recentes.
    Sobreposição de >= min_shared entidades sinaliza provável repetição. min_shared=2
    evita falso-positivo de uma entidade onipresente (ex: 'OpenAI' aparece todo dia).
    Empresa + produto principal (ex: 'Anthropic' + 'Claude') contam como uma: ver _overlap.

    Retorna lista de hits estruturados (vazia se nada repetido):
      {where: 'main_find'|'quick_find', index: int|None, title, shared: [..], matched: label}
    O pipeline decide a ação (logar; dropar quick_finds repetidos; substituir main_find
    repetido — ver find_clean_quick_find).
    """
    covered = _covered_entities(records)

    def _match(item: dict) -> tuple[list, str] | None:
        return _overlap(item, covered, min_shared)

    hits: list[dict] = []

    mf_match = _match(content.get("main_find", {}))
    if mf_match:
        hits.append({"where": "main_find", "index": None,
                     "title": content.get("main_find", {}).get("title", ""),
                     "shared": mf_match[0], "matched": mf_match[1]})

    for i, qf in enumerate(content.get("quick_finds", [])):
        m = _match(qf)
        if m:
            hits.append({"where": "quick_find", "index": i,
                         "title": qf.get("title", ""),
                         "shared": m[0], "matched": m[1]})
    return hits


# Exceção de follow-up: um quick_find que coincide em entidades com edição recente PODE ficar
# se o LLM declarou o que há de novo (campo follow_up) e o título é claramente outro. Trava
# dura em código — o LLM propõe, o guard decide: só quick_find (nunca main), no máximo 1 por
# edição, e título distinto de tudo que saiu na janela (0.6 separa follow-up real, ~0.4–0.5,
# de reformulação da mesma notícia, ~0.9).
FOLLOW_UP_MAX_PER_EDITION = 1
FOLLOW_UP_MIN_CHARS = 15
FOLLOW_UP_MAX_TITLE_SIMILARITY = 0.6


def follow_up_exemptions(content: dict, hits: list[dict], records: list[dict],
                         max_per_edition: int = FOLLOW_UP_MAX_PER_EDITION,
                         max_similarity: float = FOLLOW_UP_MAX_TITLE_SIMILARITY) -> set[int]:
    """Índices (em content['quick_finds']) de quick_finds repetidos que podem ficar por
    serem follow-up legítimo. `hits` vem de check_repetition. Os demais hits seguem sendo
    removidos pelo chamador."""
    recent_titles = []
    for r in records:
        recent_titles.append((r.get("main_find") or {}).get("title", ""))
        recent_titles.extend(qf.get("title", "") for qf in r.get("quick_finds", []))
    recent_titles = [t.lower().strip() for t in recent_titles if t]

    quick_finds = content.get("quick_finds", [])
    kept: set[int] = set()
    for h in hits:
        if h.get("where") != "quick_find" or len(kept) >= max_per_edition:
            continue
        idx = h.get("index")
        if idx is None or idx >= len(quick_finds):
            continue
        qf = quick_finds[idx]
        if len((qf.get("follow_up") or "").strip()) < FOLLOW_UP_MIN_CHARS:
            continue
        title = (qf.get("title") or "").lower().strip()
        if any(SequenceMatcher(None, title, t).ratio() >= max_similarity for t in recent_titles):
            continue
        kept.add(idx)
    return kept


def find_clean_quick_find(quick_finds: list[dict], records: list[dict], min_shared: int = 2) -> int | None:
    """Acha o índice do primeiro quick_find sem sobreposição de entidades com as
    edições recentes — candidato seguro pra promover a main_find quando o main_find
    original repete um achado já publicado. Retorna None se todos também repetirem."""
    covered = _covered_entities(records)
    for i, qf in enumerate(quick_finds):
        if _overlap(qf, covered, min_shared) is None:
            return i
    return None


# Fontes cujo item NÃO pode ser main_find sem corroboração de outra fonte. Reddit: o link do
# item é sempre o permalink do próprio Reddit (sem fonte primária) e o RSS não traz score,
# então "tração" não é verificável. Auditoria: 6 de 105 edições com main_find fraco desse tipo.
LOW_TRUST_MAIN_SOURCES = frozenset({"reddit"})


def main_find_below_bar(item: dict, items_by_url: dict, low_trust=LOW_TRUST_MAIN_SOURCES, *, reviews=None) -> str | None:
    """Barra mínima do destaque: retorna o MOTIVO se o item não pode ser main_find, senão None.

    Regra: item de fonte de baixa confiança só vale como main_find se outra fonte
    independente também cobriu o assunto (cross_source_count >= 2). `items_by_url` mapeia
    url -> SourceItem (do pre-filter); item desconhecido nunca é bloqueado (falha aberta).
    """
    src_item = items_by_url.get((item or {}).get("url", ""))
    if reviews is not None:
        from corroboration import origins
        if src_item is None:
            return "URL sem vínculo com a coleta"
        if src_item.source_id in low_trust and len(origins(src_item, reviews, items_by_url.values())) < 2:
            return f"{src_item.source_id} sem duas origens independentes verificadas"
        return None
    if src_item is None:
        return None
    if src_item.source_id in low_trust and src_item.cross_source_count <= 1:
        return f"{src_item.source_id} sem corroboração de outra fonte"
    return None


def find_eligible_quick_find(quick_finds: list[dict], items_by_url: dict, records: list[dict] | None = None,
                             min_shared: int = 2, low_trust=LOW_TRUST_MAIN_SOURCES, *, reviews=None) -> int | None:
    """Índice do primeiro quick_find que passa na barra do main_find E (se `records` vier)
    não repete edição recente. None se não houver candidato."""
    covered = _covered_entities(records) if records else []
    for i, qf in enumerate(quick_finds):
        if main_find_below_bar(qf, items_by_url, low_trust, reviews=reviews):
            continue
        if covered and _overlap(qf, covered, min_shared) is not None:
            continue
        return i
    return None


def promote_quick_find_to_main(qf: dict) -> dict:
    """Reconstrói um quick_find no formato de main_find, de forma determinística
    (sem chamada de LLM) — usado quando o main_find original precisa ser substituído
    por repetir uma edição recente. O `signal` do quick_find já segue a mesma lógica
    de conteúdo (o que aconteceu + por que importa + linha "→" de implicação prática),
    só falta o formato de main_find (body + bullets em vez de signal único)."""
    signal = (qf.get("signal") or "").strip()
    source = qf.get("source", "")
    # [2026-12-09] Body e bullets não podem carregar o mesmo texto: antes, o body era o
    # signal inteiro e os bullets eram o mesmo signal fatiado, e o achado saía duas vezes
    # no e-mail (ed. 262, feedback de leitor; 17 de 97 notas do vault). Agora o body leva
    # o contexto e o único bullet é a linha "→ No seu trabalho", que vira o callout.
    implication = ""
    if "→" in signal:
        signal, implication = (part.strip() for part in signal.split("→", 1))
    # A fonte já aparece como sujeito da frase? (ex: signal "A Mistral lançou..." com
    # source "Mistral") — evita duplicar o nome ("Segundo Mistral, a Mistral lançou...").
    source_first_word = source.split(" ", 1)[0].lower() if source else ""
    subject_is_source = bool(source_first_word) and source_first_word in signal[:40].lower()

    if signal and source and not subject_is_source and not signal.lower().startswith(("segundo", "de acordo com")):
        # Só reescreve pra minúscula quando a frase abre com artigo (ex: "A Tencent
        # lançou..." → "a Tencent lançou..."); se abre com nome próprio (ex: "Sony
        # Music processa...") mantém a maiúscula pra não quebrar o nome.
        first_word = signal.split(" ", 1)[0].rstrip(",")
        if first_word.lower() in {"a", "o", "as", "os", "uma", "um"}:
            body = f"Segundo {source}, {signal[0].lower()}{signal[1:]}"
        else:
            body = f"Segundo {source}, {signal}"
    else:
        body = signal

    bullets = ["→ " + implication] if implication else []

    return {
        "title": qf.get("title", ""),
        "source": source,
        "body": body,
        "bullets": bullets[:3],
        "url": qf.get("url", ""),
        "display_url": qf.get("display_url", ""),
        "primary_audience": qf.get("primary_audience", "todos"),
        "step5_phrase": qf.get("step5_phrase", ""),
        "claim_status": qf.get("claim_status", ""),
        "entities": qf.get("entities", []),
    }


def _theme_saturation(records: list[dict], min_count: int = 2) -> list[tuple[str, int, list[str]]]:
    """Conta quantas das edições recentes tocaram em cada tema (campo `themes`,
    2-4 macro-temas atribuídos pelo LLM por edição). Retorna só os temas que
    aparecem >= min_count vezes, ordenados do mais pro menos saturado — usado
    pra dar ao prompt um sinal explícito de viés temático entre edições (antes,
    o bloco de memória só listava entidades/títulos, não `themes`)."""
    counts: dict[str, list[str]] = defaultdict(list)
    for r in records:
        ed_label = f"ed.{r.get('edition', '?')}"
        for t in r.get("themes", []) or []:
            counts[t].append(ed_label)
    saturated = [(t, len(eds), eds) for t, eds in counts.items() if len(eds) >= min_count]
    saturated.sort(key=lambda x: -x[1])
    return saturated


def format_memory_block(records: list[dict], headlines: list[dict] | None = None) -> str:
    """Formata as edições recentes como bloco de texto para o prompt de curadoria.

    Retorna string vazia quando não há histórico (primeiras edições) — nesse caso
    o placeholder some do prompt e nenhuma instrução órfã sobre memória aparece.
    """
    if not records:
        return ""

    lines = [
        "═══ MEMÓRIA EDITORIAL — JÁ PUBLICADO (filtro obrigatório, aplique ANTES do AI Gate) ═══",
        "As edições abaixo JÁ SAÍRAM. Regra dura, antes de qualquer outra avaliação:",
        "→ Qualquer item de hoje cujo tema/entidades coincidam com um achado abaixo está PROIBIDO "
        "de virar main_find ou quick_find — A MENOS que o título traga informação comprovadamente "
        "NOVA (novo número, nova decisão, nova consequência) ausente da cobertura anterior.",
        "→ Na dúvida sobre se há informação nova: DESCARTE. Repetir um achado é o pior erro de curadoria.",
        "→ FOLLOW-UP: se houver informação nova, o item só pode ser QUICK_FIND (nunca main_find). "
        "Preencha quick_finds[].follow_up com UMA frase do que é novo, e escreva o título sobre o fato "
        "novo, não sobre o que já saiu. O sistema aceita no máximo 1 follow-up por edição e remove "
        "automaticamente todo item repetido que não tenha follow_up.",
        "",
    ]
    for r in records:
        mf = r.get("main_find", {})
        ents = ", ".join(mf.get("entities", []))
        line = f"[{r.get('date', '?')} · ed.{r.get('edition', '?')}] PRINCIPAL: {mf.get('title', '')}"
        if ents:
            line += f"  (entidades: {ents})"
        lines.append(line)
        qf_titles = [qf.get("title", "") for qf in r.get("quick_finds", []) if qf.get("title")]
        if qf_titles:
            lines.append("    também cobriu: " + " | ".join(qf_titles))
        launch_titles = [li.get("title", "") for li in r.get("launches", []) or [] if li.get("title")]
        if launch_titles:
            lines.append("    lançamentos listados: " + " | ".join(launch_titles))
    lines.append("")

    if headlines:
        lines.append("═══ CHAMADAS RECENTES (assunto do e-mail, da mais antiga à mais recente) ═══")
        lines.append(
            "Regra para edition_headline: NÃO reuse a imagem nem as expressões destas chamadas "
            "(ex.: se uma delas diz que a IA \"sai do chat\", a de hoje não diz de novo, nem com outro "
            "sujeito). Ache outro ângulo. O sistema descarta a chamada que repetir duas palavras "
            "seguidas de uma delas e usa o título do achado no lugar."
        )
        for h in headlines:
            lines.append(f"- ed.{h.get('edition', '?')}: {h.get('headline', '')}")
        lines.append("")

    saturated = _theme_saturation(records)
    if saturated:
        lines.append("═══ TEMAS RECENTES SATURADOS (equilíbrio editorial) ═══")
        lines.append(
            "Os temas abaixo já dominaram múltiplas edições recentes — ver STEP 3 "
            "(anti-signal) pra regra de quando descartar item do mesmo tema hoje:"
        )
        for theme, count, eds in saturated:
            lines.append(f"- {theme}: {count}× ({', '.join(eds)})")
        lines.append("")

    return "\n".join(lines)
