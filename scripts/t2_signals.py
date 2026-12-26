"""Ensaio offline de indícios de origem. Não gera Evidence nem decide publicação."""
from dataclasses import dataclass
import re
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Signal:
    kind: str
    origin: str = ""
    cue: str = ""


UNKNOWN = Signal("inconclusivo")
# Marcadores exploratórios do inglês jornalístico. Não são um classificador geral.
NAME = r"([A-Z][a-zA-Z0-9-]+)"
ATTRIBUTIONS = (
    re.compile(r"\b(?:[Rr]eport from (?:the folks at )?|[Aa]ccording to |[Ss]egundo )" + NAME),
    re.compile(r"\b" + NAME + r" (?:found that|reported that|said that|told |afirmou que)"),
    re.compile(r"^" + NAME + r"(?:’s|'s) [^.]{1,130}?\b(?:company )?spokesperson told\b"),
    re.compile(r"^" + NAME + r" [^.]{1,90}?, telling (?=[A-Z])"),
)
DIRECT = re.compile(r"\b(?:we (?:tested|asked|measured|observed)|our (?:tests|testing)|"
                    r"[A-Za-z]+[’']s? (?:own spot-checks|testing)|[A-Za-z]+ asked|testamos|medimos)\b", re.I)
NEGATIVE = re.compile(r"\b(?:did not test|didn.t test|not verified|não testamos|"
                      r"unverified|reportedly|allegedly|não verificamos|did not find)\b", re.I)


def inspect(url, text, terms):
    """Busca apenas pistas próximas aos termos da afirmação. Sem título ou gabarito."""
    if not text or not terms or any(not term.strip() for term in terms):
        return UNKNOWN
    host = (urlsplit(url).hostname or "").removeprefix("www.")
    if urlsplit(url).scheme not in ("http", "https") or not host or host == "reddit.com" or host.endswith(".reddit.com"):
        return UNKNOWN
    signals = {}
    for paragraph in text.splitlines():
        block = " ".join(paragraph.split())
        if not block or len(block) > 600:
            continue
        normalized = re.sub(r"\s+percent\b", "%", block.casefold())
        if not all(re.search(r"(?<!\w)" + re.escape(t.casefold()) + r"(?!\w)", normalized)
                   for t in terms):
            continue
        if NEGATIVE.search(block):
            return UNKNOWN
        for pattern in ATTRIBUTIONS:
            for match in pattern.finditer(block):
                origin = match[1].casefold()
                signals["atribuição", origin] = Signal("atribuição", origin, match[0])
        own = DIRECT.search(block)
        if own:
            # Uma redação pode descrever o teste de outra. Não atribuir isso a si.
            cue = own[0].casefold()
            prefix = re.split("[’' ]", cue)[0]
            if prefix not in {"we", "our", "testamos", "medimos"} and prefix != host.split(".")[0]:
                return UNKNOWN
            signals["teste relatado", host] = Signal("teste relatado", host, own[0])
    return next(iter(signals.values())) if len(signals) == 1 else UNKNOWN


def assess(documents, terms):
    """Só devolve hipóteses para revisão. Domínios distintos não provam independência."""
    signals = [inspect(url, body, terms) for url, body in documents]
    keys = {s.origin for s in signals}
    kinds = {s.kind for s in signals}
    if len(signals) >= 2 and kinds == {"atribuição"} and len(keys) == 1:
        return "Origem comum sugerida", signals
    if kinds == {"teste relatado"} and len(keys) > 1:
        return "Verificar testes separados", signals
    return "Inconclusivo", signals
