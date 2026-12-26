"""T2. Ensaio local de fontes públicas, sem coleta. python -m scripts.t2_sources arquivo.html"""
from pathlib import Path
import json
import sys

from jinja2 import Environment, FileSystemLoader

from corroboration import Evidence, origins
from memory_store import main_find_below_bar
from pre_filter import _dedup_by_title_with_cross_source, _dedup_by_url
from sources.base import SourceItem

ROOT = Path(__file__).resolve().parents[1]
# Metadados observados, por ordem de entrada no ensaio. Sem pontuação de popularidade.
POST = "https://www.reddit.com/r/nottheonion/comments/1ibygkl/we_tried_out_deepseek_it_worked_well_until_we/"
GUARDIAN = "https://www.theguardian.com/technology/2025/jan/28/we-tried-out-deepseek-it-works-well-until-we-asked-it-about-tiananmen-square-and-taiwan"
ARS = "https://arstechnica.com/ai/2025/01/the-questions-the-chinese-government-doesnt-want-deepseek-ai-to-answer/"
STUDY = "https://www.promptfoo.dev/blog/deepseek-censorship/"
TECH = "https://techcrunch.com/2025/01/29/deepseeks-ai-avoids-answering-85-of-prompts-on-sensitive-topics-related-to-china/"
SOURCES = {
    POST: ("reddit", "We tried out DeepSeek. It worked well, until we asked it about Tiananmen Square and Taiwan"),
    GUARDIAN: ("guardian", "We tried out DeepSeek. It worked well, until we asked it about Tiananmen Square and Taiwan"),
    ARS: ("ars", "The questions the Chinese government doesn’t want DeepSeek AI to answer"),
}

# Chave editorial fixada antes do teste. O post aponta para a apuração do Guardian.
# A origem é o teste, mesmo quando chegamos a ele por um intermediário.
REFUSAL = "Recusa observada em pergunta sobre Tiananmen em janeiro de 2025"
REVIEW = {
    POST: Evidence(REFUSAL, "Guardian", GUARDIAN, True),
    GUARDIAN: Evidence(REFUSAL, "Guardian", GUARDIAN, True),
    ARS: Evidence(REFUSAL, "Ars Technica", ARS, True),
}
# Outra afirmação, outro mapa. Não inferir uma segunda medição a partir da mesma URL.
RATE = {url: Evidence("Cerca de 85% na amostra da Promptfoo", "Promptfoo", STUDY, True)
        for url in (TECH, ARS)}


def compare(urls, *, aligned=False, reviewed=True):
    threshold = json.loads((ROOT / "sources_config.json").read_text(encoding="utf-8"))[
        "pre_filter"]["dedup_similarity_threshold"]
    results = []
    for trial in (False, True):
        items = [SourceItem(REFUSAL if aligned else SOURCES[url][1], url,
                            SOURCES[url][0], SOURCES[url][0], raw_score=0) for url in urls]
        groups = _dedup_by_title_with_cross_source(_dedup_by_url(items), threshold,
                                                   track_origins=trial)
        winner = groups[0]
        reviews = (REVIEW if reviewed else {}) if trial else None
        reason = main_find_below_bar({"url": winner.url}, {i.url: i for i in groups},
                                     reviews=reviews)
        results.append((not reason, winner.cross_source_count, winner.source_id,
                        origins(winner, reviews or {})))
    base, candidate = results
    if base[1:3] != candidate[1:3]:
        raise AssertionError("Regressão na circulação ou na escolha do vencedor")
    return base[0], candidate[0], candidate[1], candidate[3]


def rate_origins():
    # Isola a contagem de origens. Estes veículos não estão sujeitos à barreira Reddit.
    items = [SourceItem("Taxa de recusas", url, channel, channel)
             for url, channel in [(TECH, "techcrunch"), (ARS, "ars")]]
    group, = _dedup_by_title_with_cross_source(items, track_origins=True)
    return origins(group, RATE)


def rows():
    pair = (POST, GUARDIAN)
    triple = (*pair, ARS)
    cases = [
        ("Compartilhamento", pair, False, True, False,
         "O post só encaminha a reportagem. Dois links levam ao teste do Guardian."),
        ("Segundo teste, títulos originais", triple, False, True, True,
         "A Ars também observou uma recusa. Seu título fica em outro grupo. A candidata perde a confirmação."),
        ("Segundo teste, título comum", triple, True, True, True,
         "Com um título comum atribuído no ensaio, o grupo alcança as duas apurações. A regra reconhece ambas."),
        ("Sem revisão, título comum", triple, True, False, False,
         "Retiramos o mapa de origens. A decisão prudente é bloquear por falta de evidência revisada."),
    ]
    for title, urls, aligned, reviewed, expected, note in cases:
        before, after, count, found = compare(urls, aligned=aligned, reviewed=reviewed)
        yield dict(title=title, before=before, after=after, expected=expected, note=note,
                   count=count, found=found, total=len(urls), reviewed=reviewed)


def render():
    env = Environment(loader=FileSystemLoader(ROOT / "scripts"), autoescape=True)
    return env.get_template("t2_sources.html.j2").render(
        rows=list(rows()), rate=rate_origins(), links=[
            ("Reddit", POST), ("The Guardian", GUARDIAN), ("Ars Technica", ARS),
            ("Promptfoo", STUDY), ("TechCrunch", TECH)])


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(render(), encoding="utf-8")
