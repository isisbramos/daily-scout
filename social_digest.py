"""
AYA — ponto de partida bissemanal para um post pessoal no LinkedIn, entregue por e-mail.

Uso:
  python social_digest.py                       # hoje (só faz algo em segunda e quinta)
  python social_digest.py --preview             # mostra a leitura, não envia nem registra
  python social_digest.py --date 2026-12-14     # simula a leitura de uma data
  python social_digest.py --force               # reenvia mesmo se já saiu nesta data

Env: DEEPSEEK_API_KEY, SMTP_USER, SMTP_PASSWORD, DIGEST_EMAIL_TO (opcional),
SMTP_HOST/SMTP_PORT (opcional, padrão Gmail). Detalhes em social/digest.py.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from datetime import date, datetime

from social import digest

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("aya.social-digest")


def _summary(text: str) -> None:
    """Escreve no resumo do run do GitHub Actions (aparece na tela, sem abrir o log)."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def run(day: date, preview: bool = False, force: bool = False) -> int:
    window = digest.digest_window(day)
    if window is None:
        logger.info(f"{day} não é segunda nem quinta — sem leitura hoje.")
        return 0
    if not preview and not force and digest.already_sent(day):
        logger.info(f"Leitura de {day} já foi enviada — nada a fazer.")
        return 0

    start, end = window
    label = digest.period_label(start, end)
    editions = digest.editions_in_window(digest.load_editions(), start, end)
    nums = [str(r.get("edition")) for r in editions]
    logger.info(f"Período {label}: edições {nums or 'nenhuma'}")

    # A edição do próprio dia precisa estar gravada. Sem ela, este run veio de um
    # dry run ou de uma edição que falhou: espera o próximo run (ou --force manual).
    if not force and not any(r.get("date") == day.isoformat() for r in editions):
        logger.warning(f"Edição de {day} ainda não está em memory/editions.jsonl — pulando.")
        _summary(f"Leitura para LinkedIn: edição de {day} não encontrada, nada enviado.")
        return 0
    if not editions:
        logger.error("Nenhuma edição no período.")
        return 1

    pool = digest.attach_labels(digest.candidates(editions, digest.load_insights()))
    chosen = digest.select_items(pool)
    if not chosen:
        logger.error("Nenhuma notícia elegível no período.")
        return 1
    material = digest.build_material(chosen)
    prompt = digest.build_prompt(material, label)
    result = digest.generate_reflection(prompt, material)
    if not result:
        _summary("Leitura para LinkedIn: a AYA não gerou um ponto de partida válido.")
        return 1

    text = digest.email_text(result, label, editions, digest.load_archive_urls(), chosen)
    print("\n" + "=" * 60 + f"\nLEITURA DA AYA — {label}\n" + "=" * 60)
    print(text)
    print("=" * 60 + "\n")
    _summary(f"## Leitura da AYA para seu post — {label}\n\n{text}\n")

    if preview:
        return 0

    first, last = nums[0], nums[-1]
    subject = f"Leitura da AYA para seu post — {digest._WEEKDAYS_PT[day.weekday()]} {day:%d/%m} (#{first} a #{last})"
    html_body = digest.email_html(result, label, editions, digest.load_archive_urls(), chosen)
    sent = digest.send_email(subject, text, html_body)
    digest.record_digest({
        "date": day.isoformat(),
        "window": [start.isoformat(), end.isoformat()],
        "editions": nums,
        "chosen": [{"edition": it["edition"], "title": it["title"], "label": it["label"],
                    "score": digest.score(it)} for it in chosen],
        "brief": result,
        "status": "emailed" if sent else "email_failed",
        "generated_at": datetime.now(digest.BRT).isoformat(timespec="seconds"),
    })
    return 0 if sent else 1


def main() -> None:
    p = argparse.ArgumentParser(description="AYA — leitura para post pessoal bissemanal no LinkedIn")
    p.add_argument("--date", help="data do post (AAAA-MM-DD); padrão: hoje em BRT")
    p.add_argument("--preview", action="store_true", help="só mostra a leitura, sem enviar ou registrar")
    p.add_argument("--force", action="store_true", help="envia mesmo se já saiu ou se falta a edição do dia")
    args = p.parse_args()
    day = date.fromisoformat(args.date) if args.date else digest.today_brt()
    sys.exit(run(day, preview=args.preview, force=args.force))


if __name__ == "__main__":
    main()
