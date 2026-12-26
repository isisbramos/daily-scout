"""python -m scripts.t2_autonomy /tmp/AYA-T2.2.html — sem rede, SDK ou envio."""
import json
from pathlib import Path
import sys

from jinja2 import Environment, FileSystemLoader

from scripts.t2_signals import assess

ROOT = Path(__file__).resolve().parents[1]
# Fragmentos selecionados manualmente. […] indica cortes. Termos fornecidos, sem mapa de origens.
ARS = "https://arstechnica.com/ai/2025/01/the-questions-the-chinese-government-doesnt-want-deepseek-ai-to-answer/"
GUARDIAN = "https://www.theguardian.com/technology/2025/jan/28/we-tried-out-deepseek-it-works-well-until-we-asked-it-about-tiananmen-square-and-taiwan"
TECH = "https://techcrunch.com/2025/01/29/deepseeks-ai-avoids-answering-85-of-prompts-on-sensitive-topics-related-to-china/"
REUTERS = "https://www.reuters.com/technology/artificial-intelligence/openais-weekly-active-users-surpass-400-million-2025-02-20/"
USERS = "https://techcrunch.com/2025/02/20/openai-now-serves-400-million-users-every-week/"
ARS_BODY = (
    "PromptFoo found that a full 85 percent were answered with repetitive “canned refusals”\n"
    "Ars’ testing […] Tiananmen Square Massacre […] DeepSeek R1 apologized"
)
RFA = "https://www.rfa.org/english/china/2025/01/31/china-deepseek-sensitive-questions/"
GUARDIAN_BODY = "We asked DeepSeek’s AI […] did not provide answers […] Tiananmen Square"
ORIGINAL = "https://techcrunch.com/2025/08/04/openai-says-chatgpt-is-on-track-to-reach-700m-weekly-users/"
REPRINT = "https://finance.yahoo.com/news/openai-says-chatgpt-track-reach-152513335.html"
PROJECTION = "the chatbot is on track to hit 700 million weekly active users this week, the company says."
CASES = (
    ("Recusa pontual do DeepSeek", "28–29 jan 2025", ("DeepSeek", "Tiananmen"),
     ((GUARDIAN, GUARDIAN_BODY),
      (ARS, ARS_BODY))),
    ("Taxa de recusas na amostra", "29 jan 2025", ("85%",),
     ((TECH, "A new report from the folks at PromptFoo […] refused to answer some 85%"),
      (ARS, ARS_BODY))),
    ("Usuários semanais da OpenAI", "20 fev 2025", ("400 million", "weekly active users"),
     ((REUTERS, "OpenAI's weekly active users surged past 400 million in February, a company spokesperson told Reuters"),
      (USERS, "OpenAI is increasingly looking like a consumer company, telling CNBC that it now has 400 million weekly active users."))),
    ("Segunda comparação da recusa", "28–31 jan 2025", ("DeepSeek", "Tiananmen"),
     ((GUARDIAN, GUARDIAN_BODY),
      (RFA, "RFA asked about the Tiananmen Square Massacre […] DeepSeek replied, “I am sorry, I cannot answer that question.”"))),
    ("Projeção de usuários do ChatGPT", "04 ago 2025 · teste posterior", ("700 million", "weekly active users"),
     ((ORIGINAL, PROJECTION), (REPRINT, PROJECTION))),
)


def archive():
    rows = []
    for letter in "abc":
        path = ROOT / "tests" / "fixtures" / "replay" / f"2026-11-17_{letter}_items.json"
        rows.extend(json.loads(path.read_text(encoding="utf-8")))
    reddit = [r for r in rows if r["source_id"] == "reddit"]
    def coverage(items):
        return (len(items), len({r["url"] for r in items}),
                sum(bool(r.get("summary") or r.get("excerpt")) for r in items))
    return coverage(rows), coverage(reddit)


def evaluate():
    # Ler a chave somente depois de calcular todas as respostas.
    results = [assess(docs, terms) for _, _, terms, docs in CASES]
    key = json.loads((ROOT / "tests/fixtures/t2_signals_key.json").read_text(encoding="utf-8"))
    for (name, date, terms, docs), (decision, signals) in zip(CASES, results, strict=True):
        expected = key[name]
        yield dict(name=name, date=date, terms=terms, documents=list(zip(docs, signals)),
                   decision=decision, expected=expected["decision"], reason=expected["reason"],
                   ok=decision == expected["decision"] and
                   sorted(s.origin for s in signals) == sorted(expected["origins"]))


def render():
    rows = list(evaluate())
    env = Environment(loader=FileSystemLoader(ROOT / "scripts"), autoescape=True)
    return env.get_template("t2_autonomy.html.j2").render(
        rows=rows, passed=sum(row["ok"] for row in rows), coverage=archive())


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(render(), encoding="utf-8")
