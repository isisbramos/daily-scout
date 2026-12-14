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


def build_material(window_editions: list[dict], insights: dict[str, dict],
                   main_text_chars: int = 1200) -> list[dict]:
    """O que o LLM recebe por edição: achado do dia (com texto, quando houver) e quick finds."""
    material = []
    for rec in window_editions:
        num = str(rec.get("edition", ""))
        mf = rec.get("main_find") or {}
        insight = insights.get(num.lstrip("0") or "0") or {}
        d = date.fromisoformat(rec["date"])
        text = insight.get("text") or ""
        takeaway = ""
        m = re.search(r"O que muda pra você:\s*(.+)", text)
        if m:
            takeaway = m.group(1).strip()
            text = text[:m.start()].strip()
        material.append({
            "edicao": num,
            "dia": f"{_WEEKDAYS_PT[d.weekday()]} {d:%d/%m}",
            "achado_do_dia": {
                "titulo": mf.get("title", ""),
                "texto": text[:main_text_chars],
                "o_que_muda_pra_voce": takeaway,
            },
            "outros_achados": [q.get("title", "") for q in rec.get("quick_finds", []) if q.get("title")],
            "temas": rec.get("themes", []),
        })
    return material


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


def email_text(post: str, label: str, window_editions: list[dict], urls: dict[str, str]) -> str:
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
        "Edições do período:",
    ]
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
