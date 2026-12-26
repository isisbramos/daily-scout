from unittest.mock import patch

import pytest

import corroboration as t2
import pipeline
from memory_store import main_find_below_bar
from scripts import t2_report as report
from scripts.prompt_snapshot import capture
from sources.base import SourceItem


@pytest.mark.parametrize("case", report.CASES, ids=lambda c: c.name)
def test_decision(case):
    _, base, _ = report.run(case, False)
    decision, trial, _ = report.run(case, True)
    assert decision == case.expected
    assert base == trial


def test_report_and_negative_control(monkeypatch):
    rows = report.compare()
    assert sum(r["status"] == "Ganho" for r in rows) == 7
    assert all(r["ok"] for r in rows)
    assert report.render(rows).count("<article ") == 12
    monkeypatch.setattr(t2, "origins", lambda *args: ())
    assert any(r["status"] == "Regressão" for r in report.compare())


def test_isolation_and_prompt(monkeypatch):
    monkeypatch.delenv(t2.FLAG, raising=False)
    monkeypatch.setattr(pipeline, "DRY_RUN", True)
    base = capture("direta")
    for value in ["yes", "1", "false"]:
        monkeypatch.setenv(t2.FLAG, value)
        assert not t2.enabled(dry_run=True)
    monkeypatch.setenv(t2.FLAG, "true")
    trial = capture("direta")
    user = trial["request"]["messages"][1]["content"]
    assert "circulação do tema" in user and "3 fontes independentes" not in user
    assert trial != base
    monkeypatch.setattr(pipeline, "DRY_RUN", False)
    assert capture("direta") == base


def test_reviews_outside_feed():
    item = SourceItem("x", "u", "reddit", "R", cross_source_count=4,
                      extra={"independent": True, "origins": ["A", "B"]})
    item._t2_urls = ("u", "v")
    by_url = {"u": item}
    a = t2.Evidence("c", "A", "doc1", True)
    assert main_find_below_bar({"url": "missing"}, by_url, reviews={})
    assert main_find_below_bar({"url": "u"}, by_url, reviews={})
    for b in (t2.Evidence("c", "B", "doc1", True), t2.Evidence("c", "B", "doc2"),
              t2.Evidence("c", "B", "", True), t2.Evidence("c", " a ", "doc2", True)):
        assert main_find_below_bar({"url": "u"}, by_url, reviews={"u": a, "v": b})


def test_reviewer_cannot_restore_unverified_highlight(monkeypatch):
    monkeypatch.setenv(t2.FLAG, "true")
    item = SourceItem("x", "u", "reddit", "R", cross_source_count=3)
    content = {"main_find": {"url": "before"}, "quick_finds": []}

    def replace(content, *args, **kwargs):
        content["main_find"] = {"url": "u"}

    with (patch.object(pipeline, "DRY_RUN", True),
          patch.object(pipeline, "_validate_env"),
          patch.object(pipeline, "load_config", return_value={}),
          patch.object(pipeline, "fetch_all_sources", return_value=[item]),
          patch.object(pipeline, "filter_items", return_value=[item]),
          patch.object(pipeline, "curate_and_write", return_value=content),
          patch.object(pipeline, "load_recent_editions", return_value=[]),
          patch.object(pipeline, "run_final_review", side_effect=replace) as review,
          patch.object(pipeline, "send_via_buttondown") as send,
          patch.object(pipeline, "send_fallback") as fallback,
          patch.object(pipeline, "refresh_after_swaps") as refresh):
        with pytest.raises(SystemExit):
            pipeline.run_pipeline()
        review.assert_called_once()
        refresh.assert_not_called()
        send.assert_not_called()
        fallback.assert_not_called()
