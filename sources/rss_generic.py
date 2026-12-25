"""
Generic RSS Source — reusável para qualquer feed RSS.
Usado para AI lab blogs (Anthropic, OpenAI, DeepMind) e fontes geográficas (SCMP, Rest of World).
Config-driven: cada instância é definida no sources_config.json.
"""
from __future__ import annotations

import calendar
import logging
import re
import time

from sources.base import BaseSource, SourceItem, SourceRegistry, clean_summary, fetch_feed

logger = logging.getLogger("daily-scout")


# ── AI Lab Blogs ─────────────────────────────────────────────────────

@SourceRegistry.register
class AnthropicBlogSource(BaseSource):
    source_id = "anthropic_blog"
    source_name = "Anthropic Blog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/feed_anthropic_news.xml"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Anthropic Blog",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class OpenAIBlogSource(BaseSource):
    source_id = "openai_blog"
    source_name = "OpenAI Blog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://openai.com/blog/rss.xml"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="OpenAI Blog",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class DeepMindBlogSource(BaseSource):
    source_id = "deepmind_blog"
    source_name = "Google DeepMind Blog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://deepmind.google/blog/rss.xml"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Google DeepMind Blog",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class MetaAIBlogSource(BaseSource):
    source_id = "meta_ai_blog"
    source_name = "Meta Newsroom"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://about.fb.com/news/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Meta AI Research",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class AppleMLResearchSource(BaseSource):
    source_id = "apple_ml_research"
    source_name = "Apple Machine Learning Research"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://machinelearning.apple.com/rss.xml"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Apple Machine Learning Research",
            limit=self.limit,
            default_category="ai",
        )


# ── Europe Primary (Onda 2) ──────────────────────────────────────────

@SourceRegistry.register
class MistralReleasesSource(BaseSource):
    source_id = "mistral_releases"
    source_name = "Mistral Releases (GitHub)"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 10)
        self.feed_url = self.config.get(
            "rss_url",
            "https://github.com/mistralai/mistral-inference/releases.atom",
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Mistral Releases",
            limit=self.limit,
            default_category="ai",
        )


# ── China Primary (Onda 2) ───────────────────────────────────────────

@SourceRegistry.register
class QwenBlogSource(BaseSource):
    source_id = "qwen_blog"
    source_name = "Qwen LM Blog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://qwenlm.github.io/blog/index.xml"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Qwen LM Blog",
            limit=self.limit,
            default_category="ai",
        )


# ── Developer Tooling / Releases ─────────────────────────────────────

@SourceRegistry.register
class HuggingFaceBlogSource(BaseSource):
    source_id = "huggingface_blog"
    source_name = "HuggingFace Blog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://huggingface.co/blog/feed.xml"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="HuggingFace Blog",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class GitHubBlogSource(BaseSource):
    source_id = "github_blog"
    source_name = "The GitHub Blog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://github.blog/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="The GitHub Blog",
            limit=self.limit,
            default_category="dev",
        )


# ── Editorial Voice ──────────────────────────────────────────────────

@SourceRegistry.register
class SimonWillisonSource(BaseSource):
    source_id = "simon_willison"
    source_name = "Simon Willison's Weblog"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://simonwillison.net/atom/everything/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Simon Willison",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class EthanMollickSource(BaseSource):
    source_id = "ethan_mollick"
    source_name = "Ethan Mollick — One Useful Thing"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://www.oneusefulthing.org/feed"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Ethan Mollick",
            limit=self.limit,
            default_category="ai",
        )


@SourceRegistry.register
class StratecherySource(BaseSource):
    source_id = "stratechery"
    source_name = "Stratechery (Ben Thompson)"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 10)
        self.feed_url = self.config.get(
            "rss_url", "https://stratechery.com/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Stratechery",
            limit=self.limit,
            default_category="tech",
        )


# ── AI Journalism ────────────────────────────────────────────────────

@SourceRegistry.register
class MITTechReviewSource(BaseSource):
    source_id = "mit_tech_review"
    source_name = "MIT Technology Review"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://www.technologyreview.com/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="MIT Technology Review",
            limit=self.limit,
            default_category="tech",
        )


# ── T1 Primary Sources ───────────────────────────────────────────────

@SourceRegistry.register
class ArxivAISource(BaseSource):
    source_id = "arxiv_ai"
    source_name = "arXiv (cs.AI / cs.LG / cs.CL)"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feeds = self.config.get("feeds", {
            "cs_ai": "https://rss.arxiv.org/rss/cs.AI",
            "cs_lg": "https://rss.arxiv.org/rss/cs.LG",
            "cs_cl": "https://rss.arxiv.org/rss/cs.CL",
        })

    def fetch(self) -> list[SourceItem]:
        all_items = []
        for feed_key, feed_url in self.feeds.items():
            items = _fetch_rss(
                feed_url=feed_url,
                source_id=self.source_id,
                source_label=f"arXiv ({feed_key.replace('_', '.').upper()})",
                limit=self.limit,
                default_category="ai",
                keep_summary=True,
            )
            all_items.extend(items)
        seen: set[str] = set()
        unique: list[SourceItem] = []
        for item in all_items:
            if item.url not in seen:
                seen.add(item.url)
                unique.append(item)
        return unique[:self.limit]


# ── Brazil / LatAm ───────────────────────────────────────────────────

# Keywords para filtrar a Agência Brasil (firehose geral → só AI/tech gov)
_AGENCIA_BRASIL_KEYWORDS = [
    "inteligência artificial", "inteligencia artificial", "ia", "ia generativa",
    "chatgpt", "openai", "big techs", "big tech",
    "mcti", "serpro", "anatel",
    "governo digital", "transformação digital", "digitalização do estado",
    "cibersegurança", "segurança cibernética",
    "plano brasileiro de ia", "estratégia nacional", "marco legal da ia", "pl 2338",
    "dados pessoais", "lgpd", "anpd",
    "reconhecimento facial", "algoritmo governamental", "algoritmos",
    "deepfake", "deepfakes", "data center", "data centers", "datacenter", "semicondutores",
    "supercomputador", "soberania digital", "plataformas digitais",
]


def _matches_keywords(title: str, keywords: list[str]) -> bool:
    """Palavra inteira, não substring: "ia" não pode casar dentro de "polícia"."""
    t = title.lower()
    return any(re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", t) for kw in keywords)


@SourceRegistry.register
class AgenciaBrasilSource(BaseSource):
    source_id = "agencia_brasil"
    source_name = "Agência Brasil (EBC)"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 30)
        self.feed_url = self.config.get(
            "rss_url",
            "https://agenciabrasil.ebc.com.br/feed/ultimasnoticias/feed.xml",
        )
        self.keywords = [k.lower() for k in self.config.get("keywords", _AGENCIA_BRASIL_KEYWORDS)]

    def fetch(self) -> list[SourceItem]:
        raw = _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Agência Brasil",
            limit=self.limit,
            default_category="regulacao",
        )
        filtered = [item for item in raw if _matches_keywords(item.title, self.keywords)]
        logger.info(f"  [{self.source_id}] {len(raw)} raw → {len(filtered)} após filtro de keywords")
        return filtered


# Câmara dos Deputados (25/12/2026): só termos de IA. Amostra de 2.490 notícias (jul–dez/2026):
# "big techs", "plataformas digitais" e "dados pessoais" traziam imposto e moderação, que não
# mudam decisão de PM, então ficaram fora (a Agência Brasil mantém a lista larga).
_CAMARA_KEYWORDS = [
    "inteligência artificial", "inteligencia artificial", "ia", "ia generativa",
    "chatgpt", "openai", "marco legal da ia", "pl 2338",
    "deepfake", "deepfakes", "algoritmo", "algoritmos",
    "reconhecimento facial", "data center", "data centers",
]


@SourceRegistry.register
class CamaraNoticiasSource(BaseSource):
    """Agência Câmara: projetos de lei e votações que mudam o uso de IA.

    Lê dois feeds: o tema Ciência e Tecnologia (~8 itens/semana) e as últimas notícias
    (20 itens, ~1 dia), porque o tema sozinho perde PL de IA de outras áreas (ex.: o que
    proíbe trocar professor por IA saiu em Educação). Filtro de keyword no título.
    """

    source_id = "camara_noticias"
    source_name = "Agência Câmara (Câmara dos Deputados)"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 30)
        self.feeds = self.config.get("feeds", {
            "tema_ciencia_tecnologia": "https://www.camara.leg.br/noticias/rss/dinamico/CIENCIA-E-TECNOLOGIA",
            "ultimas": "https://www.camara.leg.br/noticias/rss/ultimas-noticias",
        })
        self.keywords = [k.lower() for k in self.config.get("keywords", _CAMARA_KEYWORDS)]

    def fetch(self) -> list[SourceItem]:
        raw: list[SourceItem] = []
        for feed_url in self.feeds.values():
            raw.extend(_fetch_rss(
                feed_url=feed_url,
                source_id=self.source_id,
                source_label="Agência Câmara",
                limit=self.limit,
                default_category="regulacao",
            ))
        seen: set[str] = set()
        filtered: list[SourceItem] = []
        for item in raw:
            if item.url in seen or not _matches_keywords(item.title, self.keywords):
                continue
            seen.add(item.url)
            filtered.append(item)
        logger.info(f"  [{self.source_id}] {len(raw)} raw → {len(filtered)} após filtro de keywords")
        return filtered


@SourceRegistry.register
class MITTechReviewBrasilSource(BaseSource):
    source_id = "mit_tech_review_brasil"
    source_name = "MIT Technology Review Brasil"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 10)
        self.feed_url = self.config.get(
            "rss_url", "https://mittechreview.com.br/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="MIT Tech Review Brasil",
            limit=self.limit,
            default_category="tech",
        )


# ── Geographic Diversity Sources ─────────────────────────────────────

@SourceRegistry.register
class SCMPTechSource(BaseSource):
    source_id = "scmp_tech"
    source_name = "South China Morning Post — Tech"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://www.scmp.com/rss/36/feed"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="SCMP Tech",
            limit=self.limit,
            default_category="tech",
        )


@SourceRegistry.register
class RestOfWorldSource(BaseSource):
    source_id = "rest_of_world"
    source_name = "Rest of World"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://restofworld.org/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="Rest of World",
            limit=self.limit,
            default_category="tech",
        )


@SourceRegistry.register
class TechNodeSource(BaseSource):
    source_id = "technode"
    source_name = "TechNode"

    def __init__(self, config: dict | None = None):
        super().__init__(config)
        self.limit = self.config.get("limit", 15)
        self.feed_url = self.config.get(
            "rss_url", "https://technode.com/feed/"
        )

    def fetch(self) -> list[SourceItem]:
        return _fetch_rss(
            feed_url=self.feed_url,
            source_id=self.source_id,
            source_label="TechNode",
            limit=self.limit,
            default_category="tech",
        )


# ── Fontes de lançamento de produto (01/12/2026) ─────────────────────
# Release notes e blogs de produto das ferramentas que um PM usa. Os blogs
# institucionais não cobrem funcionalidade nova (ex.: anthropic_blog só traz
# notícia corporativa). Cada classe só muda id, rótulo, URL padrão e categoria.

def _release_source(cls_name: str, sid: str, name: str, url: str, category: str):
    """Cria e registra uma fonte RSS de lançamento de produto."""

    class _Source(BaseSource):
        source_id = sid
        source_name = name

        def __init__(self, config: dict | None = None):
            super().__init__(config)
            self.limit = self.config.get("limit", 10)
            self.feed_url = self.config.get("rss_url", url)

        def fetch(self) -> list[SourceItem]:
            return _fetch_rss(
                feed_url=self.feed_url,
                source_id=self.source_id,
                source_label=name,
                limit=self.limit,
                default_category=category,
            )

    _Source.__name__ = cls_name
    _Source.__qualname__ = cls_name
    return SourceRegistry.register(_Source)


ClaudeBlogSource = _release_source(
    "ClaudeBlogSource", "claude_blog", "Claude Blog", "https://claude.com/blog/rss.xml", "ai")
GoogleAIBlogSource = _release_source(
    "GoogleAIBlogSource", "google_ai_blog", "Google AI Blog", "https://blog.google/technology/ai/rss/", "ai")
FigmaReleasesSource = _release_source(
    "FigmaReleasesSource", "figma_releases", "Figma Release Notes", "https://www.figma.com/release-notes/feed/atom.xml", "dev")
NotionReleasesSource = _release_source(
    "NotionReleasesSource", "notion_releases", "Notion Releases", "https://www.notion.com/releases/rss.xml", "dev")
# Imprensa tech BR, só a editoria de IA (14/12/2026). Não é release note, mas
# usa o mesmo molde: RSS simples, sem filtro de keyword (o feed do tema já filtra).
TecnoblogSource = _release_source(
    "TecnoblogSource", "tecnoblog", "Tecnoblog", "https://tecnoblog.net/tema/inteligencia-artificial/feed/", "ai")


# ── Shared RSS fetch logic ───────────────────────────────────────────

def _fetch_rss(
    feed_url: str,
    source_id: str,
    source_label: str,
    limit: int = 15,
    default_category: str = "tech",
    keep_summary: bool = True,
) -> list[SourceItem]:
    """Fetch genérico de RSS feed. Retorna SourceItems normalizados.

    keep_summary=True (padrão) guarda o resumo do feed em extra["summary"] (texto limpo).
    Até a ed. 242 só as fontes de pesquisa ligavam isso, e a curadoria escrevia
    lançamentos só a partir do título (ed. 242, Gemini 4 Neon: "nenhum desses
    pontos está no título"). Desde então vale para todo feed; quem não quiser
    passa keep_summary=False.
    """
    items = []

    try:
        feed = fetch_feed(feed_url)
        if feed.bozo and not feed.entries:
            logger.warning(f"  [{source_id}] feed ilegível — {feed.bozo_exception}")
            return []

        for entry in feed.entries[:limit]:
            # Sem published_parsed/updated_parsed (feed sem data reconhecível pelo
            # feedparser — ex: research.facebook.com), assume "agora" em vez de
            # timestamp 0.0. O filtro de recência em pre_filter.py descarta tudo
            # que não seja das últimas 24h — timestamp 0.0 (epoch 1970) reprova
            # SEMPRE, mesmo que o post seja de hoje, excluindo a fonte pra sempre.
            ts = time.time()
            if entry.get("published_parsed"):
                ts = calendar.timegm(entry["published_parsed"])
            elif entry.get("updated_parsed"):
                ts = calendar.timegm(entry["updated_parsed"])

            # Tenta extrair categorias/tags
            categories = [
                tag.get("term", "")
                for tag in entry.get("tags", [])
            ]

            # Categorização básica via keywords no título
            title = entry.get("title", "")
            category = _categorize_by_title(title, categories, default_category)

            extra = {"rss_categories": categories}
            if keep_summary:
                summary = clean_summary(entry.get("summary") or entry.get("description"))
                if summary:
                    extra["summary"] = summary

            items.append(SourceItem(
                title=title,
                url=entry.get("link", ""),
                source_id=source_id,
                source_label=source_label,
                timestamp=ts,
                raw_score=0,  # RSS feeds não têm engagement data
                num_comments=0,
                category=category,
                extra=extra,
            ))

        if not items:
            logger.warning(f"  [{source_id}] feed respondeu mas sem posts — confira a URL: {feed_url}")
        logger.debug(f"    {source_label}: {len(items)} posts fetched")

    except Exception as e:
        # WARNING (não debug): sem isso um 404/timeout vira "OK — 0 items" no log do
        # pipeline e a fonte morre calada — foi o caso do anthropic_blog (URL 404).
        logger.warning(f"  [{source_id}] fetch error — {e}")

    return items


def _categorize_by_title(
    title: str, categories: list[str], default: str
) -> str:
    """Categoriza post baseado no título e tags RSS."""
    text = " ".join(categories).lower() + " " + title.lower()

    if any(w in text for w in [
        "ai", "artificial intelligence", "machine learning", "llm",
        "openai", "anthropic", "deepmind", "gemini", "gpt", "claude",
        "deep learning", "neural", "transformer", "diffusion",
        "chatbot", "copilot", "midjourney", "stable diffusion",
    ]):
        return "ai"
    if any(w in text for w in [
        "funding", "series", "raised", "valuation", "ipo",
        "acquisition", "acquire",
    ]):
        return "startup"
    if any(w in text for w in ["open source", "github", "apache", "license"]):
        return "opensource"
    if any(w in text for w in [
        "regulation", "law", "ban", "policy", "gdpr", "ai act",
        "antitrust", "compliance",
    ]):
        return "regulation"
    if any(w in text for w in [
        "developer", "api", "sdk", "programming", "rust", "python",
    ]):
        return "dev"

    return default
