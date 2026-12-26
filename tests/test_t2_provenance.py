import json
from unittest.mock import patch

import pytest

from pre_filter import _dedup_by_title_with_cross_source
from scripts.t2_coverage import measure, RUNS
from scripts.t2_provenance import ROOT, SourceItem, shared_link, probe, render


def test_preserves_input_and_first_donor():
    baseline, original = probe(False)
    trial, donor = probe(True)
    assert original is None and donor == ("blog", "https://blog.example/a/")
    assert baseline == trial
    assert trial["summary"] == "Resumo do blog"
    assert trial["source"] == "Reddit"


def test_own_summary_is_not_reassigned():
    rows = [SourceItem("T", k, k, k, extra={"summary": k}) for k in ("a", "b")]
    winner, = _dedup_by_title_with_cross_source(rows, track_origins=True)
    assert winner.extra["summary"] == "a"
    assert not hasattr(winner, "_t2_summary_from")


@pytest.mark.parametrize("markup", [
    "", '<a href="https://reddit.com/r/a">[link]</a>',
    '<a href="https://site.example/a">comments</a>',
    '<a href="https://a.example">[link]</a><a href="https://b.example">[link]</a>',
    '<a href="/relative">[link]</a>', '<a href="https://www.reddit.com/a">[link]</a>',
])
def test_no_assumed_destination(markup):
    assert shared_link({"content": [{"value": markup}]}) is None


def test_explicit_link_only():
    markup = '<a href="https://blog.example/a">[link]</a><a href="/comments">[comments]</a>'
    with patch("socket.socket.connect", side_effect=AssertionError("rede")):
        assert shared_link({"content": [{"value": markup}]}) == "https://blog.example/a"
        assert "208" in render()


def test_observations_reconcile():
    rows = json.loads((ROOT / "tests/fixtures/t2_coverage.json").read_text())
    assert [row["run"] for row in rows] == list(RUNS.values())
    for r in rows:
        assert r["context"] == r["summaries"] + r["excerpts"] - r["both"]
        assert r["context"] + r["missing"] == r["candidates"]
        assert r["excerpts"] + r["skipped"] + r["failed"] == 10
        assert r["raw"] >= r["url"] >= r["title"] >= r["recent"] >= r["diverse"] >= r["candidates"]


def test_incomplete_log_does_not_become_zero():
    with pytest.raises(ValueError, match="Log insuficiente"):
        measure(279, "", [], "")
