"""T2.3: inspeção de material local. Não visita links nem promove evidências."""
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

from jinja2 import Environment, FileSystemLoader

from pipeline import _prompt_entry
from pre_filter import _dedup_by_title_with_cross_source, _dedup_by_url
from sources.base import SourceItem

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.candidates = set()
        self.active = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.active = dict(attrs).get("href", "")

    def handle_data(self, data):
        if self.active and data.strip().casefold() == "[link]":
            self.candidates.add(self.active)

    def handle_endtag(self, tag):
        if tag == "a":
            self.active = None


def shared_link(entry):
    """Apenas destino indicado explicitamente em HTML do feed. Nunca prova autoria."""
    parser = Links()
    for part in entry.get("content") or []:
        parser.feed(part.get("value", ""))
        parser.close()
        parser.active = None
    if len(parser.candidates) != 1:
        return None
    url, = parser.candidates
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").rstrip(".")
        if (parsed.scheme not in ("http", "https") or not host or parsed.username is not None
                or any(host == d or host.endswith("." + d) for d in ("reddit.com", "redd.it"))
                or any(c.isspace() for c in url)):
            return None
    except ValueError:
        return None
    return url


def probe(trial):
    # URL duplicada, seguida por disputa de título. O último vencedor não é o doador.
    rows = [
        SourceItem("Lançamento", "https://blog.example/a", "feed", "Feed"),
        SourceItem("Anúncio", "https://blog.example/a/", "blog", "Blog",
                   extra={"summary": "Resumo do blog"}),
        SourceItem("Lançamento", "https://www.reddit.com/r/demo/1", "reddit", "Reddit", raw_score=9),
    ]
    group, = _dedup_by_title_with_cross_source(
        _dedup_by_url(rows, track_origins=trial), track_origins=trial)
    return _prompt_entry(group), getattr(group, "_t2_summary_from", None)


def render():
    rows = json.loads((ROOT / "tests/fixtures/t2_coverage.json").read_text(encoding="utf-8"))
    totals = {key: sum(row[key] for row in rows) for key in rows[0]
              if key not in ("edition", "run", "main_position")}
    base, _ = probe(False)
    trial, donor = probe(True)
    target = shared_link({"content": [{"value": '<a href="https://blog.example/a">[link]</a>'}]})
    env = Environment(loader=FileSystemLoader(ROOT / "scripts"), autoescape=True)
    return env.get_template("t2_provenance.html.j2").render(
        rows=rows, t=totals, same=base == trial, donor=donor, target=target)


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(render(), encoding="utf-8")
