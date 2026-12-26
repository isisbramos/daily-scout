"""Art. 6º: evidência revisada, fora do texto do modelo e dos campos livres do feed."""
from dataclasses import dataclass
import os

FLAG = "AYA_T2_CORROBORATION"


def enabled(*, dry_run: bool) -> bool:
    return dry_run and os.getenv(FLAG, "").strip().lower() == "true"


@dataclass(frozen=True)
class Evidence:
    # Identificadores canônicos atribuídos na revisão do pacote da data.
    claim: str
    origin: str
    reference: str
    independent: bool = False


@dataclass(frozen=True)
class ReviewedClaims:
    """Recorte revisado da edição. Uma URL pode sustentar alegações distintas."""
    selected: dict[str, str]  # URL candidata -> afirmação sob avaliação
    evidence: dict[str, dict[str, Evidence]]  # afirmação -> URL -> revisão


def origins(item, reviews, package=()):
    """Apenas uma chave explícita permite cruzar grupos do mesmo pacote."""
    urls = dict.fromkeys((item.url, *getattr(item, "_t2_urls", ())))
    if isinstance(reviews, ReviewedClaims):
        claim = reviews.selected.get(item.url)
        if not claim or not claim.strip():
            return ()
        reviews = reviews.evidence.get(claim, {})
        if item.url not in reviews or reviews[item.url].claim != claim:
            return ()
        # Só URLs que sobreviveram ao filtro ou pertencem a um grupo sobrevivente.
        # A chave nunca vem do feed ou da resposta do modelo.
        for member in package:
            urls[member.url] = None
            urls.update(dict.fromkeys(getattr(member, "_t2_urls", ())))
    anchor = reviews.get(item.url)
    if not anchor or not anchor.claim.strip():
        return ()
    found = set()
    references = set()
    for url in urls:
        record = reviews.get(url)
        if (record and record.claim == anchor.claim and record.independent is True
                and record.origin.strip() and record.reference.strip()):
            reference = record.reference.strip()
            if reference not in references:
                found.add(record.origin.strip().casefold())
                references.add(reference)
    return tuple(sorted(found))


def prompt_for_trial(template):
    old = 'indicam que o tema apareceu em múltiplas fontes independentes.'
    example = 'apareceu em 3 fontes independentes — alta relevância'
    if template.count(old) != 1 or template.count(example) != 1:
        raise ValueError("Revisar a instrução de circulação antes de testar T2")
    template = template.replace(example, "circulação em três canais, independência desconhecida")
    return template.replace(old, 'indicam circulação do tema. A lista pode incluir '
                            'republicações e não comprova independência ou veracidade.')


class NoEligibleHighlight(Exception):
    """Encerrar apenas a simulação. Nunca acionar entrega alternativa."""
