"""
AYA — leitura bissemanal para apoiar um post pessoal da Isis no LinkedIn.

O e-mail não contém um post pronto. A AYA organiza os fatos e propõe uma leitura,
uma tensão e perguntas contextualizadas para a Isis desenvolver a própria visão.

- segunda: edições de sexta, sábado, domingo e segunda;
- quinta: edições de terça, quarta e quinta.

Isolado da edição: só LÊ o que o pipeline já gravou. Não muda a curadoria nem o
envio da newsletter. Roda em .github/workflows/social-digest.yml.
"""

from __future__ import annotations

import html as html_lib
import json
import logging
import os
import re
import smtplib
import time
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlparse

logger = logging.getLogger("aya.social-digest")

ROOT = Path(__file__).resolve().parent.parent
EDITIONS_PATH = ROOT / "memory" / "editions.jsonl"
DIGESTS_PATH = ROOT / "memory" / "social_digests.jsonl"
INSIGHTS_DIR = ROOT / "vault-outbox" / "03-insights"
ARCHIVE_PATH = ROOT / "archive" / "editions.json"
LABELS_DIR = ROOT / "debug"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "linkedin_digest.txt"

BRT = timezone(timedelta(hours=-3))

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
# Cliques e feedback de leitor ainda não entram: a ordem dos cliques (clicks_rank) e o
# feedback, que só existe por edição inteira, chegam uma vez por semana.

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
        "fonte": it.get("source", ""),
        "rotulo": it.get("label", ""),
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


REFLECTION_TEXT_FIELDS = (
    "central_fact",
    "change_signal",
    "product_implication",
    "open_tension",
    "reflection_question",
)
MAX_REFLECTION_FIELD_CHARS = 500
VALID_RELATIONSHIPS = {"reforça", "contrasta", "amplia"}


def validate_reflection(brief: dict, material: list[dict]) -> list[str]:
    """Valida o ponto de partida editorial; não valida nem escreve um post."""
    problems = []
    if not isinstance(brief, dict):
        return ["resposta não é um objeto JSON"]

    for field in REFLECTION_TEXT_FIELDS:
        value = brief.get(field)
        if not isinstance(value, str) or not value.strip():
            problems.append(f"campo obrigatório ausente ou vazio: {field}")
        elif len(value.strip()) > MAX_REFLECTION_FIELD_CHARS:
            problems.append(f"campo longo demais: {field}")

    titles = {item["titulo"]: item for item in material}
    central = brief.get("central_item")
    if not isinstance(central, dict):
        problems.append("central_item ausente")
    else:
        title = central.get("titulo")
        edition = str(central.get("edicao", ""))
        if not material or title != material[0].get("titulo") or title not in titles:
            problems.append("central_item não corresponde ao primeiro assunto selecionado")
        elif edition != str(titles[title].get("edicao", "")):
            problems.append("edição do central_item não corresponde ao assunto selecionado")

    optional = brief.get("optional_questions", [])
    if not isinstance(optional, list) or len(optional) > 2:
        problems.append("optional_questions deve conter no máximo 2 perguntas")
    elif any(not isinstance(q, str) or not q.strip() or len(q) > 280 for q in optional):
        problems.append("optional_questions contém uma pergunta inválida")

    related = brief.get("related_items", [])
    if not isinstance(related, list) or len(related) > 2:
        problems.append("related_items deve conter no máximo 2 notícias")
    else:
        for item in related:
            if not isinstance(item, dict):
                problems.append("related_items contém um item inválido")
                continue
            title = item.get("titulo")
            source = titles.get(title)
            if source is None or str(item.get("edicao", "")) != str(source.get("edicao", "")):
                problems.append("related_item não corresponde a uma notícia selecionada")
            if item.get("relationship") not in VALID_RELATIONSHIPS:
                problems.append("related_item tem relação inválida")
            if not isinstance(item.get("why"), str) or not item["why"].strip() or len(item["why"]) > 280:
                problems.append("related_item precisa explicar a conexão em até 280 caracteres")

    return problems


def generate_reflection(prompt: str, material: list[dict], max_retries: int = 3) -> dict | None:
    """Gera uma leitura estruturada e perguntas; nunca gera o post da Isis."""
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
                temperature=0.4,
                max_tokens=1800,
                extra_body=DEEPSEEK_EXTRA_BODY,
            )
            raw = (resp.choices[0].message.content or "").strip()
            data = json.loads(raw)
            problems = validate_reflection(data, material)
            if problems:
                logger.warning(f"[DIGEST] tentativa {attempt}: {'; '.join(problems)}")
                continue
            return data
        except Exception as exc:  # rede, JSON inválido, etc.
            logger.warning(f"[DIGEST] tentativa {attempt}: erro — {exc}")
        if attempt < max_retries:
            time.sleep(2 ** attempt)
    logger.error("nenhuma leitura válida em %s tentativas", max_retries)
    return None


# ── Entrega e registro ───────────────────────────────────────────────────


def email_text(brief: dict, label: str, window_editions: list[dict], urls: dict[str, str],
               chosen: list[dict] | None = None) -> str:
    """Versão em texto simples do briefing; serve também como fallback de e-mail."""
    central = brief["central_item"]
    lines = [
        f"Leitura inicial da AYA para seu post no LinkedIn — {label}.",
        "Isto é um ponto de partida para reflexão, não um rascunho de post.",
        "", "1. FATO CENTRAL", f"#{central['edicao']} — {central['titulo']}", brief["central_fact"],
        "", "2. O QUE ESTA NOTÍCIA PODE SINALIZAR", brief["change_signal"],
        "", "3. POSSÍVEL IMPLICAÇÃO PARA PRODUTO", brief["product_implication"],
        "", "4. TENSÃO EM ABERTO", brief["open_tension"],
        "", "5. PERGUNTA PRINCIPAL PARA VOCÊ", brief["reflection_question"],
    ]
    optional = brief.get("optional_questions") or []
    if optional:
        lines += ["", "Outras perguntas, se ajudarem:"]
        lines.extend(f"- {question}" for question in optional)
    related = brief.get("related_items") or []
    if related:
        lines += ["", "Conexões possíveis com outras notícias selecionadas:"]
        lines.extend(f"- #{item['edicao']} — {item['titulo']} ({item['relationship']}): {item['why']}" for item in related)
    lines += [
        "", "SUA LEITURA", "O que me chamou atenção:", "",
        "Minha leitura, dúvida ou discordância:", "", "Uma experiência ou exemplo meu que se conecta:", "",
        "Use esta estrutura, mude a ordem ou construa a sua. A AYA não escreveu o post por você.",
        "Este workflow não captura respostas a este e-mail.", "", "NOTÍCIAS DO PERÍODO",
    ]
    for it in chosen or []:
        lines.append(f"- #{it['edition']} [{it.get('label') or 'sem rótulo'}] {it['title']}")
    lines += ["", "EDIÇÕES E FONTES"]
    for rec in window_editions:
        num = str(rec.get("edition"))
        title = (rec.get("main_find") or {}).get("title", "")
        url = urls.get(num.lstrip("0")) or urls.get(num) or ""
        lines.append(f"- #{num} ({rec.get('date')}): {title} {url}".rstrip())
    return "\n".join(lines)


def _email_escape(value: object) -> str:
    return html_lib.escape(str(value or ""), quote=True)


def _safe_http_url(value: str) -> str:
    """Only include ordinary web links in the HTML email."""
    parsed = urlparse(value)
    return value if parsed.scheme in {"http", "https"} and parsed.netloc else ""


def email_html(brief: dict, label: str, window_editions: list[dict], urls: dict[str, str],
               chosen: list[dict] | None = None) -> str:
    """Build a responsive, table-based HTML email with inline styles for email clients."""
    central = brief["central_item"]
    optional = brief.get("optional_questions") or []
    related = brief.get("related_items") or []

    def card(number: str, title: str, text: str, background: str = "#ffffff") -> str:
        return (
            f'<tr><td style="padding:0 0 12px"><table role="presentation" width="100%" '
            f'cellpadding="0" cellspacing="0" border="0" style="background:{background};border:1px solid #e2e8f0;border-radius:12px">'
            f'<tr><td style="padding:18px 20px"><div style="font:700 11px/1.4 Arial,sans-serif;letter-spacing:1px;'
            f'color:#64748b;text-transform:uppercase;margin-bottom:8px">{_email_escape(number)} · {_email_escape(title)}</div>'
            f'<div style="font:15px/1.65 Arial,sans-serif;color:#1e293b;white-space:pre-line">{_email_escape(text)}</div>'
            '</td></tr></table></td></tr>'
        )

    content = [
        card("01", "O fato", f"#{central.get('edicao')} — {central.get('titulo')}\n\n{brief['central_fact']}"),
        card("02", "O que pode estar mudando", brief["change_signal"]),
        card("03", "Onde isso toca produto", brief["product_implication"]),
        card("04", "A tensão em aberto", brief["open_tension"]),
    ]
    question = (
        '<tr><td style="padding:4px 0 22px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        'border="0" style="background:#0f172a;border-radius:14px"><tr><td style="padding:22px 24px">'
        '<div style="font:700 11px/1.4 Arial,sans-serif;letter-spacing:1px;color:#86efac;text-transform:uppercase;margin-bottom:10px">'
        'A pergunta para levar adiante</div><div style="font:600 19px/1.5 Arial,sans-serif;color:#ffffff">'
        f'{_email_escape(brief["reflection_question"])}</div></td></tr></table></td></tr>'
    )
    extra_questions = ""
    if optional:
        items = "".join(f'<li style="padding:0 0 9px;color:#334155;font:14px/1.6 Arial,sans-serif">{_email_escape(q)}</li>' for q in optional)
        extra_questions = (
            '<tr><td style="padding:0 2px 20px"><div style="font:700 12px/1.4 Arial,sans-serif;color:#475569;'
            'text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px">Se quiser continuar pensando</div>'
            f'<ul style="margin:0;padding-left:20px">{items}</ul></td></tr>'
        )
    related_html = ""
    if related:
        items = "".join(
            f'<li style="padding:0 0 9px;color:#334155;font:14px/1.6 Arial,sans-serif"><strong>#{_email_escape(i.get("edicao"))} · '
            f'{_email_escape(i.get("titulo"))}</strong> — {_email_escape(i.get("why"))}</li>' for i in related
        )
        related_html = (
            '<tr><td style="padding:0 0 20px"><div style="font:700 12px/1.4 Arial,sans-serif;color:#475569;'
            'text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px">Conexões com outras notícias</div>'
            f'<ul style="margin:0;padding-left:20px">{items}</ul></td></tr>'
        )
    reflection_prompts = ["O que me chamou atenção", "Minha leitura, dúvida ou discordância", "Uma experiência ou exemplo meu que se conecta"]
    reflection_rows = "".join(
        '<tr><td style="padding:0 0 14px"><div style="font:13px/1.45 Arial,sans-serif;color:#475569;margin-bottom:6px">'
        f'{_email_escape(prompt)}</div><div style="height:22px;border-bottom:1px solid #cbd5e1">&nbsp;</div></td></tr>'
        for prompt in reflection_prompts
    )
    selected = "".join(
        f'<li style="padding:0 0 8px;color:#334155;font:13px/1.5 Arial,sans-serif"><span style="color:#16a34a;font-weight:bold">'
        f'#{_email_escape(it.get("edition"))}</span> · {_email_escape(it.get("title"))}</li>' for it in (chosen or [])
    )
    source_rows = []
    for rec in window_editions:
        num = str(rec.get("edition", ""))
        title = (rec.get("main_find") or {}).get("title", "")
        url = _safe_http_url(urls.get(num.lstrip("0")) or urls.get(num) or "")
        label_text = f"Edição #{num} · {rec.get('date', '')} — {title}"
        if url:
            source_rows.append(f'<li style="padding:0 0 8px;font:13px/1.5 Arial,sans-serif"><a href="{_email_escape(url)}" style="color:#15803d;text-decoration:underline">{_email_escape(label_text)}</a></li>')
        else:
            source_rows.append(f'<li style="padding:0 0 8px;font:13px/1.5 Arial,sans-serif;color:#475569">{_email_escape(label_text)}</li>')

    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f1f5f9">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent">Uma notícia de IA, uma tensão de produto e perguntas para construir sua leitura.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f1f5f9"><tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:640px">
<tr><td style="padding:0 0 14px 4px"><span style="font:800 18px/1 Arial,sans-serif;letter-spacing:2px;color:#0f172a">AYA</span><span style="font:12px/1.4 Arial,sans-serif;color:#64748b;padding-left:10px">LEITURA PARA LINKEDIN</span></td></tr>
<tr><td style="background:#ffffff;border-radius:18px;padding:28px 24px 8px;border-top:5px solid #22c55e">
<div style="font:700 11px/1.4 Arial,sans-serif;letter-spacing:1px;color:#15803d;text-transform:uppercase;margin-bottom:10px">{_email_escape(label)}</div>
<h1 style="font:700 26px/1.2 Arial,sans-serif;letter-spacing:-.4px;color:#0f172a;margin:0 0 12px">Uma notícia. Uma tensão. A sua leitura.</h1>
<p style="font:14px/1.6 Arial,sans-serif;color:#64748b;margin:0 0 24px">Um ponto de partida para refletir — não um rascunho de post.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{''.join(content)}{question}{extra_questions}{related_html}</table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;margin:0 0 22px"><tr><td style="padding:18px 20px">
<div style="font:700 12px/1.4 Arial,sans-serif;color:#0f172a;text-transform:uppercase;letter-spacing:.5px;margin-bottom:14px">Agora, a sua leitura</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{reflection_rows}</table></td></tr></table>
<p style="font:13px/1.6 Arial,sans-serif;color:#64748b;margin:0 0 24px">Use a estrutura, mude a ordem ou siga por outro caminho. A AYA trouxe contexto e perguntas; a leitura é sua. Respostas a este e-mail não são capturadas.</p>
</td></tr><tr><td style="padding:20px 22px 0"><div style="font:700 12px/1.4 Arial,sans-serif;color:#475569;text-transform:uppercase;letter-spacing:.5px;margin-bottom:10px">Outras notícias selecionadas</div><ul style="margin:0 0 18px;padding-left:18px">{selected}</ul>
<div style="font:700 12px/1.4 Arial,sans-serif;color:#475569;text-transform:uppercase;letter-spacing:.5px;margin-bottom:10px">Edições e fontes</div><ul style="margin:0;padding-left:18px">{''.join(source_rows)}</ul>
<p style="font:11px/1.5 Arial,sans-serif;color:#94a3b8;margin:18px 0 0">AYA · Curadoria de novidades sobre IA, todo dia.</p></td></tr>
</table></td></tr></table></body></html>'''


def send_email(subject: str, text: str, html_body: str | None = None) -> bool:
    """Envia e-mail multipart (texto simples + HTML) via SMTP Gmail."""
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
    if html_body:
        msg.add_alternative(html_body, subtype="html")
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
    """Guarda o resumo enviado e o status; respostas pessoais não são coletadas."""
    path = path or DIGESTS_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def today_brt() -> date:
    return datetime.now(BRT).date()
