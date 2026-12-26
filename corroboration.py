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


def origins(item, reviews):
    """Exigir a alegação do vencedor e outra apuração revisada no mesmo grupo."""
    anchor = reviews.get(item.url)
    if not anchor or not anchor.claim.strip():
        return ()
    found = set()
    references = set()
    for url in (item.url, *getattr(item, "_t2_urls", ())):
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
