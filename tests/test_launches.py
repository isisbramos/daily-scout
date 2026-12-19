"""Seção LANÇAMENTOS antes do Radar (19/12/2026): blogs oficiais de produto ganham uma seção
própria em vez de disputar o achado do dia."""

from __future__ import annotations

import json
from unittest.mock import patch

import memory_store
import pipeline
from pipeline import _prompt_entry, launch_settings, render_email, sanitize_launches
from sources.base import SourceItem
from tests.test_curate_and_write import _fake_openai, _response

SETTINGS = {"ids": frozenset({"notion_releases", "figma_releases"}), "max_items": 4, "max_per_source": 2}


def _item(url, sid, label=None, title="T"):
    return SourceItem(title=title, url=url, source_id=sid, source_label=label or sid)


ITEMS = {
    "https://notion.com/r/1": _item("https://notion.com/r/1", "notion_releases", "Notion Releases", "Meeting notes"),
    "https://notion.com/r/2": _item("https://notion.com/r/2", "notion_releases", "Notion Releases"),
    "https://notion.com/r/3": _item("https://notion.com/r/3", "notion_releases", "Notion Releases"),
    "https://figma.com/r/1": _item("https://figma.com/r/1", "figma_releases", "Figma Release Notes"),
    "https://tc.com/x": _item("https://tc.com/x", "techcrunch", "TechCrunch"),
}


def _launch(url, title="L"):
    return {"title": title, "line": "Uma linha.", "url": url, "source": ""}


def _content(launches, main_url="https://tc.com/x"):
    return {"main_find": {"title": "M", "url": main_url}, "quick_finds": [], "radar": [], "launches": launches}


class TestSettings:
    def test_real_config_is_on_and_excludes_corporate_blog(self):
        s = launch_settings()
        assert "notion_releases" in s["ids"] and "claude_blog" in s["ids"]
        assert "anthropic_blog" not in s["ids"]

    def test_disabled_means_no_ids(self):
        assert launch_settings({"launches": {"enabled": False, "sources": ["x"]}})["ids"] == frozenset()
        assert launch_settings({})["ids"] == frozenset()


class TestPromptEntry:
    def test_flag_only_for_launch_sources(self):
        assert _prompt_entry(ITEMS["https://notion.com/r/1"], SETTINGS["ids"])["launch"] is True
        assert "launch" not in _prompt_entry(ITEMS["https://tc.com/x"], SETTINGS["ids"])
        assert "launch" not in _prompt_entry(ITEMS["https://notion.com/r/1"])


class TestSanitize:
    def test_keeps_valid_and_fills_fields(self):
        c = _content([_launch("https://notion.com/r/1/")])
        assert sanitize_launches(c, ITEMS, SETTINGS) == []
        (li,) = c["launches"]
        assert li["url"] == "https://notion.com/r/1"
        assert li["source"] == "Notion Releases" and li["display_url"] == "notion.com/…"

    def test_drops_non_launch_source_and_invented_url(self):
        c = _content([_launch("https://tc.com/y"), _launch("https://inventado.com/z")])
        c["main_find"]["url"] = "https://notion.com/r/9"
        items = dict(ITEMS, **{"https://tc.com/y": _item("https://tc.com/y", "techcrunch")})
        reasons = sanitize_launches(c, items, SETTINGS)
        assert c["launches"] == [] and len(reasons) == 2

    def test_no_repeat_inside_edition_or_from_memory(self):
        c = _content([_launch("https://figma.com/r/1"), _launch("https://notion.com/r/1")],
                     main_url="https://figma.com/r/1")
        sanitize_launches(c, ITEMS, SETTINGS, seen_urls={"https://notion.com/r/1"})
        assert c["launches"] == []

    def test_caps_per_source_and_total(self):
        c = _content([_launch(u) for u in ["https://notion.com/r/1", "https://notion.com/r/2",
                                            "https://notion.com/r/3", "https://figma.com/r/1"]])
        sanitize_launches(c, ITEMS, dict(SETTINGS, max_items=2))
        assert [li["url"] for li in c["launches"]] == ["https://notion.com/r/1", "https://notion.com/r/2"]

    def test_filler_line_is_removed(self):
        c = _content([dict(_launch("https://notion.com/r/1"), line="Iniciativa nova; confira no anúncio oficial quais produtos valem."),
                      dict(_launch("https://figma.com/r/1"), line="O anúncio não detalha preço.")])
        sanitize_launches(c, ITEMS, SETTINGS)
        assert [li["line"] for li in c["launches"]] == ["", ""]

    def test_partnership_program_and_guide_are_not_launches(self):
        titles = ["OpenAI anuncia programa para o Chile", "OpenAI e OTAN reforçam defesas cibernéticas com IA",
                  "GitHub publica guia para criar agent skills"]
        c = _content([_launch(u, t) for u, t in zip(["https://notion.com/r/1", "https://notion.com/r/2",
                                                     "https://figma.com/r/1"], titles)])
        sanitize_launches(c, ITEMS, SETTINGS)
        assert c["launches"] == []

    def test_section_off_empties_list(self):
        c = _content([_launch("https://notion.com/r/1")])
        sanitize_launches(c, ITEMS, dict(SETTINGS, ids=frozenset()))
        assert c["launches"] == []


class TestRender:
    def _base(self, launches, radar=None):
        return {
            "main_find": {"title": "Achado", "body": "Corpo.", "bullets": [], "url": "https://tc.com/x",
                          "display_url": "tc.com/x", "source": "TechCrunch"},
            "quick_finds": [], "radar": radar or [], "launches": launches,
        }

    def test_section_before_radar(self):
        radar = [{"title": "Sinal", "why_watch": "olhar", "url": "https://r.com/1", "display_url": "r.com/1"}]
        launches = [{"title": "Notion lança gravador", "line": "Grava reuniões.", "url": "https://notion.com/r/1",
                     "display_url": "notion.com/…", "source": "Notion Releases"}]
        html = render_email(self._base(launches, radar), 300, 40, ["notion_releases"], "1s")
        assert "&gt; LANÇAMENTOS" in html and "Notion lança gravador" in html and "Grava reuniões." in html
        assert html.index("&gt; LANÇAMENTOS") < html.index("&gt; RADAR")

    def test_no_section_when_empty(self):
        assert "LANÇAMENTOS" not in render_email(self._base([]), 300, 40, ["x"], "1s")


class TestMemory:
    def test_record_and_block_keep_launches(self):
        content = {"main_find": {"title": "M"}, "launches": [{"title": "Notion lança X", "url": "https://notion.com/r/1"}]}
        rec = memory_store.build_memory_record("273", content, {"https://notion.com/r/1": "notion_releases"})
        assert rec["launches"] == [{"title": "Notion lança X", "source": "notion_releases", "url": "https://notion.com/r/1"}]
        rec["date"] = "2026-12-20"
        assert "lançamentos listados: Notion lança X" in memory_store.format_memory_block([rec])


class TestCurateAndWrite:
    def test_launches_flow_through_curation(self, monkeypatch):
        monkeypatch.setattr(pipeline, "DEEPSEEK_API_KEY", "fake-key")
        monkeypatch.setattr(pipeline, "load_recent_editions", lambda n=7: [])
        monkeypatch.setattr(pipeline.time, "sleep", lambda *a, **k: None)
        monkeypatch.setattr(pipeline, "launch_settings", lambda config=None: SETTINGS)
        items = list(ITEMS.values())
        content = {
            "main_find": {"title": "Achado", "body": "Corpo. → No seu trabalho: x.", "url": "https://tc.com/x",
                          "source": "TechCrunch", "display_url": "tc.com/x"},
            "quick_finds": [{"title": f"Q{i}", "signal": "s. → No seu trabalho: y.", "url": f"https://q.com/{i}",
                             "source": "Q", "display_url": "q.com"} for i in range(3)],
            "launches": [_launch("https://notion.com/r/1", "Notion lança gravador"), _launch("https://tc.com/x")],
            "themes": [],
        }
        fake = _fake_openai([_response(content)])
        with patch("openai.OpenAI", fake):
            out = pipeline.curate_and_write(items)
        assert [li["title"] for li in out["launches"]] == ["Notion lança gravador"]
        sent = fake().chat.completions
        assert sent.calls == 1
