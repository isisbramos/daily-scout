"""
AYA — resumo bissemanal para o LinkedIn (entrega por e-mail para revisão).

Duas vezes por semana a AYA escreve um post curto, na voz dela, com o que mais
importou nas edições do período:

- segunda: edições de sexta, sábado, domingo e segunda;
- quinta: edições de terça, quarta e quinta.

O post é uma vitrine: informa por cima e convida a assinar. Por enquanto ele chega
por e-mail e a Isis publica; publicar sozinho fica para depois (decisão de 14/12/2026).

Isolado da edição: só LÊ o que o pipeline já gravou (memory/editions.jsonl,
vault-outbox/03-insights/, archive/editions.json). Não muda prompt, curadoria nem envio.
Roda em .github/workflows/social-digest.yml, depois do pipeline diário.
"""

from __future__ import annotations

import json
import logging
import os
import re
import smtplib
import time
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

logger = logging.getLogger("aya.social-digest")

ROOT = Path(__file__).resolve().parent.parent
EDITIONS_PATH = ROOT / "memory" / "editions.jsonl"
DIGESTS_PATH = ROOT / "memory" / "social_digests.jsonl"
INSIGHTS_DIR = ROOT / "vault-outbox" / "03-insights"
ARCHIVE_PATH = ROOT / "archive" / "editions.json"
LABELS_DIR = ROOT / "debug"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "linkedin_digest.txt"

BRT = timezone(timedelta(hours=-3))

SITE_URL = "assineaya.com.br"

# Fechamento fixo (não passa pelo LLM): a apresentação da AYA e o convite para
# assinar saem sempre iguais e sempre corretos. Para mudar o texto, mude aqui.
CLOSING = (
    "Eu sou a AYA, uma curadoria diária de IA para quem constrói produto com IA. "
    "Toda manhã, poucos minutos com o que muda uma decisão de produto.\n"
    f"Assine grátis: {SITE_URL}"
)

_MONTHS_PT = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
              "agosto", "setembro", "outubro", "novembro", "dezembro")

DEFAULT_HASHTAGS = ["#IA", "#ProductManagement", "#InteligenciaArtificial"]

BODY_MIN_CHARS = 350
BODY_MAX_CHARS = 1100

# Nunca em texto público: nome legado da marca, quem está por trás da AYA, como ela
# funciona por dentro. Comparado em minúsculas.
FORBIDDEN_TERMS = (
    "daily scout",
    "aya's daily",
    "deepseek-v",
    "isis",
    "título",
    "input",
)

# Convite final sem valor (pedido da Isis em 14/12: "pouco chamativo").
GENERIC_INVITES = (
    "mais contexto",
    "leia mais",
    "saiba mais",
    "confira",
    "vale a leitura",
)

_WEEKDAYS_PT = ("segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo")


# ── Janela ───────────────────────────────────────────────────────────────


def digest_window(day: date) -> tuple[date, date] | None:
    """Período coberto pelo post de `day`, ou None se `day` não é dia de post.

    Segunda (weekday 0) cobre sexta→segunda; quinta (weekday 3) cobre terça→quinta.
    """
    if day.weekday() == 0:
        return day - timedelta(days=3), day
    if day.weekday() == 3:
        return day - timedelta(days=2), day
    return None


def period_label(start: date, end: date) -> str:
    return (
        f"de {_WEEKDAYS_PT[start.weekday()]} {start:%d/%m} "
        f"a {_WEEKDAYS_PT[end.weekday()]} {end:%d/%m}"
    )


def header(start: date, end: date) -> str:
    """Abertura fixa: diz ao leitor do LinkedIn o que ele vai ler, para quem e de quando."""
    if start.month == end.month:
        span = f"{start.day} a {end.day} de {_MONTHS_PT[end.month - 1]}"
    else:
        span = f"{start.day} de {_MONTHS_PT[start.month - 1]} a {end.day} de {_MONTHS_PT[end.month - 1]}"
    return f"As principais notícias de IA para Product Managers | {span}"


# ── Leitura do que o pipeline já gravou ──────────────────────────────────


def load_editions(path: Path | None = None) -> list[dict]:
    """Registros do editions.jsonl; se uma edição aparece duas vezes, vale a última."""
    path = path or EDITIONS_PATH
    if not path.exists():
        return []
    by_edition: dict[str, dict] = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("edition"):
                by_edition[str(rec["edition"])] = rec
    return list(by_edition.values())


def editions_in_window(editions: list[dict], start: date, end: date) -> list[dict]:
    out = []
    for rec in editions:
        try:
            d = date.fromisoformat(rec.get("date", ""))
        except ValueError:
            continue
        if start <= d <= end:
            out.append(rec)
    return sorted(out, key=lambda r: (r.get("date", ""), str(r.get("edition"))))


def _parse_insight(text: str) -> dict | None:
    """Lê uma nota do vault-outbox: edição de origem, manchete, corpo e fonte."""
    m = re.search(r"^fonte_edicao:\s*(\S+)", text, re.MULTILINE)
    if not m:
        return None
    edition = m.group(1).strip().strip("'\"")
    title_m = re.search(r"^# (.+)$", text, re.MULTILINE)
    body = text[title_m.end():] if title_m else text
    source_m = re.search(r"^Fonte:\s*(\S+)", body, re.MULTILINE)
    source_url = source_m.group(1) if source_m else ""
    body = body.split("\nFonte:", 1)[0].split("\n---", 1)[0]
    # O LLM da edição escreve o marcador interno "→ No seu trabalho:"; o leitor vê
    # "O que muda pra você?". O post não deve herdar o marcador interno.
    body = body.replace("→ No seu trabalho:", "O que muda pra você:")
    body = re.sub(r"\n{2,}", "\n", body).strip()
    return {
        "edition": edition,
        "title": title_m.group(1).strip() if title_m else "",
        "text": body,
        "source_url": source_url,
    }


def load_insights(directory: Path | None = None) -> dict[str, dict]:
    """Nota do achado do dia por número de edição (só o texto do main_find é salvo)."""
    directory = directory or INSIGHTS_DIR
    out: dict[str, dict] = {}
    if not directory.exists():
        return out
    for p in directory.glob("*.md"):
        try:
            parsed = _parse_insight(p.read_text(encoding="utf-8"))
        except OSError:
            continue
        if parsed:
            out[parsed["edition"].lstrip("0") or "0"] = parsed
    return out


def load_archive_urls(path: Path | None = None) -> dict[str, str]:
    """URL pública de cada edição no arquivo do Buttondown, por número."""
    path = path or ARCHIVE_PATH
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    items = data.get("editions", []) if isinstance(data, dict) else data
    return {str(e.get("num")): e.get("url", "") for e in items if e.get("num")}


# ── Escolha das notícias (ranking em código, antes do LLM) ──────────────
#
# Decisão de 14/12: o código escolhe e ordena as notícias; o LLM só escreve.
# Pontos por item (somados):
#   achado do dia          +2   (já foi o destaque da edição)
#   rótulo P (decisão)     +3   (muda uma decisão de quem usa IA no trabalho)
#   rótulo C (contexto)     0
#   rótulo T (técnico)     -2   (como a IA funciona por dentro; pesa pouco para PM)
#   sem rótulo              0
# Empate: mais recente primeiro. Máximo de 2 itens por edição e 1 por fonte.
# Cliques e feedback de leitor ainda não entram: os cliques não ficam no repo e o
# feedback só existe por edição inteira, uma vez por semana.

SCORE_MAIN_FIND = 2
SCORE_BY_LABEL = {"P": 3, "C": 0, "T": -2}
MAX_ITEMS = 4
MAX_PER_EDITION = 2
MAX_PER_SOURCE = 1


def load_saved_labels(edition: str, directory: Path | None = None) -> dict[str, dict]:
    """Rótulos P/T/C já gravados pelo decision_labels.py (debug/edition_N_labels.json), por título."""
    path = (directory or LABELS_DIR) / f"edition_{edition}_labels.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {it.get("title", ""): {"label": it.get("label", ""), "decision": it.get("decision", "")}
            for it in data.get("items", []) if it.get("title")}


def candidates(window_editions: list[dict], insights: dict[str, dict]) -> list[dict]:
    """Achado do dia e quick finds de cada edição do período, como lista plana."""
    out = []
    for rec in window_editions:
        num = str(rec.get("edition", ""))
        d = date.fromisoformat(rec["date"])
        dia = f"{_WEEKDAYS_PT[d.weekday()]} {d:%d/%m}"
        mf = rec.get("main_find") or {}
        if mf.get("title"):
            insight = insights.get(num.lstrip("0") or "0") or {}
            text = insight.get("text") or ""
            takeaway = ""
            m = re.search(r"O que muda pra você:\s*(.+)", text)
            if m:
                takeaway = m.group(1).strip()
                text = text[:m.start()].strip()
            out.append({"edition": num, "date": rec["date"], "dia": dia, "kind": "achado do dia",
                        "title": mf["title"], "source": mf.get("source", ""),
                        "text": text, "takeaway": takeaway})
        for qf in rec.get("quick_finds") or []:
            if qf.get("title"):
                out.append({"edition": num, "date": rec["date"], "dia": dia, "kind": "outro achado",
                            "title": qf["title"], "source": qf.get("source", ""),
                            "text": "", "takeaway": ""})
    return out


def attach_labels(items: list[dict], labeler=None) -> list[dict]:
    """Põe label/decision em cada item: primeiro o que já está gravado; o que faltar,
    rotula agora com o mesmo juiz do Content Report (decision_labels.py), sem gravar."""
    saved: dict[str, dict[str, dict]] = {}
    for it in items:
        if it["edition"] not in saved:
            saved[it["edition"]] = load_saved_labels(it["edition"])
        hit = saved[it["edition"]].get(it["title"])
        if hit:
            it.update(label=hit["label"], decision=hit["decision"])
    missing = [it for it in items if not it.get("label")]
    if missing:
        try:
            if labeler is None:
                from decision_labels import label_items as labeler
            payload = [{"field": it["kind"], "title": it["title"], "text": it["text"]} for it in missing]
            for it, lab in zip(missing, labeler(payload)):
                it.update(label=lab.get("label", ""), decision=lab.get("decision", ""))
        except Exception as exc:  # sem rótulo, o ranking ainda funciona pelo achado do dia
            logger.warning(f"[RANK] rotulagem falhou, seguindo sem rótulo: {exc}")
    for it in items:
        it.setdefault("label", "")
        it.setdefault("decision", "")
    return items


def score(item: dict) -> int:
    base = SCORE_MAIN_FIND if item["kind"] == "achado do dia" else 0
    return base + SCORE_BY_LABEL.get(item.get("label", ""), 0)


def select_items(items: list[dict], k: int = MAX_ITEMS) -> list[dict]:
    """Os k melhores por pontos, com teto por edição e por fonte. Mais recente desempata."""
    ranked = sorted(items, key=lambda it: (score(it), it["date"]), reverse=True)
    chosen, per_ed, per_src = [], {}, {}
    for it in ranked:
        src = it.get("source") or ""
        if per_ed.get(it["edition"], 0) >= MAX_PER_EDITION:
            continue
        if src and per_src.get(src, 0) >= MAX_PER_SOURCE:
            continue
        chosen.append(it)
        per_ed[it["edition"]] = per_ed.get(it["edition"], 0) + 1
        if src:
            per_src[src] = per_src.get(src, 0) + 1
        if len(chosen) == k:
            break
    for it in chosen:
        logger.info(f"[RANK] {score(it):+d} {it['label'] or '-'} #{it['edition']} {it['kind']}: {it['title'][:80]}")
    return chosen


def build_material(chosen: list[dict], main_text_chars: int = 1200) -> list[dict]:
    """O que o LLM recebe: só os itens escolhidos, já na ordem de importância."""
    return [{
        "ordem": i + 1,
        "edicao": it["edition"],
        "dia": it["dia"],
        "tipo": it["kind"],
        "titulo": it["title"],
        "texto": it["text"][:main_text_chars],
        "o_que_muda_pra_voce": it["takeaway"] or (it.get("decision", "") if it.get("label") == "P" else ""),
    } for i, it in enumerate(chosen)]


# ── Geração ──────────────────────────────────────────────────────────────


def build_prompt(material: list[dict], label: str, template_path: Path = PROMPT_PATH) -> str:
    template = template_path.read_text(encoding="utf-8")
    return template.format(
        period_label=label,
        editions_json=json.dumps(material, ensure_ascii=False, indent=2),
    )


def validate_body(body: str) -> list[str]:
    """Problemas do texto do LLM. Lista vazia = pode seguir."""
    problems = []
    n = len(body)
    if n < BODY_MIN_CHARS:
        problems.append(f"curto demais ({n} caracteres, mínimo {BODY_MIN_CHARS})")
    if n > BODY_MAX_CHARS:
        problems.append(f"longo demais ({n} caracteres, máximo {BODY_MAX_CHARS})")
    low = body.lower()
    for term in FORBIDDEN_TERMS:
        if term in low:
            problems.append(f"termo proibido: {term!r}")
    if "**" in body or re.search(r"^#+ ", body, re.MULTILINE):
        problems.append("markdown no texto")
    if body.count("→") < 2:
        problems.append("menos de 2 assuntos (linhas com →)")
    if SITE_URL in low:
        problems.append("link de assinatura no corpo (o fechamento fixo já traz)")
    if "product manager" in low.split("\n", 1)[0]:
        problems.append("repete a abertura fixa")
    last = body.strip().rsplit("\n", 1)[-1].lower()
    for phrase in GENERIC_INVITES:
        if phrase in last:
            problems.append(f"convite final genérico: {phrase!r}")
    return problems


def clean_hashtags(tags) -> list[str]:
    out = []
    for t in tags or []:
        t = re.sub(r"[^\wÀ-ÿ]", "", str(t))
        if t and f"#{t}".lower() not in {o.lower() for o in out}:
            out.append(f"#{t}")
    return out[:3] or list(DEFAULT_HASHTAGS)


def compose_post(body: str, hashtags: list[str], opening: str = "") -> str:
    head = f"{opening}\n\n" if opening else ""
    return f"{head}{body.strip()}\n\n{CLOSING}\n\n{' '.join(hashtags)}"


def generate_body(prompt: str, max_retries: int = 3) -> dict | None:
    """Chama o LLM (mesma config da edição) e devolve {"body", "editions_used", "hashtags"}."""
    from openai import OpenAI

    from llm_config import DEEPSEEK_BASE_URL, DEEPSEEK_EXTRA_BODY, DEEPSEEK_MODEL

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        logger.error("DEEPSEEK_API_KEY não configurada")
        return None
    client = OpenAI(api_key=api_key, base_url=DEEPSEEK_BASE_URL)

    for attempt in range(1, max_retries + 1):
        try:
            resp = client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.6,
                max_tokens=2048,
                extra_body=DEEPSEEK_EXTRA_BODY,
            )
            raw = (resp.choices[0].message.content or "").strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0]
            data = json.loads(raw)
            body = (data.get("body") or "").replace("\\n", "\n").strip()
            problems = validate_body(body)
            if problems:
                logger.warning(f"[DIGEST] tentativa {attempt}: {'; '.join(problems)}")
                continue
            data["body"] = body
            return data
        except Exception as exc:  # rede, JSON inválido, etc.
            logger.warning(f"[DIGEST] tentativa {attempt}: erro — {exc}")
        if attempt < max_retries:
            time.sleep(2 ** attempt)
    logger.error(f"[DIGEST] nenhum texto válido em {max_retries} tentativas")
    return None


# ── Entrega e registro ───────────────────────────────────────────────────


def email_text(post: str, label: str, window_editions: list[dict], urls: dict[str, str],
               chosen: list[dict] | None = None) -> str:
    lines = [
        f"Post da AYA para o LinkedIn, {label}.",
        "Revise, ajuste se quiser e publique.",
        "",
        "=" * 40,
        post,
        "=" * 40,
        "",
        f"{len(post)} caracteres.",
        "",
        "Notícias escolhidas (pontos: achado do dia +2, decisão P +3, técnico T -2):",
    ]
    for it in chosen or []:
        lines.append(f"- {score(it):+d} [{it.get('label') or '-'}] #{it['edition']} {it['kind']}: {it['title']}")
    lines += ["", "Edições do período:"]
    for rec in window_editions:
        num = str(rec.get("edition"))
        title = (rec.get("main_find") or {}).get("title", "")
        url = urls.get(num.lstrip("0")) or urls.get(num) or ""
        lines.append(f"- #{num} ({rec.get('date')}): {title} {url}".rstrip())
    return "\n".join(lines)


def send_email(subject: str, text: str) -> bool:
    """Envia por SMTP (padrão: Gmail com senha de app). Secrets no GitHub."""
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    to = os.environ.get("DIGEST_EMAIL_TO") or user
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    if not (user and password and to):
        logger.error("SMTP_USER/SMTP_PASSWORD não configurados — e-mail não enviado")
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"AYA <{user}>"
    msg["To"] = to
    msg.set_content(text)
    try:
        with smtplib.SMTP_SSL(host, port, timeout=30) as smtp:
            smtp.login(user, password)
            smtp.send_message(msg)
        logger.info("[DIGEST] e-mail enviado")
        return True
    except Exception as exc:
        logger.error(f"[DIGEST] falha no e-mail: {exc}")
        return False


def already_sent(day: date, path: Path | None = None) -> bool:
    path = path or DIGESTS_PATH
    if not path.exists():
        return False
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("date") == day.isoformat() and rec.get("status") == "emailed":
                return True
    return False


def record_digest(record: dict, path: Path | None = None) -> None:
    """Guarda o post e o status (o post vai ser público; nada de e-mail ou dado interno aqui)."""
    path = path or DIGESTS_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def today_brt() -> date:
    return datetime.now(BRT).date()
